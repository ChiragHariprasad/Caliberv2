"""Phase 2 (CH-19, P-4, P-5, P-6): signed pace deltas, no silent defaults, coverage from what arrived."""
from __future__ import annotations

from datetime import UTC, datetime
from unittest.mock import AsyncMock

import pytest

from pulse.agents.fusion import ConsequenceFusionEngine
from pulse.contracts import Finding, Interpretation, Subject


def _finding(fid: str, ftype: str, dn: int | None = 44, agent: str = "agent-x", **result) -> Finding:
    return Finding(
        finding_id=fid, agent_id=agent, finding_type=ftype, session_id="s", run_id="r",
        subject=Subject(driver_number=dn), as_of_event_time=datetime.now(UTC),
        interpretation=Interpretation.DERIVED, result={"driver_number": dn, **result}, evidence_refs=[f"ev-{fid}"],
    )


def _latest(fusion: ConsequenceFusionEngine, trigger_type: str):
    return [a for a in fusion.assessment_history if a.trigger.get("type") == trigger_type][-1]


@pytest.mark.asyncio
async def test_faster_lap_is_forecast_as_a_gain_not_a_loss() -> None:
    """P-4: a lap 0.8 s faster than baseline used to give a gap range of (-1.0, -0.6)."""
    fusion = ConsequenceFusionEngine(bus=AsyncMock())
    await fusion.on_finding("t", "s:44", _finding(
        "p1", "PACE_DEVIATION", pace_delta_sec=-0.8, baseline_uncertainty_sec=0.2,
        baseline_status="STINT_ROLLING_CALIBRATED", clean_air=True))
    a = _latest(fusion, "PACE_DEVIATION")
    assert a.impact.forecast.gap_delta_seconds_range == (0.6, 1.0)


@pytest.mark.asyncio
async def test_slower_lap_is_still_a_loss() -> None:
    fusion = ConsequenceFusionEngine(bus=AsyncMock())
    await fusion.on_finding("t", "s:44", _finding(
        "p1", "PACE_DEVIATION", pace_delta_sec=0.5, baseline_uncertainty_sec=0.1,
        baseline_status="STINT_ROLLING_CALIBRATED", clean_air=True))
    assert _latest(fusion, "PACE_DEVIATION").impact.forecast.gap_delta_seconds_range == (-0.6, -0.4)


@pytest.mark.asyncio
async def test_missing_pace_uncertainty_is_unknown_not_half_a_second() -> None:
    fusion = ConsequenceFusionEngine(bus=AsyncMock())
    await fusion.on_finding("t", "s:44", _finding("p1", "PACE_DEVIATION", pace_delta_sec=0.5, clean_air=True))
    a = _latest(fusion, "PACE_DEVIATION")
    assert a.uncertainty["uncertainty_sec"] is None
    assert a.impact.forecast.gap_delta_seconds_range is None
    assert a.uncertainty["forecast_interval"] == "UNKNOWN"


@pytest.mark.asyncio
async def test_missing_pit_uncertainty_and_saving_are_unknown() -> None:
    fusion = ConsequenceFusionEngine(bus=AsyncMock())
    await fusion.on_finding("t", "s:44", _finding("w1", "PIT_WINDOW_OPPORTUNITY", calibration_status="EMPIRICAL_PIT_CALIBRATED"))
    a = _latest(fusion, "PIT_WINDOW_STRATEGY_CONVERGENCE")
    assert a.uncertainty["uncertainty_sec"] is None
    assert a.impact.forecast.gap_delta_seconds_range is None
    assert a.status != "CONFIRMED"
    assert "UNCERTAINTY_UNKNOWN" in a.uncertainty["conflicts"]


@pytest.mark.asyncio
async def test_coverage_reports_domains_that_never_arrived_as_missing() -> None:
    """P-6: provisional v1 claimed event_context and track_state COMPLETE whatever the data."""
    fusion = ConsequenceFusionEngine(bus=AsyncMock())
    await fusion.on_finding("t", "s:44", _finding("e1", "DRIVER_EVENT_EXPOSURE"))
    a = _latest(fusion, "DRIVER_EVENT_EXPOSURE")
    assert a.data_coverage["event_context"] == "COMPLETE"
    assert a.data_coverage["track_state"] == "MISSING"
    assert a.data_coverage["vehicle_response"] == "MISSING"

    await fusion.on_finding("t", "s", _finding("t1", "TRACK_CONDITION_STATE", dn=None))
    await fusion.on_finding("t", "s:44", _finding("w1", "PIT_WINDOW_OPPORTUNITY", net_time_saving_sec=9.0, uncertainty_sec=1.0))
    a = _latest(fusion, "PIT_WINDOW_STRATEGY_CONVERGENCE")
    assert a.data_coverage["track_state"] == "COMPLETE"
    assert a.data_coverage["event_context"] == "COMPLETE"


@pytest.mark.asyncio
async def test_retirement_without_reason_is_unknown() -> None:
    from pulse.agents.event_control import EventControlAgent
    from pulse.contracts import EventEnvelope

    bus = AsyncMock()
    agent = EventControlAgent(bus=bus)
    env = EventEnvelope.model_validate({
        "event_id": "ret-1", "event_type": "DRIVER_RETIRED",
        "source": {"provider": "OPENF1", "adapter": "a", "source_record_id": "x", "capture_id": "c"},
        "run": {"run_id": "r", "session_instance_id": "s", "mode": "REPLAY"},
        "session": {"season": 2023, "meeting_id": "m", "session_id": "s"},
        "time": {"event_time_utc": datetime.now(UTC).isoformat()},
        "subject": {"driver_number": 31}, "payload": {}, "quality": {"interpretation": "OBSERVED"},
    })
    await agent.on_event("t", "s:31", env)
    published = [c.args[2] for c in bus.publish.call_args_list]
    ret = [f for f in published if getattr(f, "finding_type", None) == "DRIVER_RETIREMENT"]
    assert ret and ret[0].result["reason"] == "UNKNOWN"


def test_pit_window_horizon_is_not_invented_when_race_length_unknown() -> None:
    from pulse.analytics.pace_and_tyre import PitWindowStrategySimulator

    out = PitWindowStrategySimulator().evaluate_pit_window("s", 44, "VSC", current_compound="M", stint_age=10)
    assert all(s["horizon_laps"] is None for s in out["scenarios"])
    assert out["uncertainty_sec"] is None


def test_projector_weather_without_rain_risk_or_track_temp_does_not_invent_them() -> None:
    """P-5: the projector assumed 10 % rain risk and 33.5 C track temperature when they were missing."""
    from pulse.contracts import EventEnvelope
    from pulse.stream.projections import RaceStateProjector

    proj = RaceStateProjector()
    env = EventEnvelope.model_validate({
        "event_id": "w-1", "event_type": "WEATHER_OBSERVATION",
        "source": {"provider": "OPENF1", "adapter": "a", "source_record_id": "x", "capture_id": "c"},
        "run": {"run_id": "r", "session_instance_id": "s", "mode": "REPLAY"},
        "session": {"season": 2023, "meeting_id": "m", "session_id": "s"},
        "time": {"event_time_utc": datetime.now(UTC).isoformat()},
        "payload": {"air_temp_c": 20.0}, "quality": {"interpretation": "OBSERVED"},
    })
    proj.apply_event(env)
    for sector in proj.sectors:
        assert "33.5" not in sector["condition"]
        assert sector["condition"] != "Dry · 33.5°C"
        assert sector["confidence"] == 0
