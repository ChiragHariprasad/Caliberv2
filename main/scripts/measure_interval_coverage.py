"""Measure the runtime pace model's 95% interval coverage on the built captures (CH-17).

Replays each capture's real lap, pit and neutralisation events through the same
PaceTyreModel the agents use, and checks whether each clean-air green-flag lap fell
inside the interval predicted before it was observed. Prints JSON.

    python main/scripts/measure_interval_coverage.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "main" / "backend"))

from pulse.analytics.pace_tyre_model import PaceTyreModel  # noqa: E402
from pulse.contracts import CleanAirStatus  # noqa: E402

START = {"VSC_DEPLOYED": "VSC", "SAFETY_CAR_DEPLOYED": "SC", "SC_DEPLOYED": "SC", "RED_FLAG": "RED"}
END = {"VSC_ENDED", "SC_ENDED", "GREEN_FLAG", "GREEN_FLAG_RESUMED", "TRACK_STATUS_GREEN"}


def measure(path: Path) -> dict:
    model, sid = PaceTyreModel(), path.parent.name
    n = inside = 0
    widths: list[float] = []
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            r = json.loads(line)
            et, dn, p = r["event_type"], r["subject"].get("driver_number"), r.get("payload") or {}
            if et in START:
                model.set_neutralisation(sid, START[et])
            elif et in END:
                model.set_neutralisation(sid, None)
            elif et == "PIT_ENTRY" and dn:
                model.record_pit_entry(sid, dn, p.get("lap"))
            elif et in {"PIT_EXIT", "TYRE_FITTED"} and dn:
                model.record_pit_exit(sid, dn, p.get("lap"), p.get("compound"), out_lap=et == "PIT_EXIT")
            elif et == "LAP_COMPLETED" and dn:
                u = model.observe_lap(sid, dn, p)
                pr = u.prediction if u else None
                if (u and u.lap_sec and pr.status == "STINT_ROLLING_CALIBRATED" and not u.neutralised
                        and not u.is_pit and u.clean_air_status == CleanAirStatus.CLEAN_AIR_CONFIRMED):
                    n += 1
                    inside += pr.ci95_low_sec <= u.lap_sec <= pr.ci95_high_sec
                    widths.append(pr.ci95_high_sec - pr.ci95_low_sec)
    widths.sort()
    return {"laps": n, "coverage": round(inside / n, 4) if n else None,
            "median_width_sec": round(widths[len(widths) // 2], 3) if widths else None}


def main() -> None:
    out, n_all, in_all = {}, 0, 0
    for path in sorted((ROOT / "captures").glob("*/envelopes.jsonl")):
        if json.loads((path.parent / "capture_manifest.json").read_text())["data_regime"] == "SYNTHETIC":
            continue  # only real timing can measure coverage
        out[path.parent.name] = m = measure(path)
        n_all += m["laps"]
        in_all += round((m["coverage"] or 0) * m["laps"])
    out["_pooled"] = {"laps": n_all, "coverage": round(in_all / n_all, 4) if n_all else None, "nominal": 0.95}
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
