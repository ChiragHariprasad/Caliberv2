"""LLM engine (Phase 9): Pydantic AI planner + executor behind the same AnalystEngine contract as the deterministic
engine. Same tools (via PlanRunner, so limits, cache and validation apply), same lifecycle, same deterministic review,
same validator. Any failure after bounded retries ends as the labelled deterministic fallback, never a fake success.

This module and pulse/llm are the only places allowed to import pydantic_ai (boundary test).
"""
from __future__ import annotations

import asyncio
import time
from contextlib import nullcontext
from dataclasses import dataclass
from typing import Any, Callable

from pydantic import ValidationError
from pydantic_ai import Agent, ModelRetry, RunContext, Tool
from pydantic_ai.exceptions import UnexpectedModelBehavior
from pydantic_ai.usage import RunUsage, UsageLimits

from pulse.analyst.domain.answer import AnalysisMode, DraftAnswer
from pulse.analyst.domain.lifecycle import Lifecycle, State
from pulse.analyst.domain.plan import Plan, Policy
from pulse.analyst.engine import prompts
from pulse.analyst.engine.deterministic import DeterministicEngine, NeedClarification, _abstain, _clarify, interpret, plan_for_compound
from pulse.analyst.engine.protocol import AnalystRequest, Cancelled, ExecutionRecord, LimitExceeded, PlanRunner, _finish, guarded, review
from pulse.analyst.intents import IntentClass, classify
from pulse.analyst.snapshot import EvidenceSnapshot
from pulse.analyst.tools.registry import TOOLS, TOOLSETS
from pulse.analyst.tools.spec import ToolError, _validate_entities
from pulse.analyst.verify.grounding import finalize, validate
from pulse.llm.errors import ErrorClass, LLMError, with_retries
from pulse.llm.usage import UsageRecord, cost


@dataclass
class AnalystDeps:
    snapshot: EvidenceSnapshot
    runner: PlanRunner
    toolset: tuple[str, ...]
    policy: Policy


FAILOVER_CLASSES = frozenset({ErrorClass.RATE_LIMIT.value, ErrorClass.SERVER.value, ErrorClass.MODEL_UNAVAILABLE.value,
                              ErrorClass.TIMEOUT.value, ErrorClass.NETWORK.value, ErrorClass.AUTH.value})


class _Fallback(Exception):
    def __init__(self, reason: str) -> None:
        super().__init__(reason)
        self.reason = reason


def _leaf(exc: BaseException, kinds: tuple[type[BaseException], ...]) -> BaseException | None:
    """Our own control exceptions may arrive wrapped (exception groups from concurrent tool calls, __cause__)."""
    seen: set[int] = set()
    stack = [exc]
    while stack:
        e = stack.pop()
        if id(e) in seen:
            continue
        seen.add(id(e))
        if isinstance(e, kinds):
            return e
        stack += list(getattr(e, "exceptions", ()) or ())
        stack += [x for x in (e.__cause__, e.__context__) if x is not None]
    return None


def toolset_for(intent: IntentClass, question: str) -> tuple[str, ...]:
    if intent == IntentClass.COMPOUND:
        _, hits = classify(question)
        ids = [t for h in hits[:2] for t in TOOLSETS.get(h.value, ())]
        return tuple(dict.fromkeys(ids))[:12]
    return TOOLSETS.get(intent.value, ())


def tool_adapters(toolset: tuple[str, ...]) -> list[Tool]:
    """Expose ToolSpecs to the model. Our input validation, entity checks, timeouts, output caps and per-execution
    limits all run inside (PlanRunner.call); errors return as ok=false results the model can read."""
    def make(tid: str):
        async def fn(ctx: RunContext[AnalystDeps], **kwargs: Any) -> dict:
            res = await ctx.deps.runner.call(tid, kwargs, step_id="llm")
            return res.model_dump(mode="json", exclude_none=True)
        return fn

    return [Tool.from_schema(make(tid), name=tid, description=TOOLS[tid].description,
                             json_schema=TOOLS[tid].input_model.model_json_schema(), takes_ctx=True) for tid in toolset]


def check_plan(plan: Plan, deps: AnalystDeps) -> list[str]:
    """Plan validity: known tools of the intent's toolset, strict args, entities in the session, no future laps,
    within step limits. (Acyclic dependencies are enforced by the Plan model itself.)"""
    errors = []
    if len(plan.steps) > deps.policy.max_steps:
        errors.append(f"too many steps ({len(plan.steps)} > {deps.policy.max_steps})")
    for st in plan.steps:
        if st.tool_id not in deps.toolset:
            errors.append(f"{st.step_id}: tool {st.tool_id!r} is not available for this question")
            continue
        try:
            args = TOOLS[st.tool_id].input_model.model_validate(st.args)
            _validate_entities(deps.snapshot, args)
        except ValidationError as e:
            errors.append(f"{st.step_id}: invalid args {e.errors(include_url=False, include_input=False)[:2]}")
        except ToolError as e:
            errors.append(f"{st.step_id}: {e.code}: {e}")
    return errors


