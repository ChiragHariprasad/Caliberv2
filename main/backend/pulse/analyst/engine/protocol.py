"""AnalystEngine protocol, execution record, and the shared bounded plan executor + deterministic review (Phase 8)."""
from __future__ import annotations

import asyncio
import json
import time
import uuid
from dataclasses import dataclass, field
from typing import Any, Protocol

from pulse.analyst.domain.answer import AnalysisMode, ValidatedAnswer
from pulse.analyst.domain.lifecycle import Lifecycle, State, allowed
from pulse.analyst.domain.plan import Plan, Policy
from pulse.analyst.domain.subject import SubjectRef
from pulse.analyst.entities import Entities
from pulse.analyst.snapshot import EvidenceSnapshot
from pulse.analyst.tools.registry import call
from pulse.analyst.tools.spec import ToolResult

MAX_EVENTS = 200


@dataclass
class AnalystRequest:
    question: str
    thread_id: str | None = None
    subject: SubjectRef | None = None
    carry: Entities | None = None  # structured follow-up state from the thread (Phase 10)
    carry_intent: str | None = None  # the previous turn's intent, for follow-ups with no intent words of their own
    prior_claims: list = field(default_factory=list)  # non-stale validated claims of earlier turns (context, not evidence)
    request_id: str = field(default_factory=lambda: uuid.uuid4().hex[:12])


@dataclass
class ExecutionRecord:
    request_id: str
    thread_id: str | None
    session_id: str
    run_id: str
    execution_id: str = field(default_factory=lambda: "exec-" + uuid.uuid4().hex[:12])
    plan_id: str | None = None
    plan: dict | None = None
    model: str = "deterministic"
    provider: str = "none"
    analysis_mode: AnalysisMode = AnalysisMode.DETERMINISTIC
    prompt_version: str | None = None
    intent: str | None = None
    entities: dict = field(default_factory=dict)
    tool_calls: list[dict] = field(default_factory=list)
    token_usage: dict = field(default_factory=lambda: {"input": 0, "output": 0, "requests": 0})
    cost_usd: float | str | None = 0.0
    as_of: dict = field(default_factory=dict)
    started_at: float = field(default_factory=time.time)
    finished_at: float | None = None
    status: str = State.RECEIVED.value
    lifecycle: list[str] = field(default_factory=list)
    validation_errors: list[str] = field(default_factory=list)
    abstain_reason: str | None = None
    replans: int = 0
    answer: ValidatedAnswer | None = None
    stale_claims: list[dict] = field(default_factory=list)  # earlier turns' claims whose evidence changed (Phase 10.3)
    followups: list[dict] = field(default_factory=list)  # deterministic suggested next questions (Phase 10.5)
    events: list[dict] = field(default_factory=list)
    trace: list[ToolResult] = field(default_factory=list, repr=False)  # tool results of this execution (validator input)

    @property
    def live(self) -> bool:  # queued or running: never evicted from the store
        return self.finished_at is None

    def emit(self, kind: str, data: Any) -> None:
        if kind == "state":  # L5: GET /executions shows the current lifecycle state mid-run
            self.status = data
        if len(self.events) < MAX_EVENTS:
            self.events.append({"seq": len(self.events), "type": kind, "data": data, "t": round(time.time() - self.started_at, 4)})

    def public(self, include_answer: bool = True) -> dict:
        out = {k: getattr(self, k) for k in ("execution_id", "request_id", "thread_id", "session_id", "run_id", "plan_id", "model", "provider",
                                              "prompt_version", "intent", "entities", "token_usage", "cost_usd", "as_of", "started_at",
                                              "finished_at", "status", "lifecycle", "validation_errors", "abstain_reason", "replans",
                                              "stale_claims", "followups")}
        out["analysis_mode"] = self.analysis_mode.value
        out["tool_call_count"] = len(self.tool_calls)
        if include_answer:
            out["answer"] = self.answer.model_dump(mode="json") if self.answer else None
        return out


class AnalystEngine(Protocol):
    name: str

    async def run(self, request: AnalystRequest, snapshot: EvidenceSnapshot, policy: Policy, cancel: asyncio.Event,
                  record: ExecutionRecord) -> ExecutionRecord: ...


class LimitExceeded(Exception):
    def __init__(self, reason: str) -> None:
        super().__init__(reason)
        self.reason = reason


class Cancelled(Exception):
    pass


