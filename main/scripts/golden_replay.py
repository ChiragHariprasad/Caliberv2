"""Golden replay harness: run a full capture through the real PULSE lifespan path (MEMORY mode)
and dump per-agent accounting, SIA verdict/quarantine distribution, assessment-card status
distribution, live PI95 coverage, wall time and peak RSS as JSON.

Usage: python main/scripts/golden_replay.py <session_id> <out.json>
"""
from __future__ import annotations

import asyncio
import collections
import json
import os
import sys
import tempfile
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "main" / "backend"))
sys.path.insert(0, str(ROOT / "main" / "sia_core_v3"))


def _peak_rss_mb() -> float | None:
    try:
        import psutil  # optional
        p = psutil.Process()
        mi = p.memory_info()
        return round(getattr(mi, "peak_wset", mi.rss) / 1e6, 1)
    except Exception:
        return None


async def run(session_id: str) -> dict:
    tmp = tempfile.mkdtemp(prefix="golden-")
    os.environ["PULSE_TRANSPORT_MODE"] = "MEMORY"
    os.environ["PULSE_SIA_WAL_PATH"] = str(Path(tmp) / "wal.sqlite")

    # Measure live PI95 coverage without touching product code: wrap observe_lap.
    from pulse.analytics import pace_and_tyre as pt
    cov = collections.Counter()
    orig = pt.RollingCleanAirPaceEstimator.observe_lap

    def wrapped(self, session_id, driver_number, lap_number, lap_sec, **kw):
        pp = kw.get("prior_prediction")
        status, _ = pt.resolve_clean_air_status(
            clean_air=kw.get("clean_air"), clean_air_status=kw.get("clean_air_status"),
            position=kw.get("position"), interval_sec=kw.get("interval_sec"))
        if (pp is not None and pp.ci95_low_sec is not None and lap_sec is not None
                and not kw.get("neutralised") and lap_number > 1
                and status == pt.CleanAirStatus.CLEAN_AIR_CONFIRMED and 35 < lap_sec < 300):
            cov["n"] += 1
            cov["covered"] += int(pp.ci95_low_sec <= lap_sec <= pp.ci95_high_sec)
            cov[f"status:{pp.status}"] += 1
        return orig(self, session_id, driver_number, lap_number, lap_sec, **kw)

    pt.RollingCleanAirPaceEstimator.observe_lap = wrapped

    from pulse.main import create_app, lifespan
    from pulse.replay.controller import get_replay_controller
    from pulse.state.store import get_state_store

    app = create_app()
    out: dict = {"session_id": session_id}
    async with lifespan(app):
        rc = get_replay_controller()
        store = get_state_store()
        await rc.switch_session(session_id)
        n = len(rc.envelopes)
        t0 = time.perf_counter()
        for env in rc.envelopes:
            await rc._process(rc._for_current_run(env), publish=True)
        wall = time.perf_counter() - t0
        rc.current_index = n
        out["events"] = n
        out["wall_time_sec"] = round(wall, 2)

        agents = {}
        for aid, ag in store.agents.items():
            m = ag.get_metrics().model_dump()
            m.pop("output_finding_ids", None)
            m["output_finding_ids_len"] = len(ag.output_finding_ids)
            for attr in ("get_accounting",):
                if hasattr(ag, attr):
                    m["accounting"] = getattr(ag, attr)()
            agents[aid] = m
        out["agents"] = agents

        ia = store.agents.get("agent-06-integrity")
        summ = ia.get_summary()
        out["sia_summary"] = summ
        by_contract = collections.defaultdict(collections.Counter)
        witness_codes = collections.Counter()
        all_codes = collections.Counter()
        samples = []
        for v in ia.get_all_verdicts():
            cid = (v.get("contract") or {}).get("id")
            st = v.get("integrity_state")
            by_contract[cid][st] += 1
            if st == "DEGRADED":
                witness_codes[str(v.get("primary_binding_witness", {}).get("code") if isinstance(v.get("primary_binding_witness"), dict) else v.get("primary_binding_witness"))] += 1
                codes = frozenset(w.get("code") for w in (v.get("witnesses") or []))
                all_codes[",".join(sorted(codes)) or "NO_WITNESS"] += 1
                if len(samples) < 25 or (cid != "lap_time" and len(samples) < 40):
                    samples.append(v)
        out["degraded_witness_sets"] = dict(all_codes)
        out["degraded_samples"] = samples
        out["sia_by_contract"] = {k: dict(c) for k, c in by_contract.items()}
        out["degraded_primary_witness"] = dict(witness_codes)
        q = collections.Counter()
        for item in ia.engine.quarantined_items:
            iid = str(item.get("decision_instance_id", ""))
            q[f"{item.get('code')}|{iid.split('@')[0]}"] += 1
        out["quarantine_reasons"] = dict(q)

        cards = store.get_assessments()
        out["card_status"] = dict(collections.Counter(c["status"] for c in cards))
        out["card_status_by_driver"] = {str(c["driverNumber"]): c["status"] for c in cards}
        fusion = store.agents.get("agent-05-fusion")
        for attr in ("_integrity_alerts", "_alert_index"):
            if fusion is not None and hasattr(fusion, attr):
                obj = getattr(fusion, attr)
                out[f"fusion{attr}_len"] = len(obj) if hasattr(obj, "__len__") else None
        out["pi95"] = {**dict(cov), "coverage": round(cov["covered"] / cov["n"], 4) if cov["n"] else None}
        out["peak_rss_mb"] = _peak_rss_mb()
    return out


def main() -> None:
    sid, path = sys.argv[1], sys.argv[2]
    threading.stack_size(64 * 1024 * 1024)
    res = asyncio.run(run(sid))
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(res, indent=2, sort_keys=True, default=str), encoding="utf-8")
    a = res["agents"]
    print(json.dumps({k: {x: a[k][x] for x in ("inputs_received", "successfully_processed", "insufficient_data_outcomes", "filtered_inputs", "failures")} for k in a}, indent=1))
    print("SIA", res["sia_summary"]["state_distribution"], "quarantined", res["sia_summary"]["quarantined_count"])
    print("cards", res["card_status"], "pi95", res["pi95"], "wall", res["wall_time_sec"], "rss", res["peak_rss_mb"])


if __name__ == "__main__":
    main()
