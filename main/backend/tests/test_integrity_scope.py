"""Phase 2 (CH-05, P-3): an integrity finding describes the decision it was computed for.

One engine tick re-evaluates every open decision, so the event that triggered the tick
often belongs to a different driver. On the first 15,000 events of Silverstone 2023,
705 of 919 driver-scoped integrity findings carried the triggering event's driver.
"""
from __future__ import annotations

import pytest

from pulse.integrity.agent import IntegrityAgent
from tests.test_integrity import make_test_envelope


@pytest.mark.asyncio
async def test_integrity_finding_subject_comes_from_decision_scope_not_trigger_event() -> None:
    agent = IntegrityAgent()
    got = []

    async def capture(finding):
        got.append(finding)

    agent.emit_finding = capture
    await agent.on_event("t", "k", make_test_envelope("s0", "SESSION_STARTED", {}, elapsed_ms=0))
    for dn in (1, 2):
        await agent.on_event("t", "k", make_test_envelope(
            f"lap-{dn}", "LAP_COMPLETED", {"lap": 1, "last_lap_seconds": 90.0, "position": dn},
            driver_number=dn, elapsed_ms=90_000 + dn,
        ))
    d1 = [f for f in got if f.subject.driver_number == 1]
    assert d1, "no integrity finding for driver 1"

    # Re-emit driver 1's decision while the trigger event belongs to driver 2 (what a shared tick does).
    d1_decision = d1[-1].result["decision_instance_id"]
    sia_assessment = agent.engine.history(d1_decision)[-1]
    agent._last_emitted_sigs.clear()
    trigger_d2 = make_test_envelope("pos-2", "POSITION_UPDATE", {"lap": 1, "position": 2}, driver_number=2, elapsed_ms=91_000)
    got.clear()
    await agent._emit_integrity_finding(sia_assessment, trigger_d2)
    (f,) = got
    assert f.result["scope"]["driver_id"] == "1"
    assert f.subject.driver_number == 1
    assert f.result["lap_number"] == 1
    assert f.result["decision_instance_id"] == d1_decision
    assert f.evidence_refs == ["pos-2"]  # the trigger stays recorded as evidence, not as the subject
