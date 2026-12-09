"""Phase 8.6: lifecycle table, bounded policy, parallel vs sequential execution, duplicate-call cache, cancellation,
missing-data and tool-failure paths, and the deterministic engine over every canned question class."""
from __future__ import annotations

import asyncio
import itertools
import time

import pytest

import pulse.analyst.engine.protocol as protocol
from analyst_fixtures import replay_snapshots
from pulse.analyst.domain.lifecycle import TERMINAL, IllegalTransition, Lifecycle, State, allowed
from pulse.analyst.domain.plan import Plan, PlanStep, Policy
from pulse.analyst.engine.deterministic import DeterministicEngine
from pulse.analyst.engine.protocol import AnalystRequest, ExecutionRecord, LimitExceeded, PlanRunner, review
from pulse.analyst.tools.spec import ToolResult

SPEC = {  # Phase 8.1, verbatim
    State.RECEIVED: {State.INTERPRETING},
    State.INTERPRETING: {State.PLANNING, State.ABSTAINED},
    State.PLANNING: {State.EXECUTING, State.ABSTAINED},
    State.EXECUTING: {State.REVIEWING},
    State.REVIEWING: {State.VALIDATING, State.REPLANNING, State.ABSTAINED},
    State.REPLANNING: {State.EXECUTING, State.ABSTAINED},
    State.VALIDATING: {State.COMPLETED, State.ABSTAINED},
}


@pytest.mark.parametrize("src,dst", list(itertools.product(State, State)))
def test_lifecycle_transition_table(src, dst):
    expected = src not in TERMINAL and (dst in SPEC.get(src, set()) or dst in {State.FAILED, State.CANCELLED})
    assert allowed(src, dst) == expected
    lc = Lifecycle()
    lc.state = src
    if expected:
        lc.to(dst)
        assert lc.state == dst
    else:
        with pytest.raises(IllegalTransition):
            lc.to(dst)


# ---- PlanRunner with a fake tool layer -------------------------------------------------------------------------
class FakeTools:
    def __init__(self, delay: float = 0.05, fail: set[str] = frozenset()) -> None:
        self.delay, self.fail = delay, fail
        self.running = self.peak = self.calls = 0
        self.order: list[str] = []

    async def __call__(self, tool_id, snapshot, args):
        self.calls += 1
        self.running += 1
        self.peak = max(self.peak, self.running)
        self.order.append(f"start:{args.get('k')}")
        await asyncio.sleep(self.delay)
        self.running -= 1
        self.order.append(f"end:{args.get('k')}")
        if tool_id in self.fail:
            return ToolResult(tool_id=tool_id, ok=False, error_code="NO_DATA")
        return ToolResult(tool_id=tool_id, ok=True, data={"k": args.get("k")})


def _runner(monkeypatch, fake, policy=None, cancel=None):
    monkeypatch.setattr(protocol, "call", fake)
    rec = ExecutionRecord(request_id="t", thread_id=None, session_id="s", run_id="r")
    return PlanRunner(None, policy or Policy(), cancel or asyncio.Event(), rec)


def _plan(n, deps=False, tool="t"):
    return Plan(plan_id="p", steps=[PlanStep(step_id=f"s{i}", tool_id=tool, args={"k": i}, depends_on=[f"s{i - 1}"] if deps and i > 1 else [])
                                    for i in range(1, n + 1)])


def test_independent_steps_run_in_parallel_bounded(monkeypatch):
    fake = FakeTools(delay=0.1)
    r = _runner(monkeypatch, fake, Policy(max_concurrent_tools=3))
    t0 = time.perf_counter()
    asyncio.run(r.run_plan(_plan(6)))
    assert fake.peak == 3 and time.perf_counter() - t0 < 0.5  # 6 x 0.1 s sequential would take 0.6 s


def test_dependent_steps_run_sequentially(monkeypatch):
    fake = FakeTools(delay=0.01)
    r = _runner(monkeypatch, fake)
    asyncio.run(r.run_plan(_plan(4, deps=True)))
    assert fake.peak == 1 and fake.order == [x for i in range(1, 5) for x in (f"start:{i}", f"end:{i}")]


def test_limits_steps_and_tool_calls(monkeypatch):
    with pytest.raises(LimitExceeded, match="MAX_STEPS"):
        asyncio.run(_runner(monkeypatch, FakeTools(), Policy(max_steps=2)).run_plan(_plan(3)))
    with pytest.raises(LimitExceeded, match="MAX_TOOL_CALLS"):
        asyncio.run(_runner(monkeypatch, FakeTools(), Policy(max_tool_calls=2)).run_plan(_plan(3)))


def test_duplicate_calls_are_cached_and_strike(monkeypatch):
    fake = FakeTools(delay=0)
    r = _runner(monkeypatch, fake)

    async def go():
        for _ in range(3):
            await r.call("t", {"k": 1})
        await r.call("t", {"k": 1})

    with pytest.raises(LimitExceeded, match="REPEATED_TOOL_CALLS"):
        asyncio.run(go())
    assert fake.calls == 1 and sum(c.get("cached", False) for c in r.record.tool_calls) == 3


