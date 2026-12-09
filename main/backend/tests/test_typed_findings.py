"""Phase 2 (CH-20): each finding type has a typed result model; emit and fusion enforce it."""
from __future__ import annotations

import re
from datetime import UTC, datetime
from pathlib import Path
from unittest.mock import AsyncMock

import pytest
from pydantic import ValidationError

from pulse.agents.base import BaseAgent
from pulse.agents.fusion import ConsequenceFusionEngine
from pulse.contracts import Finding, Interpretation, Subject
from pulse.findings import RESULT_MODELS, PaceDeviationResult, PitWindowOpportunityResult, typed_result

PULSE = Path(__file__).resolve().parents[1] / "pulse"


def _finding(ftype: str, **result) -> Finding:
    return Finding(
        finding_id="f1", agent_id="agent-x", finding_type=ftype, session_id="s", run_id="r",
        subject=Subject(driver_number=44), as_of_event_time=datetime.now(UTC),
        interpretation=Interpretation.DERIVED, result=result,
    )


def test_every_emitted_finding_type_has_a_model() -> None:
    emitted = set()
    for path in (PULSE / "agents").glob("*.py"):
        emitted |= set(re.findall(r'finding_type\s*=\s*"([A-Z_]+)"', path.read_text(encoding="utf-8")))
    emitted |= set(re.findall(r'finding_type="([A-Z_]+)"', (PULSE / "integrity" / "agent.py").read_text(encoding="utf-8")))
    assert emitted, "no finding types found"
    assert emitted <= set(RESULT_MODELS), emitted - set(RESULT_MODELS)


def test_typed_result_parses_known_fields() -> None:
    r = typed_result(_finding("PIT_WINDOW_OPPORTUNITY", net_time_saving_sec=9.5, uncertainty_sec=1.2, extra_note="kept"))
    assert isinstance(r, PitWindowOpportunityResult)
    assert r.net_time_saving_sec == 9.5 and r.uncertainty_sec == 1.2
    assert r.model_extra == {"extra_note": "kept"}


def test_wrong_type_for_known_field_is_rejected() -> None:
    with pytest.raises(ValidationError):
        typed_result(_finding("PACE_DEVIATION", pace_delta_sec="fast"))
    assert isinstance(typed_result(_finding("PACE_DEVIATION", pace_delta_sec=0.3)), PaceDeviationResult)


@pytest.mark.asyncio
async def test_agent_cannot_emit_malformed_result() -> None:
    class _Agent(BaseAgent):
        async def on_event(self, topic, key, event) -> None:  # pragma: no cover
            pass

    bus = AsyncMock()
    agent = _Agent(agent_id="a", name="a", output_topic="t", bus=bus)
    with pytest.raises(ValidationError):
        await agent.emit_finding(_finding("PIT_WINDOW_OPPORTUNITY", uncertainty_sec="about three"))
    bus.publish.assert_not_called()


@pytest.mark.asyncio
async def test_fusion_drops_malformed_finding_instead_of_reading_it() -> None:
    fusion = ConsequenceFusionEngine(bus=AsyncMock())
    await fusion.on_finding("t", "s:44", _finding("PACE_DEVIATION", pace_delta_sec="fast"))
    assert not fusion.assessment_history
    assert fusion.last_outcome == "REJECTED"  # explicit disposition (INVALID_PAYLOAD), phase-1 accounting
