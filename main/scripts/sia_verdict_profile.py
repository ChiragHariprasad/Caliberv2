"""Replay a capture through the in-process pipeline and tally SIA verdicts per contract.

Usage (repo root): python main/scripts/sia_verdict_profile.py f1-2023-silverstone-race [--events N]

Prints, per contract: decisions by integrity state, the most common primary witnesses,
how many finality quarantines happened, and the pit-window assessment statuses fusion produced.
Used to measure CH-30 / S-3 / S-4 before and after contract changes.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "main" / "backend"), str(ROOT / "main" / "sia_core_v3"), str(ROOT / "main")]


def profile(session: str, events: int | None) -> dict:
    os.environ.setdefault("PULSE_TRANSPORT_MODE", "MEMORY")
    os.environ.setdefault("PULSE_SIA_WAL_PATH", "")
    from fastapi.testclient import TestClient

    from pulse.main import create_app

    with TestClient(create_app()) as client:
        from pulse.replay.controller import get_replay_controller
        from pulse.state.store import get_state_store

        rc, store = get_replay_controller(), get_state_store()

        async def go() -> None:
            await rc.switch_session(session)
            await rc.seek(target_index=min(events or len(rc.envelopes), len(rc.envelopes)))

        client.portal.call(go)
        integ = [f for f in store.findings if f.finding_type == "INTEGRITY_ASSESSMENT"]
        # latest revision per decision
        latest: dict[str, object] = {}
        for f in integ:
            latest[f.result.get("decision_instance_id") or f.finding_id] = f
        by_contract: dict[str, Counter] = {}
        witnesses: dict[str, Counter] = {}
        codes: dict[str, Counter] = {}
        for f in latest.values():
            r = f.result
            c = r.get("contract_id") or "?"
            by_contract.setdefault(c, Counter())[r.get("integrity_state")] += 1
            witnesses.setdefault(c, Counter())[r.get("primary_witness") or "-"] += 1
            for code in set(f.reason_codes):
                codes.setdefault(f"{c}:{r.get('integrity_state')}", Counter())[code] += 1
        fusion = store.agents["agent-05-fusion"]
        pit = [a for a in fusion.assessment_history if a.trigger.get("type") == "PIT_WINDOW_STRATEGY_CONVERGENCE"]
        ia = store.agents.get("agent-06-integrity")
        quarantined = getattr(ia, "post_finality_quarantined", None)
        return {
            "session": session,
            "events": rc.current_index,
            "decisions": {c: dict(v) for c, v in by_contract.items()},
            "primary_witnesses": {c: dict(v.most_common(4)) for c, v in witnesses.items()},
            "witness_codes": {c: dict(v.most_common(8)) for c, v in codes.items()},
            "pit_window_assessments": dict(Counter(str(a.status) for a in pit)),
            "post_finality_quarantined": quarantined,
        }


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("session")
    ap.add_argument("--events", type=int, default=None)
    a = ap.parse_args()
    print(json.dumps(profile(a.session, a.events), indent=2, default=str))
