"""Analyst runtime: owns the store, audit log, global concurrency bound, per-client rate limit and execution tasks.

Created in the app lifespan only when PULSE_ANALYST_ENABLED is true. Executions run in their own asyncio tasks;
nothing here is awaited from the event bus or from Fusion.
"""
from __future__ import annotations

import asyncio
import logging
import time
from collections import deque
from typing import Any

from pulse.analyst.access import AnalystDataAccess
from pulse.analyst.domain.answer import AnalysisMode
from pulse.analyst.domain.lifecycle import TERMINAL, State
from pulse.analyst.domain.plan import Policy
from pulse.analyst.domain.subject import SubjectRef
from pulse.analyst.engine.deterministic import DeterministicEngine
from pulse.analyst.engine.protocol import AnalystRequest, ExecutionRecord
from pulse.analyst.snapshot import build_snapshot
from pulse.analyst.conversation.context import build_context
from pulse.analyst.conversation.followups import suggest
from pulse.analyst.conversation.thread import turn_from_record
from pulse.analyst.store import MAX_TURNS, AuditLog, ExecutionStore, Thread

MAX_QUEUED = 32  # queued + running executions; each holds a snapshot

logger = logging.getLogger("pulse.analyst")

TERMINAL_STATUS = {s.value for s in TERMINAL}


class AnalystError(Exception):
    def __init__(self, status: int, code: str, message: str) -> None:
        super().__init__(message)
        self.status, self.code, self.message = status, code, message