def test_review_outcomes():
    ok = ToolResult(tool_id="a", ok=True)
    nodata = ToolResult(tool_id="b", ok=False, error_code="NO_DATA")
    bad = ToolResult(tool_id="c", ok=False, error_code="TOOL_FAILURE")
    assert review({}) == ("abstain", "NO_RESULTS")
    assert review({"s1": ok}) == ("proceed", None)
    assert review({"s1": nodata}) == ("replan", "NO_DATA")
    assert review({"s1": bad}) == ("abstain", "TOOLS_FAILED:TOOL_FAILURE")
    assert review({"s1": ok, "s2": bad}) == ("partial", "SOME_TOOLS_FAILED:TOOL_FAILURE")


# ---- the deterministic engine on a real replay prefix -------------------------------------------------------
@pytest.fixture(scope="module")
def snap():
    return replay_snapshots()["current"]


def _ask(snap, q, policy=None, cancel=None):
    rec = ExecutionRecord(request_id="t", thread_id=None, session_id=snap.session_id, run_id=snap.run_id)
    return asyncio.run(DeterministicEngine().run(AnalystRequest(q), snap, policy or Policy(), cancel or asyncio.Event(), rec))


CANNED = {  # one canned question per intent class → the terminal state it must reach
    "SESSION_OVERVIEW": ("Give me a race overview", "COMPLETED"),
    "DRIVER_PACE": ("Compare Verstappen and Norris pace", "COMPLETED"),
    "STINT_COMPARE": ("Compare car 10's first and second stint", {"COMPLETED", "ABSTAINED"}),
    "DEGRADATION": ("How are Gasly's tyres degrading?", {"COMPLETED", "ABSTAINED"}),
    "PIT_WINDOW": ("Should Gasly pit now?", "COMPLETED"),
    "NEUTRALISATION_IMPACT": ("What happened with the safety car?", "COMPLETED"),
    "RACE_CONTROL": ("Show race control flags", "COMPLETED"),
    "ASSESSMENT_EXPLAIN": ("Why is car 10's card provisional?", "COMPLETED"),
    "INTEGRITY_EXPLAIN": ("What is the SIA verdict for Gasly's lap times?", "COMPLETED"),
    "EVIDENCE_LOOKUP": ("Show me the evidence for car 10", "COMPLETED"),
    "OUT_OF_SCOPE": ("Who will win the championship next year?", "ABSTAINED"),
}


@pytest.mark.parametrize("intent", list(CANNED))
def test_every_canned_question_class(snap, intent):
    q, want = CANNED[intent]
    rec = _ask(snap, q)
    assert rec.intent == intent, (q, rec.intent)
    assert rec.status in ({want} if isinstance(want, str) else want), (rec.status, rec.abstain_reason, rec.validation_errors)
    assert rec.validation_errors == []
    assert rec.answer is not None and rec.answer.analysis_mode.value == "DETERMINISTIC"
    if rec.status == "COMPLETED":
        assert rec.answer.claims and all(c.evidence_refs for c in rec.answer.claims)


def test_deadline_ends_failed_not_hung(snap):
    rec = _ask(snap, "Give me a race overview", Policy(max_execution_s=0.0001))
    assert rec.status == "FAILED" and rec.abstain_reason == "DEADLINE_EXCEEDED"


def test_cancellation_mid_run(snap):
    cancel = asyncio.Event()
    cancel.set()
    rec = _ask(snap, "Give me a race overview", cancel=cancel)
    assert rec.status == "CANCELLED" and rec.answer is None


def test_cancellation_while_a_tool_is_running(snap, monkeypatch):
    """Cancel arrives mid-EXECUTING (not before the run): the execution ends CANCELLED with no answer, promptly."""
    cancel = asyncio.Event()
    real = protocol.call

    async def slow(tool_id, snapshot, args):
        cancel.set()  # the user presses Cancel while this tool is in flight
        await asyncio.sleep(2)
        return await real(tool_id, snapshot, args)

    monkeypatch.setattr(protocol, "call", slow)
    t0 = time.perf_counter()
    rec = _ask(snap, "Compare Verstappen and Norris pace", cancel=cancel)
    assert rec.status == "CANCELLED" and rec.answer is None and "EXECUTING" in rec.lifecycle
    assert time.perf_counter() - t0 < 1.5


def test_missing_data_abstains_with_reason(snap):
    rec = _ask(snap, "Compare the pace of car 1 and car 4 between laps 3 and 4")  # no common green lap there
    assert rec.status == "ABSTAINED" and rec.abstain_reason


def test_replan_limit(snap, monkeypatch):
    rec = _ask(snap, "Compare car 10's first and second stint", Policy(max_replans=0))
    assert rec.replans == 0 and rec.status in {"COMPLETED", "ABSTAINED"}
