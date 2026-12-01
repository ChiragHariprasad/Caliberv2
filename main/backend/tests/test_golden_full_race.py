"""Phase 2 golden test: replay a real race with a real VSC through the whole in-process pipeline.

Uses the built Silverstone 2023 capture (real timing from OpenF1/Jolpica, simulated car channels).
Build it with `python main/scripts/build_captures.py` if missing.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
SESSION = "f1-2023-silverstone-race"
CAPTURE = ROOT / "captures" / SESSION / "envelopes.jsonl"


@pytest.fixture(scope="module")
def replayed():
    assert CAPTURE.exists(), "capture not built: run python main/scripts/build_captures.py"
    os.environ.setdefault("PULSE_SIA_WAL_PATH", "")
    from fastapi.testclient import TestClient

    from pulse.main import create_app

    rows = [json.loads(line) for line in CAPTURE.open(encoding="utf-8") if line.strip()]
    # Stop a few laps after the Safety Car comes in: covers the VSC and SC with real data around them.
    sc_end = next(r["time"]["session_elapsed_ms"] for r in rows if r["event_type"] == "SAFETY_CAR_ENDING")
    with TestClient(create_app()) as client:
        from pulse.replay.controller import get_replay_controller
        from pulse.state.store import get_state_store

        rc, store = get_replay_controller(), get_state_store()

        async def go() -> None:
            await rc.switch_session(SESSION)
            stop = next(i for i, e in enumerate(rc.envelopes) if (e.time.session_elapsed_ms or 0) > sc_end + 300_000)
            await rc.seek(target_index=stop)

        client.portal.call(go)
        fusion = store.agents["agent-05-fusion"]
        yield {"rows": rows, "findings": list(store.findings), "history": list(fusion.assessment_history)}


def test_vsc_yields_pit_window_assessment_for_every_driver_with_a_pit_window_finding(replayed) -> None:
    """P-1 regression: pace assessments used to push the version past 2 and block every pit-window assessment."""
    pw_drivers = {f.subject.driver_number for f in replayed["findings"] if f.finding_type == "PIT_WINDOW_OPPORTUNITY"}
    assert pw_drivers, "the VSC/SC produced no pit-window findings at all"
    assessed = {
        a.subject.driver_number for a in replayed["history"] if a.trigger.get("type") == "PIT_WINDOW_STRATEGY_CONVERGENCE"
    }
    assert pw_drivers <= assessed, f"no pit-window assessment for {sorted(pw_drivers - assessed)}"


def test_assessment_versions_increase_by_one_per_driver_chain(replayed) -> None:
    by_id = {a.assessment_id: a for a in replayed["history"]}
    assert len(by_id) == len(replayed["history"]), "duplicate assessment ids"
    for a in replayed["history"]:
        if a.supersedes_assessment_id is None:
            assert a.assessment_version == 1, a.assessment_id
            continue
        prev = by_id.get(a.supersedes_assessment_id)
        if prev is not None:  # history is bounded, so very old revisions may have been evicted
            assert a.assessment_version == prev.assessment_version + 1, a.assessment_id
            assert prev.subject.driver_number == a.subject.driver_number
