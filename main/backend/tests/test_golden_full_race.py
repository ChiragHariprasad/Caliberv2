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


def _running_at_first_neutralisation(rows: list[dict]) -> tuple[int, set[int]]:
    t = next(r["time"]["session_elapsed_ms"] for r in rows if r["event_type"] in {"VSC_DEPLOYED", "SAFETY_CAR_DEPLOYED"})
    before = [r for r in rows if r["time"]["session_elapsed_ms"] < t]
    lapped = {r["subject"]["driver_number"] for r in before if r["event_type"] == "LAP_COMPLETED"}
    retired = {r["subject"]["driver_number"] for r in before if r["event_type"] == "DRIVER_RETIRED"}
    return t, lapped - retired


def test_vsc_yields_pit_window_assessment_for_every_running_driver(replayed) -> None:
    """CH-08: exposure is computed for every running driver, not the payload list or the lowest car numbers."""
    _, running = _running_at_first_neutralisation(replayed["rows"])
    assert len(running) >= 15
    assessed = {
        a.subject.driver_number for a in replayed["history"] if a.trigger.get("type") == "PIT_WINDOW_STRATEGY_CONVERGENCE"
    }
    assert running <= assessed, f"no pit-window assessment for running drivers {sorted(running - assessed)}"


def test_pit_window_numbers_differ_by_driver_and_explain_themselves(replayed) -> None:
    """CH-09: circuit pit loss from other seasons, plus per-driver tyre state and rejoin."""
    pw = [f for f in replayed["findings"] if f.finding_type == "PIT_WINDOW_OPPORTUNITY"]
    first = min(f.as_of_event_time for f in pw)
    at_first = [f.result for f in pw if f.as_of_event_time == first]
    assert len({(r["net_time_saving_sec"], r["reentry_window"]) for r in at_first}) >= 5
    for r in at_first:
        assert r["pit_loss_source"] in {"CIRCUIT_HISTORY_PRIOR", "EMPIRICAL_PIT_CALIBRATED"}
        assert r["explanation"] and r["stint_plan"]["laps_remaining"] is not None
        assert "gap_behind_sec" in r and "positions_lost_if_pit" in r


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
