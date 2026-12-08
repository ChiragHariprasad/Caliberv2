"""One live run of the agents-v2 graph against Groq (Phase 4 deliverable), plus the replay check.

Usage (repo root, GROQ_API_KEY in .env): python main/scripts/agents_live_run.py [--session f1-2023-silverstone-race]

For each neutralisation (VSC, SC) of the capture: the real pipeline (MEMORY transport) is stopped just
after the deployment, the runtime's AgentsV2Runner runs the graph LIVE (record store first, so a
repeat costs no quota), then runs the same trigger again in REPLAY mode (store only, no network) and
compares output hashes. Prints per-driver decisions, skeptic verdicts, LLM calls, tokens and latency.
Writes reports/eval/agents_live_run.json. Stays within free-tier limits: 3 calls per window.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "main" / "backend"), str(ROOT / "main" / "sia_core_v3"), str(ROOT / "main")]


def main(session: str) -> dict:
    os.environ["PULSE_TRANSPORT_MODE"] = "MEMORY"
    os.environ.setdefault("PULSE_SIA_WAL_PATH", "")
    os.environ["PULSE_LLM_MODE"] = "live"
    from fastapi.testclient import TestClient

    from pulse.main import create_app

    out: dict = {"session": session, "windows": []}
    with TestClient(create_app()) as client:
        from pulse.replay.controller import get_replay_controller
        from pulse.state.store import get_state_store

        rc, store = get_replay_controller(), get_state_store()
        runner = store.agents_v2
        runner.enabled = False  # this script triggers the graph itself at the window's state
        client.portal.call(rc.switch_session, session)
        deploys = [(i, e) for i, e in enumerate(rc.envelopes) if e.event_type in ("VSC_DEPLOYED", "SAFETY_CAR_DEPLOYED")]
        for idx, ev in deploys:
            stop = idx + 1
            while stop < len(rc.envelopes) and rc.envelopes[stop].time.session_elapsed_ms == ev.time.session_elapsed_ms:
                stop += 1

            async def seek(stop=stop):
                await rc.seek(target_index=stop)
            client.portal.call(seek)
            mode = "VSC" if ev.event_type == "VSC_DEPLOYED" else "SC"
            pit = {f.subject.driver_number: f for f in store.findings
                   if f.finding_type == "PIT_WINDOW_OPPORTUNITY" and (f.trigger_event_id or "").startswith(ev.event_id)}
            if not pit:
                continue
            trig = runner._trigger(f"{mode}_DEPLOYED", next(iter(pit.values())), rc.session_id, pit,
                                   runner.tyre.session_current_lap.get(rc.session_id))
            calls_before = runner.llm.stats.network_calls
            t0 = time.perf_counter()

            async def live(trig=trig, mode=mode):
                return await runner.run(trig, mode, offline=False, require_approval=False)
            rec = client.portal.call(live)
            wall = time.perf_counter() - t0

            async def replay(trig=trig, mode=mode):
                return await runner.run(trig, mode, offline=True, require_approval=False)
            rep = client.portal.call(replay)
            out["windows"].append({
                "mode": mode, "lap": trig.get("lap"), "drivers": len(pit),
                "proposal_source": rec.get("proposal_source"), "review_source": rec.get("review_source"),
                "explanation_source": rec.get("explanation_source"), "explanation": rec.get("explanation"),
                "decisions": [{k: d[k] for k in ("driver_number", "option", "net_delta_low_sec", "net_delta_high_sec", "status", "hold_reasons")}
                              for d in rec.get("decisions", [])],
                "reviews": rec.get("reviews"), "proposals": rec.get("proposals"),
                "llm_calls": rec.get("llm_calls"),
                "network_calls_this_window": runner.llm.stats.network_calls - calls_before,
                "wall_s": round(wall, 2),
                "output_hash_live": rec.get("output_hash"), "output_hash_replay": rep.get("output_hash"),
                "replay_identical": rec.get("output_hash") == rep.get("output_hash"),
                "replay_sources": [c.get("source") for c in rep.get("llm_calls", [])],
            })
        out["llm_status"] = runner.llm.status()
    return out


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # model text may contain non-ASCII (e.g. non-breaking hyphens)
    ap = argparse.ArgumentParser()
    ap.add_argument("--session", default="f1-2023-silverstone-race")
    res = main(ap.parse_args().session)
    path = ROOT / "reports" / "eval" / "agents_live_run.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(res, indent=2, default=str), encoding="utf-8", newline="\n")
    for w in res["windows"]:
        print(f"== {w['mode']} lap {w['lap']}: {w['drivers']} drivers | proposals {w['proposal_source']} | skeptic {w['review_source']} "
              f"| explain {w['explanation_source']} | network calls {w['network_calls_this_window']} | {w['wall_s']} s "
              f"| replay identical {w['replay_identical']} {w['replay_sources']}")
        for c in w["llm_calls"] or []:
            print(f"   {c.get('node')}: {c.get('model')} tokens {c.get('tokens_in')}/{c.get('tokens_out')} "
                  f"latency {c.get('latency_ms')} ms accepted {c.get('accepted')} rejection {c.get('rejection')}")
        for d in w["decisions"]:
            print(f"   #{d['driver_number']:>2} {d['option']:<8} [{d['net_delta_low_sec']}, {d['net_delta_high_sec']}] {d['status']} {d['hold_reasons'][:3]}")
        print("   explanation:", w["explanation"])
    print("llm status:", json.dumps(res.get("llm_status"), default=str))
