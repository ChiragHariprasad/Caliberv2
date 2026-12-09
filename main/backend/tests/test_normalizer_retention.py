import pytest

from pulse.simulator.scenarios import create_envelope
from pulse.stream.normalizer import StreamNormalizer


def test_reconnect_seek_and_closed_retention():
    n = StreamNormalizer(max_live_sessions=1, closed_sessions=1)
    def send(session, run):
        return n.process(create_envelope("same", "POSITION_UPDATE", 0, session, run))[1]
    assert send("a", "1") != "DUPLICATE_EVENT"
    n.close_session("a")
    assert send("a", "1") == "DUPLICATE_EVENT"
    assert send("a", "2") != "DUPLICATE_EVENT"  # intentional seek rebuild
    assert send("b", "2") != "DUPLICATE_EVENT"  # same id from a separate session
    n.close_session("b")
    assert send("a", "1") != "DUPLICATE_EVENT"  # oldest closed run evicted


def test_capacity_refuses_new_ids_without_forgetting_existing_ones():
    n = StreamNormalizer(events_per_session=1)
    first = create_envelope("first", "POSITION_UPDATE", 0)
    n.process(first)
    with pytest.raises(RuntimeError, match="DEDUP_CAPACITY_EXCEEDED"):
        n.process(first.model_copy(update={"event_id": "second"}))
    assert n.process(first)[1] == "DUPLICATE_EVENT"
    assert n.capacity_exceeded_count == 1


@pytest.mark.asyncio
async def test_agent_output_finding_ids_and_fusion_closed_heads_bounded():
    from pulse.agents.base import BaseAgent
    from pulse.agents.fusion import ConsequenceFusionEngine
    from pulse.contracts import EventEnvelope, Finding, FindingStatus, Interpretation, Subject
    from pulse.stream.bus import PulseEventBus
    from test_runtime_agent_dispatch import OfflineBroker

    class _DummyAgent(BaseAgent):
        async def on_event(self, topic: str, key: str, event: EventEnvelope) -> None:
            return None

    bus = PulseEventBus(broker=OfflineBroker())
    ag = _DummyAgent(agent_id="agent-dummy", name="Dummy", output_topic="t", bus=bus)
    for i in range(5_120):
        f = Finding(
            finding_id=f"f-{i}", agent_id="agent-dummy", finding_type="TEST",
            session_id="s1", run_id="r1", subject=Subject(driver_number=1), trigger_event_id=f"e-{i}",
            as_of_event_time="2026-05-24T14:00:00Z", model_version="1", interpretation=Interpretation.OBSERVED,
            assessment_status=FindingStatus.OBSERVED, result={}, evidence_refs=[f"e-{i}"],
        )
        await ag.emit_finding(f)
    assert len(ag.output_finding_ids) == 5_000
    assert "f-5119" in ag.output_finding_ids and "f-0" not in ag.output_finding_ids
    ag.reset()
    assert len(ag.output_finding_ids) == 0 and len(ag._output_finding_id_set) == 0

    fu = ConsequenceFusionEngine(bus=bus)
    for idx, sid in enumerate(("s1", "s2", "s3", "s4"), 1):
        f = Finding(
            finding_id=f"pf-{sid}", agent_id="agent-03-vehicle-response", finding_type="PACE_DEVIATION",
            session_id=sid, run_id="r", subject=Subject(driver_number=1), trigger_event_id=f"pe-{sid}",
            as_of_event_time="2026-05-24T14:00:00Z", model_version="1", interpretation=Interpretation.DERIVED,
            assessment_status=FindingStatus.PROVISIONAL, result={"pace_delta_sec": 0.1 * idx, "lap_number": 5},
            evidence_refs=[f"pe-{sid}"],
        )
        await fu.on_finding("t", "k", f)
        fu.close_session(sid)
    assert {sid for sid, _ in fu.closed_heads} == {"s2", "s3", "s4"}
    assert not any(sid in {"s1", "s2", "s3", "s4"} for sid, _ in fu._scoped_assessments)


