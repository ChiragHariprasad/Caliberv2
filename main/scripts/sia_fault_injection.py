"""SIA fault-injection benchmark on simulated data with known ground truth (Phase 5).

Usage (repo root): python main/scripts/sia_fault_injection.py [--drivers 20 --laps 12 --rate 0.1 --seed 7]

Runs the runtime IntegrityAgent (SIA core v3 + the PULSE contracts) on a clean simulated race, then on
the same race with one fault type injected into a known, seeded subset of driver-laps:

  STALE_FEED        the weather stream stops for longer than its hard freshness limit (session level)
  DUPLICATED_ORIGIN a second provider with the same upstream (F1 timing) re-sends the lap with a
                    different value: a replayed or corrupted copy, not independent corroboration
  UNIT_ERROR        the lap time in milliseconds instead of seconds
  LATE_AFTER_FINAL  a corrected lap time arriving after that lap's decision is final
  DROPPED_EVENTS    events lost in transit, reported by the consumer's gap detector as MISSING_DATA

Detection unit = driver-lap (session for STALE_FEED). A fault is detected when its decision is not
HEALTHY (DROPPED_EVENTS: the stream_completeness decision; LATE_AFTER_FINAL: the record is quarantined).
False holds = clean driver-laps whose lap_time decision is not HEALTHY.
Reports detection precision / recall, false-hold rate, per-event latency and peak memory.
Writes reports/eval/sia_fault_injection.json and .md.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import random
import statistics
import sys
import time
import tracemalloc
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "main" / "backend"), str(ROOT / "main" / "sia_core_v3"), str(ROOT / "main")]

T0 = datetime(2026, 7, 5, 14, 0, tzinfo=UTC)
FAULTS = ["STALE_FEED", "DUPLICATED_ORIGIN", "UNIT_ERROR", "LATE_AFTER_FINAL", "DROPPED_EVENTS"]


def _env(eid: str, etype: str, payload: dict, t_ms: int, dn: int | None = None, provider: str = "OPENF1",
         interp: str = "OBSERVED", knowledge_ms: int | None = None):
    from pulse.contracts import EventEnvelope

    ev_t = T0 + timedelta(milliseconds=t_ms)
    return EventEnvelope.model_validate({
        "event_id": eid, "event_type": etype,
        "source": {"provider": provider, "adapter": "sim", "source_record_id": eid, "capture_id": "fault-sim"},
        "run": {"run_id": "r", "session_instance_id": "fault-sim", "mode": "SIMULATED"},
        "session": {"season": 2026, "meeting_id": "m", "session_id": "fault-sim"},
        "time": {"event_time_utc": ev_t.isoformat(), "session_elapsed_ms": t_ms,
                 "ingest_time_utc": (T0 + timedelta(milliseconds=knowledge_ms if knowledge_ms is not None else t_ms)).isoformat()},
        "subject": {"driver_number": dn}, "payload": payload, "quality": {"interpretation": interp},
    })


def race(drivers: int, laps: int, fault: str | None, faulty: set[tuple[int, int]], rng: random.Random) -> list:
    """Events of a simulated race (observed-quality timing), with `fault` injected on `faulty` driver-laps."""
    ev = [_env("start", "SESSION_STARTED", {}, 0)]
    stale_from, stale_to = (laps * 90_000 // 3, laps * 90_000 // 3 + 200_000) if fault == "STALE_FEED" and faulty else (None, None)
    for lap in range(1, laps + 1):
        lap_end = lap * 90_000
        for t in range(lap_end - 90_000, lap_end, 30_000):  # weather every 30 s
            if stale_from is not None and stale_from <= t < stale_to:
                continue
            ev.append(_env(f"w-{t}", "WEATHER_OBSERVATION", {"air_temp_c": 24.0, "track_temp_c": 38.0}, t))
        for d in range(1, drivers + 1):
            t_ms = lap_end + d * 50
            lt = round(90.0 + rng.gauss(0, 0.4), 3)
            bad = (d, lap) in faulty
            payload = {"lap": lap, "lap_time_seconds": lt, "position": d}
            if bad and fault == "UNIT_ERROR":
                payload["lap_time_seconds"] = round(lt * 1000, 0)
            ev.append(_env(f"lap-{d}-{lap}", "LAP_COMPLETED", payload, t_ms, dn=d))
            if bad and fault == "DUPLICATED_ORIGIN":
                ev.append(_env(f"dup-{d}-{lap}", "LAP_COMPLETED", {**payload, "lap_time_seconds": round(lt + 1.7, 3)},
                               t_ms + 10, dn=d, provider="PITWALL"))
            if bad and fault == "DROPPED_EVENTS":
                # Simulate one numbered stream: omit three records and feed later arrivals to the runtime tracker.
                from pulse.stream.kafka_io import SequenceTracker
                tracker = SequenceTracker()
                stream = f"fault-sim:{d}:{lap}"
                omitted = {2, 3, 4}
                lost = []
                for seq in range(1, 70):
                    if seq not in omitted:
                        lost.extend(tracker.observe(stream, seq).lost)
                ev.append(_env(f"gap-{d}-{lap}", "MISSING_DATA", {"missing_events": len(lost), "lost_seq": lost, "lap": lap},
                               t_ms + 20, dn=d, provider="PULSE_PIPELINE", interp="DERIVED"))
    if fault == "LATE_AFTER_FINAL":  # corrections arrive at the end of the race, long after finality
        end = (laps + 1) * 90_000 + 300_000
        for d, lap in sorted(faulty):
            ev.append(_env(f"late-{d}-{lap}", "LAP_COMPLETED", {"lap": lap, "lap_time_seconds": 91.111, "position": d},
                           lap * 90_000 + d * 50, dn=d, knowledge_ms=end))
    ev.sort(key=lambda e: (e.time.ingest_time_utc, e.time.event_time_utc))
    # time moves on past every slot deadline so decisions finalise
    ev.append(_env("tail", "WEATHER_OBSERVATION", {"air_temp_c": 24.0, "track_temp_c": 38.0}, (laps + 2) * 90_000 + 400_000))
    return ev


async def run_one(fault: str | None, drivers: int, laps: int, rate: float, seed: int) -> dict[str, Any]:
    from pulse.integrity.agent import IntegrityAgent

    rng = random.Random(seed)
    cells = [(d, lap) for d in range(1, drivers + 1) for lap in range(2, laps + 1)]
    faulty = set(rng.sample(cells, max(1, int(rate * len(cells))))) if fault and rate > 0 and cells else set()
    events = race(drivers, laps, fault, faulty, random.Random(seed + 1))

    agent = IntegrityAgent()

    async def _sink(_f) -> None:
        return None

    agent.emit_finding = _sink
    admissions: list[tuple[str, str]] = []
    orig = agent.engine.admit_atom

    def admit(atom, kt):
        adm = orig(atom, kt)
        admissions.append((atom.raw_event_ids[0] if atom.raw_event_ids else "", adm.status))
        return adm

    agent.engine.admit_atom = admit
    lat = []
    for e in events:
        t0 = time.perf_counter()
        await agent.on_event("t", "k", e)
        lat.append((time.perf_counter() - t0) * 1000)
    # memory in a second, traced pass (tracemalloc slows Python down, so latency is measured untraced)
    mem_agent = IntegrityAgent()
    mem_agent.emit_finding = _sink
    tracemalloc.start()
    for e in events:
        await mem_agent.on_event("t", "k", e)
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    verdicts = agent.get_all_verdicts()
    lap_state: dict[tuple[int, int], str] = {}
    gap_state: dict[tuple[int, int], str] = {}
    weather_history: list[dict[str, Any]] = []
    for v in verdicts:
        cid = (v.get("contract") or {}).get("id")
        sc = v.get("scope") or {}
        if cid == "weather_observation":
            # session-level: the feed recovers, so judge the revisions made during the outage
            weather_history += agent.get_verdict_history(v["decision_instance_id"])
            continue
        if not str(sc.get("driver_id", "")).isdigit() or not str(sc.get("lap_number", "")).isdigit():
            continue
        key = (int(sc["driver_id"]), int(sc["lap_number"]))
        if cid == "lap_time":
            lap_state[key] = v.get("integrity_state")
        elif cid == "stream_completeness":
            gap_state[key] = v.get("integrity_state")
    quarantined = {eid for eid, status in admissions if status == "QUARANTINED"}

    clean = [c for c in cells if c not in faulty]
    false_hold = sum(1 for c in clean if lap_state.get(c) not in (None, "HEALTHY"))
    out: dict[str, Any] = {"fault": fault or "NONE", "events": len(events), "faulty_units": (int(bool(faulty)) if fault == "STALE_FEED" else len(faulty)),
                           "clean_units": len(clean), "false_holds": false_hold,
                           "false_hold_rate": round(false_hold / len(clean), 4) if clean else None,
                           "event_latency_ms": {"p50": round(statistics.median(lat), 3),
                                                "p95": round(sorted(lat)[int(0.95 * (len(lat) - 1))], 3)},
                           "peak_memory_mb": round(peak / 1e6, 2)}
    if fault == "STALE_FEED":
        stale_from = laps * 90_000 // 3
        outage_start = T0 + timedelta(milliseconds=stale_from)
        outage_end = outage_start + timedelta(milliseconds=200_000)
        bad = [h for h in weather_history if h.get("knowledge_time") and outage_start <= datetime.fromisoformat(h["knowledge_time"].replace("Z", "+00:00")) < outage_end and h.get("integrity_state") not in ("HEALTHY", None)]
        detected = bool(bad)
        first = min((datetime.fromisoformat(h["knowledge_time"].replace("Z", "+00:00")) for h in bad), default=None)
        healthy_after = any(h.get("knowledge_time") and datetime.fromisoformat(h["knowledge_time"].replace("Z", "+00:00")) >= outage_end and h.get("integrity_state") == "HEALTHY" for h in weather_history)
        out.update(detected=detected, units="session", precision=None, recall=(float(detected) if faulty else None), healthy_after_outage=healthy_after,
                   detection_delay_event_s=round((first - T0).total_seconds() - stale_from / 1000, 1) if first else None,
                   recovered=detected and healthy_after)
        return out
    if fault is None:
        return out
    if fault == "DROPPED_EVENTS":
        flagged = {c for c, s in gap_state.items() if s not in ("HEALTHY", None)}
    elif fault == "LATE_AFTER_FINAL":
        flagged = {(int(e.split("-")[1]), int(e.split("-")[2])) for e in quarantined if e.startswith("late-")}
    else:
        flagged = {c for c, s in lap_state.items() if s not in ("HEALTHY", None)}
    tp = len(flagged & faulty)
    out.update(detected_units=len(flagged), true_positives=tp,
               precision=round(tp / len(flagged), 4) if flagged else None,
               recall=round(tp / len(faulty), 4) if faulty else None)
    return out


async def main(drivers: int, laps: int, rate: float, seed: int) -> dict[str, Any]:
    rows = [await run_one(None, drivers, laps, rate, seed)]
    for f in FAULTS:
        rows.append(await run_one(f, drivers, laps, rate, seed))
    return {"drivers": drivers, "laps": laps, "fault_rate": rate, "seed": seed, "results": rows}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--drivers", type=int, default=20)
    ap.add_argument("--laps", type=int, default=12)
    ap.add_argument("--rate", type=float, default=0.1)
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    res = asyncio.run(main(a.drivers, a.laps, a.rate, a.seed))
    out = ROOT / "reports" / "eval"
    out.mkdir(parents=True, exist_ok=True)
    (out / "sia_fault_injection.json").write_text(json.dumps(res, indent=2), encoding="utf-8", newline="\n")
    fmt = lambda x: "n/a" if x is None else str(x)
    md = ["# SIA fault-injection benchmark (simulated race, known ground truth)", "",
          f"{res['drivers']} drivers x {res['laps']} laps, fault rate {res['fault_rate']}, seed {res['seed']}.", "",
          "| Fault | Faulty units | Precision | Recall | False-hold rate | Event p50 / p95 ms | Peak MB |",
          "|---|---|---|---|---|---|---|"]
    for r in res["results"]:
        md.append(f"| {r['fault']} | {r['faulty_units'] if r['fault'] != 'STALE_FEED' else 'session'} | {fmt(r.get('precision'))} | "
                  f"{fmt(r.get('recall'))} | {fmt(r['false_hold_rate'])} | {r['event_latency_ms']['p50']} / {r['event_latency_ms']['p95']} | "
                  f"{r['peak_memory_mb']} |")
    stale = next(r for r in res["results"] if r["fault"] == "STALE_FEED")
    md += ["", f"STALE_FEED: detected={stale.get('detected')}, first non-HEALTHY revision {stale.get('detection_delay_event_s')} s of "
           f"event time after the feed stopped (hard freshness limit 120 s), recovered to HEALTHY when it resumed: {stale.get('recovered')}.",
           "Latency is per event through IntegrityAgent.on_event (admission + engine tick), measured without tracemalloc."]
    (out / "sia_fault_injection.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(md))