class PlanRunner:
    """Executes plan steps: independent steps in parallel (bounded), dependent ones in order; identical calls cached."""

    def __init__(self, snapshot: EvidenceSnapshot, policy: Policy, cancel: asyncio.Event, record: ExecutionRecord) -> None:
        self.snapshot, self.policy, self.cancel, self.record = snapshot, policy, cancel, record
        self.cache: dict[str, ToolResult] = {}
        self.calls = 0
        self.strikes = 0
        self.sem = asyncio.Semaphore(policy.max_concurrent_tools)
        self.trace: list[ToolResult] = []

    async def call(self, tool_id: str, args: dict, step_id: str = "-") -> ToolResult:
        if self.cancel.is_set():
            raise Cancelled()
        key = tool_id + json.dumps(args, sort_keys=True, default=str)
        if key in self.cache:
            self.strikes += 1
            self.record.tool_calls.append({"step_id": step_id, "tool_id": tool_id, "args": args, "cached": True, "ok": self.cache[key].ok})
            if self.strikes > 2:
                raise LimitExceeded("REPEATED_TOOL_CALLS")
            return self.cache[key]
        if self.calls >= self.policy.max_tool_calls:
            raise LimitExceeded("MAX_TOOL_CALLS")
        self.calls += 1
        async with self.sem:
            res = await call(tool_id, self.snapshot, args)
        self.cache[key] = res
        self.trace.append(res)
        self.record.trace.append(res)
        entry = {"step_id": step_id, "tool_id": tool_id, "args": args, "ok": res.ok, "error_code": res.error_code,
                 "latency_ms": res.latency_ms, "bytes": res.bytes, "cached": False, "truncated": res.truncated,
                 "integrity_status": res.integrity_status, "evidence_class": res.evidence_class.value}
        self.record.tool_calls.append(entry)
        self.record.emit("tool", entry)
        return res

    async def run_plan(self, plan: Plan) -> dict[str, ToolResult]:
        if len(plan.steps) > self.policy.max_steps:
            raise LimitExceeded("MAX_STEPS")
        done: dict[str, ToolResult] = {}
        pending = list(plan.steps)
        while pending:
            ready = [s for s in pending if set(s.depends_on) <= set(done)]
            results = await asyncio.gather(*(self.call(s.tool_id, s.args, s.step_id) for s in ready))
            for s, r in zip(ready, results):
                done[s.step_id] = r
            pending = [s for s in pending if s.step_id not in done]
        return done


def review(results: dict[str, ToolResult]) -> tuple[str, str | None]:
    """Deterministic REVIEWING: ('proceed'|'partial'|'replan'|'abstain', reason)."""
    if not results:
        return "abstain", "NO_RESULTS"
    failed = [r for r in results.values() if not r.ok]
    if len(failed) == len(results):
        retryable = [r for r in failed if r.error_code in {"UNKNOWN_STINT", "NO_DATA", "OUTPUT_TOO_LARGE"}]
        return ("replan", failed[0].error_code) if retryable else ("abstain", f"TOOLS_FAILED:{failed[0].error_code}")
    if failed:
        return "partial", f"SOME_TOOLS_FAILED:{','.join(sorted({r.error_code or '?' for r in failed}))}"
    return "proceed", None


async def guarded(record: ExecutionRecord, lc: Lifecycle, policy: Policy, cancel: asyncio.Event, body) -> ExecutionRecord:
    """Run an engine body under the wall-clock deadline and cancellation; map limits to labelled outcomes."""
    async def watch_cancel():
        await cancel.wait()

    work = asyncio.ensure_future(body())
    watcher = asyncio.ensure_future(watch_cancel())
    try:
        done, _ = await asyncio.wait({work, watcher}, timeout=policy.max_execution_s, return_when=asyncio.FIRST_COMPLETED)
        if work in done:
            work.result()
        elif watcher in done:
            work.cancel()
            _finish(record, lc, State.CANCELLED, "CANCELLED_BY_CLIENT")
        else:
            work.cancel()
            _finish(record, lc, State.FAILED, "DEADLINE_EXCEEDED")
    except Cancelled:
        _finish(record, lc, State.CANCELLED, "CANCELLED_BY_CLIENT")
    except LimitExceeded as e:
        _finish(record, lc, State.ABSTAINED, f"LIMIT:{e.reason}")
    except Exception as e:  # never leak an exception to the API
        _finish(record, lc, State.FAILED, f"INTERNAL:{type(e).__name__}")
    finally:
        watcher.cancel()
        if not lc.terminal:
            _finish(record, lc, State.FAILED, "INTERNAL:NO_TERMINAL_STATE")
    return record


def _finish(record: ExecutionRecord, lc: Lifecycle, state: State, reason: str | None) -> None:
    if not lc.terminal:
        if not allowed(lc.state, state):
            # A limit hit mid-execution is reviewed first (EXECUTING -> REVIEWING -> ABSTAINED); anything else fails.
            if lc.state == State.EXECUTING and allowed(State.REVIEWING, state):
                lc.to(State.REVIEWING)
            else:
                state = State.FAILED
        lc.to(state)
    record.abstain_reason = record.abstain_reason or reason
    record.status = lc.state.value
    record.lifecycle = list(lc.history)
    record.finished_at = time.time()