@pytest.mark.asyncio
async def test_replay_checkpoints_and_analyst_store_are_bounded(tmp_path):
    from pulse.analyst.domain.subject import SubjectRef
    from pulse.analyst.engine.protocol import ExecutionRecord
    from pulse.analyst.service import AnalystService
    from pulse.analyst.store import MAX_THREADS, MAX_TURNS, ExecutionStore
    from pulse.replay.controller import ReplayController
    from pulse.simulator.scenarios import create_envelope
    from pulse.state.store import StateStore
    from pulse.stream.bus import PulseEventBus
    from test_runtime_agent_dispatch import OfflineBroker

    rc = ReplayController(bus=PulseEventBus(broker=OfflineBroker()))
    rc._checkpoints.clear()

    async def _noop(env, publish=False):
        return None

    rc.set_event_processor(_noop)
    for i in range(6):
        sid = f"sess-{i}"
        rc.session_id = sid
        rc.envelopes = [create_envelope(f"e-{sid}-{j}", "POSITION_UPDATE", j, sid, f"r-{i}") for j in range(5)]
        await rc.seek(2)
    assert len(rc._checkpoints) == rc.MAX_CHECKPOINT_SESSIONS and "sess-0" not in rc._checkpoints and "sess-5" in rc._checkpoints

    store = ExecutionStore(cap=10)
    for i in range(110):
        store.add(ExecutionRecord(request_id=f"r-{i}", thread_id=None, session_id="s", run_id="r", finished_at=float(i)))
        store.new_thread("s", "r")
    assert len(store.executions) == 10 and len(store.threads) == MAX_THREADS

    st = StateStore()
    svc = AnalystService(audit_dir=str(tmp_path / "audit"), store_provider=lambda: st)
    for i in range(1_050):
        svc.check_rate(f"10.0.0.{i}")
    assert len(svc._hits) == 1_000

    th = svc.create_thread()
    th.executions = [f"e-{i}" for i in range(MAX_TURNS)]
    from pulse.analyst.service import AnalystError
    with pytest.raises(AnalystError) as ei:
        svc.submit(th, "Overview", subject=SubjectRef(kind="driver", driver=1))
    assert ei.value.code == "THREAD_FULL"


def test_normalizer_closed_duplicate_stays_closed_and_bad_utf8_rejected():
    n = StreamNormalizer(max_live_sessions=2, closed_sessions=1)
    assert n.process(create_envelope("e0", "POSITION_UPDATE", 0, "s0", "r0"))[1] != "DUPLICATE_EVENT"
    n.close_session("s0")
    assert n.process(create_envelope("e1", "POSITION_UPDATE", 0, "s1", "r1"))[1] != "DUPLICATE_EVENT"
    assert n.process(create_envelope("e2", "POSITION_UPDATE", 0, "s2", "r2"))[1] != "DUPLICATE_EVENT"
    # Duplicate redelivery of s0 must stay in _closed and never evict s1 or s2 from _live.
    assert n.process(create_envelope("e0", "POSITION_UPDATE", 0, "s0", "r0"))[1] == "DUPLICATE_EVENT"
    assert list(n._live.keys()) == [("s1", "r1"), ("s2", "r2")]
    assert list(n._closed.keys()) == [("s0", "r0")]

    n0 = StreamNormalizer(max_live_sessions=1, closed_sessions=0)
    assert n0.process(create_envelope("e0", "POSITION_UPDATE", 0, "s0", "r0"))[1] != "DUPLICATE_EVENT"
    n0.close_session("s0")
    assert len(n0._closed) == 0

    bad = create_envelope("bad-\ud800", "POSITION_UPDATE", 0, "s0", "r0")
    out, reason = n.process(bad)
    assert out is None and reason.startswith("INVALID_SCHEMA:")


