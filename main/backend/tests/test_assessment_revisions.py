"""Phase 2 (CH-02/03, P-1, P-2): assessments are immutable and versioned per (session, driver, chain)."""
from __future__ import annotations

from datetime import UTC, datetime
from unittest.mock import AsyncMock

import pytest
from pydantic import ValidationError

from pulse.agents.fusion import ConsequenceFusionEngine
from pulse.contracts import Assessment, Finding, FindingStatus, Forecast, Impact, Interpretation, Subject


def _finding(fid: str, ftype: str, dn: int = 44, **result) -> Finding:
    return Finding(
        finding_id=fid, agent_id="agent-x", finding_type=ftype, session_id="s", run_id="r",
        subject=Subject(driver_number=dn), as_of_event_time=datetime.now(UTC),
        interpretation=Interpretation.DERIVED, result={"driver_number": dn, **result}, evidence_refs=[f"ev-{fid}"],
    )


def _pace(fid: str) -> Finding:
    return _finding(fid, "PACE_DEVIATION", pace_delta_sec=0.4, baseline_status="STINT_ROLLING_CALIBRATED", clean_air=True)


def _pit(fid: str) -> Finding:
    return _finding(fid, "PIT_WINDOW_OPPORTUNITY", net_time_saving_sec=10.0, uncertainty_sec=1.0)


def test_assessment_is_frozen() -> None:
    a = Assessment(
        assessment_id="a", session_id="s", run_id="r", as_of_event_time=datetime.now(UTC), trigger={},
        subject=Subject(driver_number=1), impact=Impact(summary="x", forecast=Forecast()),
    )
    with pytest.raises(ValidationError):
        a.status = FindingStatus.SUPERSEDED


@pytest.mark.asyncio
async def test_pace_revisions_do_not_block_pit_window() -> None:
    """P-1: three pace assessments used to push the version to 3, so the `< 2` gate dropped the pit window."""
    fusion = ConsequenceFusionEngine(bus=AsyncMock())
    for i in range(3):
        await fusion.on_finding("t", "s:44", _pace(f"p{i}"))
    await fusion.on_finding("t", "s:44", _pit("w1"))
    pit = [a for a in fusion.assessment_history if a.trigger.get("type") == "PIT_WINDOW_STRATEGY_CONVERGENCE"]
    assert len(pit) == 1


@pytest.mark.asyncio
async def test_each_chain_versions_existing_plus_one_and_old_revisions_stay_unchanged() -> None:
    fusion = ConsequenceFusionEngine(bus=AsyncMock())
    await fusion.on_finding("t", "s:44", _pace("p1"))
    await fusion.on_finding("t", "s:44", _pit("w1"))
    await fusion.on_finding("t", "s:44", _pace("p2"))
    await fusion.on_finding("t", "s:44", _pit("w2"))  # a second pit window is a new revision, not dropped
    hist = list(fusion.assessment_history)
    pace = [a for a in hist if a.trigger.get("type") == "PACE_DEVIATION"]
    pit = [a for a in hist if a.trigger.get("type") == "PIT_WINDOW_STRATEGY_CONVERGENCE"]
    assert [a.assessment_version for a in pace] == [1, 2]
    assert [a.assessment_version for a in pit] == [1, 2]
    assert pace[1].supersedes_assessment_id == pace[0].assessment_id
    assert pit[1].supersedes_assessment_id == pit[0].assessment_id
    assert len({a.assessment_id for a in hist}) == 4
    # superseded revisions are new objects in history; the latest of each chain is not superseded
    assert pace[0].status == FindingStatus.SUPERSEDED and pit[0].status == FindingStatus.SUPERSEDED
    assert pace[1].status != FindingStatus.SUPERSEDED and pit[1].status != FindingStatus.SUPERSEDED
