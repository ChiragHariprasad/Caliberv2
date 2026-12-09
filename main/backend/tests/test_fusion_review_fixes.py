"""Regression tests for the independent (Hydrogen) review of phases 1-3."""
from __future__ import annotations

import asyncio
from datetime import UTC, datetime
from unittest.mock import AsyncMock

import pytest

from pulse.agents.base import BaseAgent
from pulse.agents.fusion import ConsequenceFusionEngine
from pulse.contracts import Finding, FindingStatus, Interpretation, Subject
from test_fusion import _make_strat_finding


def _sia(sid, driver, contract, state, scope, version=1, fin="FINAL"):
    return Finding(
        finding_id=f"sia-{sid}-{contract}-{version}-{state}", finding_version=version, agent_id="agent-06-integrity",
        finding_type="INTEGRITY_ASSESSMENT", session_id=sid, run_id="r", subject=Subject(driver_number=driver),
        as_of_event_time=datetime.now(UTC), interpretation=Interpretation.DERIVED,
        result={"integrity_state": state, "finality_status": fin, "contract_id": contract, "scope": scope},
    )


def _pace(sid, driver, lap):
    return Finding(
        finding_id=f"pace-{sid}-{driver}-{lap}", agent_id="agent-03-vehicle-response", finding_type="PACE_DEVIATION",
        session_id=sid, run_id="r", subject=Subject(driver_number=driver), as_of_event_time=datetime.now(UTC),
        interpretation=Interpretation.DERIVED, assessment_status=FindingStatus.PROVISIONAL,
        result={"driver_number": driver, "lap_number": lap, "pace_delta_sec": 0.2, "baseline_status": "STINT_ROLLING_CALIBRATED",
                "baseline_sample_count": 6, "clean_air": True, "clean_air_status": "CLEAN_AIR_CONFIRMED"},
    )


@pytest.mark.asyncio
async def test_late_degraded_rejects_the_card_built_before_it():
    """Finding 1: a lap's SIA decision seals after its pace card; a later DEGRADED revision must still reject it."""
    f = ConsequenceFusionEngine(bus=AsyncMock())
    scope = {"driver_id": "7", "lap_number": 5}
    await f.on_finding("t", "s:7", _sia("s", 7, "lap_time", "HEALTHY", scope))
    await f.on_finding("t", "s:7", _pace("s", 7, 5))
    assert f._scoped_assessments[("s", 7)].status == FindingStatus.CONFIRMED
    await f.on_finding("t", "s:7", _sia("s", 7, "lap_time", "DEGRADED", scope, version=2))
    card = f._scoped_assessments[("s", 7)]
    assert card.status == FindingStatus.REJECTED and card.assessment_version == 2
    assert card.trigger["type"] == "SIA_REEVALUATION"
    assert any(r.startswith("SIA_INTEGRITY_DEGRADED") for r in card.uncertainty["integrity_reasons"])
    # A revision that does not change the status emits nothing.
    await f.on_finding("t", "s:7", _sia("s", 7, "lap_time", "DEGRADED", scope, version=3))
    assert f._scoped_assessments[("s", 7)].assessment_version == 2
    f.assert_accounting()


@pytest.mark.asyncio
async def test_partial_coverage_never_confirms_and_coverage_stays_in_unit_interval():
    """Findings 3 and 8: one HEALTHY cell of a two-contract dependency is not confirmation; coverage is bounded."""
    f = ConsequenceFusionEngine(bus=AsyncMock())
    await f.on_finding("t", "p:3", _sia("p", 3, "lap_time", "HEALTHY", {"driver_id": "3"}))
    await f.on_finding("t", "p:3", _make_strat_finding("p", 3))
    card = f._scoped_assessments[("p", 3)]
    assert card.status == FindingStatus.PROVISIONAL  # driver_position never evaluated
    assert card.uncertainty["evidence_coverage"] == 0.5
    assert card.uncertainty["sia_cells"] == {"total": 2, "healthy": 1, "healthy_finalized": 1}
    # An extra driver-wide HEALTHY decision on the same contract does not push coverage above 1.
    await f.on_finding("t", "p:3", _sia("p", 3, "driver_position", "HEALTHY", {"driver_id": "3"}))
    await f.on_finding("t", "p:3", _sia("p", 3, "lap_time", "HEALTHY", {"driver_id": "3", "lap_number": 4}))
    card = f._scoped_assessments[("p", 3)]
    assert card.status == FindingStatus.CONFIRMED and card.uncertainty["evidence_coverage"] == 1.0


@pytest.mark.asyncio
async def test_scopeless_alert_is_session_wide_not_the_trigger_drivers():
    """Finding 7: a decision without a driver in its scope applies to every driver, not to the trigger event's driver."""
    f = ConsequenceFusionEngine(bus=AsyncMock())
    await f.on_finding("t", "w:1", _sia("w", 1, "lap_time", "DEGRADED", {"session_id": "w"}))
    await f.on_finding("t", "w:2", _pace("w", 2, 4))
    card = f._scoped_assessments[("w", 2)]
    assert card.status == FindingStatus.REJECTED


@pytest.mark.asyncio
async def test_float_lap_in_sia_scope_matches_integer_lap_dependency():
    """Finding 9: SIA serialises payload laps with str(); "5.0" and 5 are the same lap (no fail-open miss)."""
    f = ConsequenceFusionEngine(bus=AsyncMock())
    await f.on_finding("t", "l:9", _sia("l", 9, "lap_time", "DEGRADED", {"driver_id": "9", "lap_number": "5.0"}))
    await f.on_finding("t", "l:9", _pace("l", 9, 5))
    assert f._scoped_assessments[("l", 9)].status == FindingStatus.REJECTED


class _Probe(BaseAgent):
    async def on_event(self, topic, key, event):  # pragma: no cover - unused
        pass


def test_concurrent_inputs_are_all_accounted():
    """Finding 4: async dispatch interleaves inputs of one agent; every input still gets exactly one disposition."""
    a = _Probe(agent_id="probe", name="probe", output_topic="t", bus=AsyncMock())

    async def handle(i):
        a.record_input(f"e{i}")
        await asyncio.sleep(0.001 * (3 - i))
        a.record_outcome("NO_FINDING")

    async def main():
        await asyncio.gather(*(handle(i) for i in range(3)))

    asyncio.run(main())
    acc = a.get_accounting()
    assert acc["received"] == 3 and acc["gap"] == 0 and acc["unpaired_outcomes"] == 0


def test_undeclared_origins_get_the_strict_profile_and_every_data_session_declares():
    """Finding 6: the relaxed single-origin profile is never a default; captures declare their one lineage."""
    from pulse.integrity.contracts import MULTI_ORIGIN, SINGLE_ORIGIN_CAPTURE, evaluation_profile_for_origins
    from pulse.sessions.registry import list_sessions

    assert evaluation_profile_for_origins(None) == MULTI_ORIGIN
    assert evaluation_profile_for_origins(["F1_FOM_TIMING"]) == SINGLE_ORIGIN_CAPTURE
    assert evaluation_profile_for_origins(["A", "B"]) == MULTI_ORIGIN
    for meta in list_sessions():
        if meta.availability_status != "NO_SESSION_DATA":
            assert meta.declared_source_origins, meta.session_id