@pytest.mark.asyncio
async def test_integrity_checkpoint_restore_preserves_deque_and_store_bounds(monkeypatch):
    from collections import deque

    from pulse.agents.fusion import ConsequenceFusionEngine
    from pulse.contracts import Assessment, Finding, FindingStatus, Forecast, Impact, Interpretation, Subject
    from pulse.integrity.agent import IntegrityAgent
    from pulse.replay.controller import ReplayController
    from pulse.simulator.scenarios import create_envelope
    from pulse.state.store import StateStore
    from pulse.stream.bus import PulseEventBus
    from test_runtime_agent_dispatch import OfflineBroker

    store = StateStore()
    bus = PulseEventBus(broker=OfflineBroker())
    ia = IntegrityAgent(bus=bus)
    store.register_agent(ia)
    monkeypatch.setattr("pulse.state.store.get_state_store", lambda: store)

    rc = ReplayController(bus=bus)
    rc._checkpoints.clear()
    rc.CHECKPOINT_INTERVAL = 2

    async def _proc(env, publish=False):
        await ia.on_event("t", "k", env)

    rc.set_event_processor(_proc)
    rc.session_id = "f1-2023-las-vegas"
    rc.envelopes = [
        create_envelope(f"lap-{i}", "LAP_COMPLETED", i, rc.session_id, "r1", payload={"lap_number": i + 1, "lap_time_seconds": 90.0}, driver_number=1)
        for i in range(80)
    ]
    await rc.seek(6)
    await rc.seek(3)  # forces restore_checkpoint(2)
    assert isinstance(ia.output_finding_ids, deque) and ia.output_finding_ids.maxlen == 5000
    assert ia.failures == 0
    await rc.seek(78)  # exceeds MAX_CHECKPOINTS_PER_SESSION (35) via CHECKPOINT_INTERVAL=2
    assert len(rc._checkpoints[rc.session_id]) <= rc.MAX_CHECKPOINTS_PER_SESSION

    # StateStore findings/assessments bounds + O(1) supersession + _driver_last_lap_num reset.
    store.MAX_FINDINGS = 50
    store.MAX_ASSESSMENTS = 20
    store.projector._driver_last_lap_num[1] = 44
    fu = ConsequenceFusionEngine(bus=bus)
    for i in range(65):
        f = Finding(
            finding_id=f"sf-{i}", agent_id="agent-03-vehicle-response", finding_type="PACE_DEVIATION",
            session_id=store.current_session_id, run_id="r", subject=Subject(driver_number=1), trigger_event_id=f"se-{i}",
            as_of_event_time="2026-05-24T14:00:00Z", model_version="1", interpretation=Interpretation.DERIVED,
            assessment_status=FindingStatus.PROVISIONAL, result={"pace_delta_sec": 0.1, "lap_number": i + 1},
            evidence_refs=[f"se-{i}"],
        )
        store.record_finding(f)
        await fu.on_finding("t", "k", f)
    assert len(store.findings) == 50
    for i in range(30):
        a = Assessment(
            assessment_id=f"sa-{i}", assessment_version=i + 1, session_id=store.current_session_id, run_id="r",
            as_of_event_time="2026-05-24T14:00:00Z", trigger={"type": "T"}, subject=Subject(driver_number=1),
            impact=Impact(summary="s", observed_changes=[], inferred_effects=[], forecast=Forecast(horizon_laps=1, status=FindingStatus.PROVISIONAL), alternatives=[]),
            status=FindingStatus.PROVISIONAL, supersedes_assessment_id=f"sa-{i-1}" if i else None, evidence_refs=[f"e-{i}"],
        )
        store.record_assessment(a)
    assert len(store.assessment_history) == 20 and fu.latest_assessments[1] is not None
    assert len(fu.latest_assessments[1].evidence_refs) <= 2  # non-quadratic per version
    store.switch_session(store.current_session_id)
    assert store.projector._driver_last_lap_num == {}


