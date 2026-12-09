"""Build per-circuit pit-loss tables (green, VSC, SC) from free OpenF1 history (CH-09).

For every stop with a valid in-lap and out-lap:

    loss = (in_lap + out_lap) - (ref(in_lap) + ref(out_lap))

where ref(L) is the median lap time on lap L of cars that did not pit on laps L-1..L+1.
Because the reference is the field on the same laps, a stop under VSC/SC is measured
against cars that stayed out under the same neutralisation. A stop is VSC or SC when
that neutralisation was active on its in-lap or out-lap; laps under a red flag are skipped.

Only derived per-stop losses are written (pulse/circuits/data/pit_loss.json); raw responses
stay in data/cache (gitignored). Runtime uses other seasons than the race being replayed.

    python main/scripts/build_pit_loss_tables.py [--offline]
"""
from __future__ import annotations

import argparse
import json
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_captures import CACHE, REPO, Fetcher  # noqa: E402

OUT = REPO / "main" / "backend" / "pulse" / "circuits" / "data" / "pit_loss.json"
BASE = "https://api.openf1.org/v1"
YEARS = (2023, 2024, 2025)
CIRCUITS = {  # pulse circuit id -> OpenF1 session location
    "silverstone": "Silverstone", "red_bull_ring": "Spielberg", "albert_park": "Melbourne",
    "las_vegas": "Las Vegas", "cota": "Austin", "suzuka": "Suzuka", "yas_marina": "Yas Island",
    "jeddah": "Jeddah", "spa": "Spa-Francorchamps", "monaco": "Monaco", "lusail": "Lusail",
}


RANK = {"VSC": 1, "SC": 2, "RED": 3}


def neutralised_laps(race_control: list[dict]) -> dict[int, str]:
    """Lap -> 'VSC' | 'SC' | 'RED' from race-control messages (deploy lap through end lap)."""
    out: dict[int, str] = {}
    active: tuple[str, int] | None = None
    for m in sorted(race_control, key=lambda r: r["date"]):
        msg, lap = str(m.get("message") or "").upper(), m.get("lap_number")
        if lap is None:
            continue
        flag = str(m.get("flag") or "").upper()
        if "VIRTUAL SAFETY CAR DEPLOYED" in msg:
            active = ("VSC", lap)
        elif "SAFETY CAR DEPLOYED" in msg:
            active = ("SC", lap)
        elif flag == "RED":
            active = ("RED", lap)
        elif active and ("VIRTUAL SAFETY CAR ENDING" in msg or "SAFETY CAR IN THIS LAP" in msg
                         or flag == "GREEN" or "TRACK CLEAR" in msg):
            for ln in range(active[1], lap + 1):
                out[ln] = max(out.get(ln, active[0]), active[0], key=RANK.__getitem__)
            active = None
    return out


def stop_losses(laps: list[dict], pits: list[dict], rc: list[dict]) -> dict[str, list[float]]:
    t = {(int(r["driver_number"]), int(r["lap_number"])): r.get("lap_duration") for r in laps}
    pit_laps = {(int(p["driver_number"]), int(p["lap_number"])) for p in pits if p.get("lap_number")}
    neut = neutralised_laps(rc)

    def ref(lap: int) -> float | None:
        vals = [v for (d, ln), v in t.items() if ln == lap and v
                and not any((d, ln + k) in pit_laps for k in (-2, -1, 0))]  # not an in-lap or out-lap
        return statistics.median(vals) if len(vals) >= 5 else None

    out: dict[str, list[float]] = {"green": [], "vsc": [], "sc": []}
    for d, in_lap in sorted(pit_laps):
        if in_lap < 2:
            continue  # lap-1 stops mix the standing start into the loss
        a, b = t.get((d, in_lap)), t.get((d, in_lap + 1))
        ra, rb = ref(in_lap), ref(in_lap + 1)
        if not (a and b and ra and rb):
            continue
        regime = {neut.get(in_lap), neut.get(in_lap + 1)}
        if "RED" in regime:
            continue
        loss = (a + b) - (ra + rb)
        if 5.0 <= loss <= 45.0:
            out["sc" if "SC" in regime else "vsc" if "VSC" in regime else "green"].append(round(loss, 3))
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true")
    args = ap.parse_args()
    f = Fetcher(offline=args.offline)
    circuits: dict[str, list[dict]] = {c: [] for c in CIRCUITS}
    for year in YEARS:
        sessions = f.json(f"{BASE}/sessions?year={year}&session_name=Race", CACHE / "openf1" / f"races_{year}.json", 1.0)
        for cid, loc in CIRCUITS.items():
            s = next((x for x in sessions if x["location"] == loc), None)
            if s is None:
                continue
            sk = s["session_key"]
            ep = {n: f.json(f"{BASE}/{n}?session_key={sk}", CACHE / "openf1" / str(sk) / f"{n}.json", 1.0, empty_on_404=True)
                  for n in ("laps", "pit", "race_control")}
            losses = stop_losses(ep["laps"], ep["pit"], ep["race_control"])
            circuits[cid].append({"season": year, "session_key": sk, **losses})
            print(cid, year, {k: len(v) for k, v in losses.items()}, file=sys.stderr)
    OUT.write_text(json.dumps({
        "method": "loss = in_lap + out_lap - (field median of non-pitting cars on the same two laps); "
                  "regime = VSC/SC if active on the in-lap or out-lap; red-flag laps and lap-1 stops skipped",
        "source": "OpenF1 laps, pit, race_control (free, historical)",
        "seasons": list(YEARS),
        "circuits": circuits,
    }, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {OUT.relative_to(REPO)}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