class LLMEngine:
    name = "llm"

    def __init__(self, model: Any, *, model_key: str, model_id: str, provider: str = "groq", router: Any = None, route: Any = None,
                 entry: Any = None, model_settings: dict | None = None, model_factory: Callable[[Any], tuple[Any, dict]] | None = None) -> None:
        self.model, self.model_key, self.model_id, self.provider = model, model_key, model_id, provider
        self.router, self.route, self.entry = router, route, entry
        self.model_settings = model_settings or {}
        self.model_factory = model_factory  # route -> (model, settings); enables failover
        self.failed_over = False

    # ---- public ---------------------------------------------------------------------------------------------
    async def run(self, request: AnalystRequest, snapshot: EvidenceSnapshot, policy: Policy, cancel: asyncio.Event,
                  record: ExecutionRecord, fallback_reason: str | None = None) -> ExecutionRecord:
        t0 = time.monotonic()
        reason = await self._attempt(request, snapshot, policy, cancel, record, t0)
        if reason is None:
            return record
        # Labelled deterministic fallback with the remaining wall-clock budget. The LLM attempt stays in the events.
        record.emit("fallback", {"reason": reason, "llm_lifecycle": list(record.lifecycle)})
        record.status, record.lifecycle, record.abstain_reason = State.RECEIVED.value, [], None
        record.validation_errors, record.answer, record.plan, record.plan_id, record.replans = [], None, None, None, 0
        remaining = max(0.5, policy.max_execution_s - (time.monotonic() - t0))
        det = DeterministicEngine(AnalysisMode.DETERMINISTIC_FALLBACK)
        await det.run(request, snapshot, policy.model_copy(update={"max_execution_s": remaining}), cancel, record, fallback_reason=reason)
        record.model, record.provider = f"deterministic (after {self.model_id})", self.provider
        return record

    # ---- the LLM attempt ---------------------------------------------------------------------------------------
    async def _attempt(self, request: AnalystRequest, snapshot: EvidenceSnapshot, policy: Policy, cancel: asyncio.Event,
                       record: ExecutionRecord, t0: float) -> str | None:
        """Returns None when the execution is finished (answered, legitimately abstained, cancelled, out of time),
        or the reason to fall back to the deterministic engine."""
        record.analysis_mode = AnalysisMode.LLM_VERIFIED
        record.model, record.provider, record.prompt_version = self.model_id, self.provider, prompts.PROMPT_VERSION
        record.as_of = snapshot.as_of.as_dict()
        lc = Lifecycle(on_change=lambda s: record.emit("state", s.value))
        usage = RunUsage()
        limits = UsageLimits(request_limit=policy.max_llm_requests, tool_calls_limit=policy.max_tool_calls,
                             input_tokens_limit=policy.max_input_tokens, output_tokens_limit=policy.max_output_tokens)
        deadline = t0 + policy.max_execution_s
        retries = {"n": 0}

        async def body() -> None:
            try:
                await self._body(request, snapshot, policy, cancel, record, lc, usage, limits, deadline, retries)
            except _Fallback as fb:
                _finish(record, lc, State.FAILED, f"FALLBACK:{fb.reason}")

        try:
            await guarded(record, lc, policy, cancel, body)
        finally:
            self._account(record, usage, t0, retries["n"])
        r = record.abstain_reason or ""
        if record.status == State.FAILED.value and r.startswith(("FALLBACK:", "INTERNAL:")):
            return r.split(":", 1)[1] if r.startswith("FALLBACK:") else r
        if record.status == State.ABSTAINED.value and r.startswith("LIMIT:"):
            return r
        return None

    async def _body(self, request, snapshot, policy, cancel, record, lc, usage, limits, deadline, retries) -> None:
        lc.to(State.INTERPRETING)
        intent, entities = interpret(request, snapshot)
        record.intent, record.entities = intent.value, entities.as_dict()
        clarification = entities.clarification
        if intent != IntentClass.OUT_OF_SCOPE and not clarification:
            try:  # same gate as the deterministic engine: a model never picks drivers or stints the user did not name
                plan_for_compound(intent, request, entities, snapshot)
            except NeedClarification as nc:
                clarification = nc.c
        if intent == IntentClass.OUT_OF_SCOPE:
            record.analysis_mode = AnalysisMode.DETERMINISTIC  # decided before any model call: not an LLM answer
            return _abstain(record, lc, snapshot, "OUT_OF_SCOPE", "That is outside what I can answer about this session.", None)
        if clarification:
            record.analysis_mode = AnalysisMode.DETERMINISTIC  # decided before any model call: not an LLM answer
            return _clarify(record, lc, snapshot, clarification, None)
        toolset = toolset_for(intent, request.question)
        runner = PlanRunner(snapshot, policy, cancel, record)
        deps = AnalystDeps(snapshot=snapshot, runner=runner, toolset=toolset, policy=policy)
        lc.to(State.PLANNING)
        plan = await self._plan(request, intent, entities, deps, usage, limits, deadline, record, retries, gap=None)
        failed_first: str | None = None
        while True:
            record.plan_id, record.plan = plan.plan_id, plan.model_dump()
            record.emit("plan", record.plan)
            lc.to(State.EXECUTING)
            results = await runner.run_plan(plan)
            lc.to(State.REVIEWING)
            verdict, why = review(results)  # deterministic review of the plan's evidence, before any drafting
            if verdict == "replan" and record.replans < policy.max_replans:
                if failed_first is None:
                    failed_first = why
                record.replans += 1
                lc.to(State.REPLANNING)
                plan = await self._plan(request, intent, entities, deps, usage, limits, deadline, record, retries, gap=why)
                continue
            break
        if verdict in {"abstain", "replan"}:
            return _abstain(record, lc, snapshot, why or "INSUFFICIENT_EVIDENCE", "I can't establish that from the available evidence.", None)
        draft = await self._draft(request, intent, entities, deps, results, usage, limits, deadline, record, retries)
        lc.to(State.VALIDATING)
        checked, errors = validate(draft, runner.trace, snapshot)
        record.validation_errors = errors
        if errors or checked is None:
            raise _Fallback("VALIDATION_FAILED")
        if checked.status == "ABSTAIN":  # the review found usable evidence: a model refusal is not a verified answer
            raise _Fallback("MODEL_ABSTAINED")
        if (verdict == "partial" or record.replans) and checked.status == "ANSWERED":
            why_note = failed_first or why or "the original step could not be completed"
            checked = checked.model_copy(update={"status": "PARTIAL", "unanswered": checked.unanswered + [f"Some evidence was unavailable ({why_note})."]})
        record.answer = finalize(checked, runner.trace, snapshot, AnalysisMode.LLM_VERIFIED, record.execution_id)
        lc.to(State.COMPLETED)
        _finish(record, lc, lc.state, None)

    # ---- planner ---------------------------------------------------------------------------------------------
    async def _plan(self, request, intent, entities, deps, usage, limits, deadline, record, retries, gap) -> Plan:
        tools = [{"name": t, "description": TOOLS[t].description, "args": TOOLS[t].input_model.model_json_schema().get("properties", {})}
                 for t in deps.toolset]
        agent: Agent[AnalystDeps, Plan] = Agent(self.model, output_type=Plan, system_prompt=prompts.SYSTEM, deps_type=AnalystDeps,
                                                 retries={"tools": 1, "output": 1})

        @agent.output_validator
        def _valid(ctx: RunContext[AnalystDeps], plan: Plan) -> Plan:
            errors = check_plan(plan, ctx.deps)
            if errors:
                raise ModelRetry("Invalid plan: " + "; ".join(errors[:8]))
            return plan

        prompt = prompts.planner_prompt(request.question, intent.value, record.entities, record.as_of, tools, deps.policy.max_steps)
        if gap:
            prompt += f"\n\nThe previous plan's results were insufficient ({gap}). Plan different tool calls for the missing evidence."
        try:
            res = await self._call(agent, prompt, deps, usage, limits, deadline, record, retries, task="plan")
            plan = res.output
            record.emit("planner", {"source": "llm", "steps": len(plan.steps)})
            return plan.model_copy(update={"plan_id": f"llm-{intent.value.lower()}-{record.replans}"})
        except UnexpectedModelBehavior as e:  # invalid plan after one bounded retry: deterministic template plan
            record.emit("planner", {"source": "template", "reason": type(e).__name__})
            try:
                return Plan(plan_id=f"tmpl-{intent.value.lower()}", steps=plan_for_compound(intent, request, entities, deps.snapshot))
            except NeedClarification as nc:
                raise _Fallback(f"PLAN_UNAVAILABLE:{nc.c.get('reason')}") from e

    # ---- executor ------------------------------------------------------------------------------------------
    async def _draft(self, request, intent, entities, deps, results, usage, limits, deadline, record, retries) -> DraftAnswer:
        agent: Agent[AnalystDeps, DraftAnswer] = Agent(self.model, output_type=DraftAnswer, system_prompt=prompts.SYSTEM,
                                                        deps_type=AnalystDeps, tools=tool_adapters(deps.toolset),
                                                        retries={"tools": 1, "output": 1})

        @agent.output_validator
        def _grounded(ctx: RunContext[AnalystDeps], draft: DraftAnswer) -> DraftAnswer:
            _, errors = validate(draft, ctx.deps.runner.trace, ctx.deps.snapshot)
            if errors:  # one bounded repair, carrying the validator's own error list
                record.emit("repair" if ctx.retry == 0 else "repair_failed", {"errors": errors[:12]})
                raise ModelRetry("The answer failed validation. Fix exactly these problems: " + "; ".join(errors[:12]))
            return draft

        payload = [{"step": k, **r.model_dump(mode="json", exclude_none=True)} for k, r in results.items()]
        prompt = prompts.executor_prompt(request.question, intent.value, record.entities, record.as_of, payload, request.prior_claims)
        try:
            res = await self._call(agent, prompt, deps, usage, limits, deadline, record, retries, task="answer")
        except UnexpectedModelBehavior as e:
            raise _Fallback("VALIDATION_FAILED_AFTER_REPAIR" if any(ev["type"] == "repair" for ev in record.events) else
                            f"INVALID_OUTPUT:{type(e).__name__}") from e
        return res.output

    # ---- provider call: router slot, bounded retries, error classes, failover ---------------------------------
    async def _call(self, agent, prompt, deps, usage, limits, deadline, record, retries, task: str):
        try:
            return await self._call_once(agent, prompt, deps, usage, limits, deadline, record, retries, task)
        except _Fallback as fb:
            alt = self._failover(fb, record)
            if alt is None:
                raise
            return await self._call_once(agent, prompt, deps, usage, limits, deadline, record, retries, task)

    def _failover(self, fb: _Fallback, record: ExecutionRecord):
        """One cross-pool failover per execution, only to a different billing group with the same capabilities."""
        if self.failed_over or not (self.router and self.route and self.model_factory) or fb.reason not in FAILOVER_CLASSES:
            return None
        alt = self.router.failover(self.route, "answer", needs_tools=True, needs_structured=True)
        if alt is None:
            return None
        self.failed_over = True
        self.model, self.model_settings = self.model_factory(alt)
        record.emit("failover", {"from": self.route.entry.key, "to": alt.entry.key, "reason": fb.reason})
        self.route, self.entry, self.model_key, self.model_id = alt, alt.entry, alt.entry.key, alt.entry.model_id
        record.model = self.model_id
        return alt

    async def _call_once(self, agent, prompt, deps, usage, limits, deadline, record, retries, task: str):
        held: dict[str, BaseException] = {}
        before = usage.input_tokens + usage.output_tokens

        async def once():
            slot = self.router.slot(self.route) if self.router and self.route else nullcontext()
            async with slot:
                try:
                    return await agent.run(prompt, model=self.model, deps=deps, usage=usage, usage_limits=limits,
                                           model_settings=self.model_settings)
                except UnexpectedModelBehavior:
                    raise
                except BaseException as exc:  # our own limit/cancel signals pass through untouched
                    own = _leaf(exc, (LimitExceeded, Cancelled))
                    if own is not None:
                        held["e"] = own
                        return None
                    raise

        def on_retry(err: LLMError, delay: float) -> None:
            retries["n"] += 1
            record.emit("retry", {"task": task, "error": err.cls.value, "delay_s": round(delay, 2)})

        try:
            res = await with_retries(once, deadline=deadline, on_retry=on_retry)
        except LLMError as err:
            if err.cls == ErrorClass.INVALID_OUTPUT and isinstance(err.__cause__, UnexpectedModelBehavior):
                raise err.__cause__ from None
            if self.router and self.route:
                self.router.report_error(self.route, err)
            record.emit("provider_error", {"task": task, "error": err.cls.value})
            if err.cls == ErrorClass.CANCELLED:
                raise Cancelled() from err
            raise _Fallback(f"{err.cls.value}") from err
        if "e" in held:
            raise held["e"]
        if res is None:
            raise _Fallback(f"EMPTY_RESULT:{task}")
        if self.router and self.route:
            self.router.report_success(self.route)
            self.router.record_request(self.route, usage.input_tokens + usage.output_tokens - before)
        return res

    def _account(self, record: ExecutionRecord, usage: RunUsage, t0: float, n_retries: int) -> None:
        c = cost(self.entry, usage.input_tokens, usage.output_tokens)
        record.token_usage = {"input": usage.input_tokens, "output": usage.output_tokens, "requests": usage.requests,
                              "tool_calls": usage.tool_calls}
        record.cost_usd = "unknown" if c is None else round(c, 6)
        if self.router is not None:
            self.router.usage.add(UsageRecord(trace_id=record.execution_id, task="analyst", model=self.model_key,
                                              input_tokens=usage.input_tokens, output_tokens=usage.output_tokens,
                                              requests=usage.requests, tool_calls=usage.tool_calls, cost_usd=c,
                                              latency_ms=round((time.monotonic() - t0) * 1000, 1), outcome=record.status,
                                              retries=n_retries))
