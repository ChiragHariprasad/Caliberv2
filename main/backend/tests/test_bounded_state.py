"""Phase 2 (P-10, P-12): bounded dedup and evidence growth; replay time compression is reported."""
from __future__ import annotations

from datetime import UTC, datetime
from unittest.mock import AsyncMock

import pytest

from pulse.agents.fusion import MAX_EVIDENCE_REFS, ConsequenceFusionEngine
from pulse.contracts import Finding, Interpretation, Subject
from pulse.stream.normalizer import StreamNormalizer


def _env(i: int) -> dict:
    return {
        "event_id": f"e-{i}", "event_type": "POSITION_UPDATE",
        "source": {"provider": "OPENF1", "adapter": "a", "source_record_id": "x", "capture_id": "c"},
        "run": {"run_id": "r", "session_instance_id": "s", "mode": "REPLAY"},
        "session": {"season": 2023, "meeting_id": "m", "session_id": "s"},
        "time": {"event_time_utc": datetime.now(UTC).isoformat()},
        "quality": {"interpretation": "OBSERVED"},
    }


def test_normalizer_dedup_memory_is_bounded_but_recent_duplicates_still_caught() -> None:
    # Merged design: dedup memory is bounded per (session, run) generation rather than by a global window.
    norm = StreamNormalizer(max_live_sessions=2, closed_sessions=1)
    for sess in range(5):
        for i in range(200):
            env = _env(sess * 1000 + i)
            env["run"]["session_instance_id"] = f"s{sess}"
            norm.process(env)
    assert len(norm._live) <= 2 and len(norm._closed) <= 1
    dup = _env(4199)
    dup["run"]["session_instance_id"] = "s4"
    assert norm.process(dup) == (None, "DUPLICATE_EVENT")  # recent redelivery
    assert norm.processed_count == 1000


@pytest.mark.asyncio
async def test_evidence_refs_do_not_grow_with_the_revision_chain() -> None:
    fusion = ConsequenceFusionEngine(bus=AsyncMock())
    for i in range(200):
        await fusion.on_finding("t", "s:44", Finding(
            finding_id=f"p{i}", agent_id="agent-03", finding_type="PACE_DEVIATION", session_id="s", run_id="r",
            subject=Subject(driver_number=44), as_of_event_time=datetime.now(UTC),
            interpretation=Interpretation.DERIVED, evidence_refs=[f"ev-{i}"],
            result={"pace_delta_sec": 0.2, "baseline_uncertainty_sec": 0.1, "clean_air": True},
        ))
    pace = [a for a in fusion.assessment_history if a.trigger.get("type") == "PACE_DEVIATION"]
    last, prev = pace[-1], pace[-2]
    assert last.assessment_version == 200
    assert len(last.evidence_refs) <= MAX_EVIDENCE_REFS
    assert last.evidence_refs == ["ev-199", prev.assessment_id]  # own evidence + chain link
    assert last.supersedes_assessment_id == prev.assessment_id


def test_replay_compression_is_counted_and_reported() -> None:
    from pulse.replay.controller import ReplayController

    rc = ReplayController(bus=AsyncMock())
    assert rc._paced_delay_ms(0, 1000) == 1000
    assert rc._paced_delay_ms(0, 600_000) == 2500  # a 10-minute red flag
    status = rc.get_status()["timeCompression"]
    assert status == {"maxGapMs": 2500, "compressedGaps": 1, "eventTimeSkippedMs": 597_500}
    rc.max_gap_ms = None
    assert rc._paced_delay_ms(0, 600_000) == 600_000