class AnalystService:
    def __init__(self, *, audit_dir: str, log_prompts: bool = False, max_concurrent: int = 4, rate_per_min: int = 20,
                 policy: Policy | None = None, store_provider) -> None:
        self.store = ExecutionStore()
        self.audit = AuditLog(audit_dir, log_prompts=log_prompts)
        self.sem = asyncio.Semaphore(max_concurrent)
        self.rate_per_min = rate_per_min
        self.policy = policy or Policy()
        self.tasks: dict[str, asyncio.Task] = {}
        self.cancels: dict[str, asyncio.Event] = {}
        self._hits: dict[str, deque[float]] = {}
        self._store_provider = store_provider
        self.streams: dict[object, float] = {}  # open SSE streams -> start time (api.MAX_SSE_STREAMS)

    # ---- state access -------------------------------------------------------------------------------------
    def access(self) -> AnalystDataAccess:
        # The store is injected by the app lifespan: pulse.analyst never imports PULSE state modules.
        store = self._store_provider()
        return AnalystDataAccess(store, store.agents.get("agent-06-integrity"))

    # ---- limits -------------------------------------------------------------------------------------------
    def check_rate(self, client: str) -> None:
        now = time.monotonic()
        q = self._hits.setdefault(client, deque())
        while q and now - q[0] > 60:
            q.popleft()
        if len(q) >= self.rate_per_min:
            raise AnalystError(429, "RATE_LIMITED", f"at most {self.rate_per_min} questions per minute")
        q.append(now)
        if len(self._hits) > 1000:  # bound the limiter: drop clients idle for a full window, then the oldest
            for k in [k for k, v in self._hits.items() if not v or now - v[-1] > 60]:
                del self._hits[k]
            while len(self._hits) > 1000:
                del self._hits[next(iter(self._hits))]

    # ---- threads and executions ----------------------------------------------------------------------------
    def create_thread(self) -> Thread:  # rate-limited by the API layer
        a = self.access()
        return self.store.new_thread(a.session_id(), a.run_id())

    def thread(self, thread_id: str) -> Thread:
        t = self.store.thread(thread_id)
        if t is None:
            raise AnalystError(404, "THREAD_NOT_FOUND", "unknown or expired thread")
        return t

    def execution(self, execution_id: str) -> ExecutionRecord:
        r = self.store.get(execution_id)
        if r is None:
            raise AnalystError(404, "EXECUTION_NOT_FOUND", "unknown or expired execution")
        return r

    def submit(self, thread: Thread, question: str, as_of_lap: int | None = None, subject: SubjectRef | None = None) -> ExecutionRecord:
        a = self.access()
        if (a.session_id(), a.run_id()) != (thread.session_id, thread.run_id):
            thread.stale_reason = "RUN_CHANGED"
            raise AnalystError(409, "THREAD_STALE", "the replay or session changed since this thread started; start a new thread")
        if len(self.tasks) >= MAX_QUEUED:
            raise AnalystError(503, "ANALYST_BUSY", f"{MAX_QUEUED} questions are already queued or running; try again shortly")
        if len(thread.executions) >= MAX_TURNS:
            raise AnalystError(409, "THREAD_FULL", f"a thread holds at most {MAX_TURNS} questions")
        # The snapshot is cut here, on the event loop, so it is one consistent view of authoritative state.
        snapshot = build_snapshot(a, as_of_lap=as_of_lap)
        ctx = build_context(thread.turns, question, snapshot, subject)  # structured thread state, re-validated at this as-of
        req = AnalystRequest(question=question, thread_id=thread.thread_id, subject=subject or ctx.subject, carry=ctx.carry,
                             carry_intent=ctx.carry_intent, prior_claims=ctx.prior_claims)
        rec = ExecutionRecord(request_id=req.request_id, thread_id=thread.thread_id, session_id=thread.session_id, run_id=thread.run_id)
        rec.stale_claims = ctx.stale_claims
        rec.lifecycle = [State.RECEIVED.value]
        rec.emit("state", State.RECEIVED.value)
        self.store.add(rec)
        thread.executions.append(rec.execution_id)
        cancel = asyncio.Event()
        self.cancels[rec.execution_id] = cancel
        task = asyncio.create_task(self._run(req, rec, snapshot, cancel, thread), name=f"analyst-{rec.execution_id}")
        self.tasks[rec.execution_id] = task
        task.add_done_callback(lambda _t, eid=rec.execution_id: (self.tasks.pop(eid, None), self.cancels.pop(eid, None)))
        return rec

    def engine(self):
        """(engine, fallback_reason). LLM off → DETERMINISTIC. LLM on but unusable (SDK missing, no key, cooling down,
        budget) → DETERMINISTIC_FALLBACK with the reason. Otherwise the LLM engine (imported lazily: the SDK is optional)."""
        from pulse.config import get_settings
        from pulse.llm.errors import LLMError
        from pulse.llm.router import get_llm_router

        s = get_settings()
        if not s.llm_enabled:
            return DeterministicEngine(AnalysisMode.DETERMINISTIC), None
        router = get_llm_router()
        status = router.health()["status"]
        if status != "HEALTHY":
            return DeterministicEngine(AnalysisMode.DETERMINISTIC_FALLBACK), f"LLM_{status}"
        try:
            route = router.select("answer", prefer_model_id=s.llm_model)
            from pulse.analyst.engine.llm import LLMEngine
            from pulse.llm.models import build_model, model_settings

            model = build_model(route.entry, s.groq_api_key)
        except LLMError as e:
            return DeterministicEngine(AnalysisMode.DETERMINISTIC_FALLBACK), f"LLM_{e.cls.value}"
        except ImportError:
            return DeterministicEngine(AnalysisMode.DETERMINISTIC_FALLBACK), "LLM_SDK_MISSING"
        def factory(r):
            return build_model(r.entry, s.groq_api_key), model_settings(r.entry, self.policy.max_output_tokens, r.entry.timeout_s)

        return LLMEngine(model, model_key=route.entry.key, model_id=route.entry.model_id, provider=route.entry.provider,
                         router=router, route=route, entry=route.entry, model_factory=factory,
                         model_settings=model_settings(route.entry, self.policy.max_output_tokens, route.entry.timeout_s)), None

    async def _run(self, req: AnalystRequest, rec: ExecutionRecord, snapshot: Any, cancel: asyncio.Event, thread: Thread | None = None) -> None:
        try:
            async with self.sem:
                engine, fallback = self.engine()
                await engine.run(req, snapshot, self.policy, cancel, rec, fallback_reason=fallback)
        except Exception as exc:  # the engine maps its own failures; this is the last line of defence
            logger.exception("analyst execution %s crashed", rec.execution_id)
            rec.status, rec.abstain_reason = State.FAILED.value, f"INTERNAL:{type(exc).__name__}"
            rec.finished_at = time.time()
        finally:
            try:
                asked = req.question.strip().lower()
                rec.followups = [f for f in suggest(snapshot, list((rec.entities or {}).get("drivers") or [])) if f["question"].lower() != asked]
            except Exception:  # suggestions are optional; never fail an execution over them
                logger.exception("follow-up suggestions failed for %s", rec.execution_id)
            if thread is not None:
                thread.turns.append(turn_from_record(rec, req.subject, len(thread.turns)))
            try:
                self.audit.write(rec, req.question)
            except OSError:
                logger.warning("analyst audit write failed for %s", rec.execution_id)

    def cancel(self, execution_id: str) -> ExecutionRecord:
        rec = self.execution(execution_id)
        ev = self.cancels.get(execution_id)
        if ev is not None:
            ev.set()
        return rec

    async def close(self) -> None:
        for ev in self.cancels.values():
            ev.set()
        tasks = list(self.tasks.values())
        if tasks:
            await asyncio.wait(tasks, timeout=5)
