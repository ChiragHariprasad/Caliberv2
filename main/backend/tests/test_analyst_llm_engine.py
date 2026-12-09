"""Phase 9: LLM engine, fully offline (Pydantic AI FunctionModel / TestModel, no network). Covers the happy path,
invalid plans, the one bounded repair, validation fallback, provider errors and retries, model-initiated tool calls,
usage limits, cancellation, toolset confinement, and engine selection in the service."""
from __future__ import annotations

import asyncio
import json

import pytest

pytest.importorskip("pydantic_ai")  # the `llm` extra; without it these tests are reported skipped, never passed

from pydantic_ai.messages import ModelResponse, ToolCallPart
from pydantic_ai.models.function import AgentInfo, FunctionModel
from pydantic_ai.models.test import TestModel

from analyst_fixtures import replay_snapshots
from pulse.analyst.domain.plan import Policy
from pulse.analyst.engine.deterministic import DeterministicEngine
from pulse.analyst.engine.llm import LLMEngine, toolset_for
from pulse.analyst.engine.protocol import AnalystRequest, ExecutionRecord
from pulse.analyst.intents import IntentClass

Q = "Compare Verstappen and Norris pace"
PLAN = {"plan_id": "p", "steps": [{"step_id": "s1", "tool_id": "compare_driver_pace", "args": {"driver_a": 1, "driver_b": 4}}]}


@pytest.fixture(scope="module")
def snap():
    return replay_snapshots()["current"]


@pytest.fixture(scope="module")
def good_draft(snap):
    """A draft the validator accepts: the deterministic engine's own grounded answer for the same question."""
    rec = ExecutionRecord(request_id="t", thread_id=None, session_id=snap.session_id, run_id=snap.run_id)
    asyncio.run(DeterministicEngine().run(AnalystRequest(Q), snap, Policy(), asyncio.Event(), rec))
    a = rec.answer.model_dump(mode="json")
    return {k: a[k] for k in ("status", "narrative", "claims", "caveats", "unanswered")}


class Script:
    """FunctionModel script: planner requests (no function tools) and executor requests answered from queues."""

    __name__ = "script"

    def __init__(self, plans, drafts, before=None):
        self.plans, self.drafts, self.before = list(plans), list(drafts), before
        self.calls = {"plan": 0, "answer": 0}
        self.seen_tools: list[str] = []

    def __call__(self, messages, info: AgentInfo) -> ModelResponse:
        kind = "answer" if info.function_tools else "plan"
        self.calls[kind] += 1
        self.seen_tools = [t.name for t in info.function_tools] or self.seen_tools
        if self.before:
            r = self.before(kind, self.calls[kind], messages)
            if r is not None:
                return r
        q = self.plans if kind == "plan" else self.drafts
        out = q.pop(0) if len(q) > 1 else q[0]
        return ModelResponse(parts=[ToolCallPart(tool_name=info.output_tools[0].name, args=out)])


def _run(snap, model, policy=None, cancel=None, router=None, route=None, q=Q):
    eng = LLMEngine(model, model_key="test", model_id="test-model", router=router, route=route)
    rec = ExecutionRecord(request_id="t", thread_id=None, session_id=snap.session_id, run_id=snap.run_id)
    asyncio.run(eng.run(AnalystRequest(q), snap, policy or Policy(), cancel or asyncio.Event(), rec))
    return rec


def _types(rec):
    return [e["type"] for e in rec.events]


def test_happy_path_is_llm_verified(snap, good_draft):
    s = Script([PLAN], [good_draft])
    rec = _run(snap, FunctionModel(s))
    assert rec.status == "COMPLETED", (rec.abstain_reason, rec.validation_errors)
    assert rec.answer.analysis_mode.value == "LLM_VERIFIED" and rec.validation_errors == []
    assert rec.prompt_version and rec.model == "test-model"
    assert rec.token_usage["requests"] == 2 and rec.token_usage["input"] > 0
    assert rec.cost_usd == "unknown"  # no price for the test model: reported unknown, never 0
    assert [c["tool_id"] for c in rec.tool_calls] == ["compare_driver_pace"]
    assert "REVIEWING" in rec.lifecycle and rec.lifecycle[-1] == "COMPLETED"


def test_invalid_plan_retried_then_template(snap, good_draft):
    bad = {"plan_id": "p", "steps": [{"step_id": "s1", "tool_id": "get_session_summary", "args": {}}]}  # not in DRIVER_PACE set
    s = Script([bad], [good_draft])
    rec = _run(snap, FunctionModel(s))
    assert s.calls["plan"] == 2  # one bounded retry with the validator's error
    assert any(e["type"] == "planner" and e["data"]["source"] == "template" for e in rec.events)
    assert rec.status == "COMPLETED" and rec.answer.analysis_mode.value == "LLM_VERIFIED"


def test_invalid_plan_fixed_on_retry(snap, good_draft):
    bad = {"plan_id": "p", "steps": [{"step_id": "s1", "tool_id": "compare_driver_pace", "args": {"driver_a": 1, "driver_b": 999}}]}
    s = Script([bad, PLAN], [good_draft])
    rec = _run(snap, FunctionModel(s))
    assert s.calls["plan"] == 2 and any(e["type"] == "planner" and e["data"]["source"] == "llm" for e in rec.events)
    assert rec.status == "COMPLETED"


def test_one_repair_then_verified(snap, good_draft):
    wrong = {**good_draft, "narrative": good_draft["narrative"].replace("84.35", "83.10")}  # invented number
    s = Script([PLAN], [wrong, good_draft])
    rec = _run(snap, FunctionModel(s))
    assert "repair" in _types(rec) and s.calls["answer"] == 2
    assert rec.status == "COMPLETED" and rec.answer.analysis_mode.value == "LLM_VERIFIED"
    assert "83.10" not in rec.answer.narrative


def test_validation_failure_after_repair_falls_back_labelled(snap, good_draft):
    wrong = {**good_draft, "narrative": good_draft["narrative"].replace("84.35", "83.10")}
    s = Script([PLAN], [wrong])
    rec = _run(snap, FunctionModel(s))
    assert s.calls["answer"] == 2  # exactly one repair
    assert rec.answer.analysis_mode.value == "DETERMINISTIC_FALLBACK"
    assert rec.answer.fallback_reason == "VALIDATION_FAILED_AFTER_REPAIR"
    assert rec.status == "COMPLETED" and "fallback" in _types(rec) and "83.10" not in rec.answer.narrative


def test_model_initiated_tool_call_goes_through_runner(snap, good_draft):
    def before(kind, n, messages):
        if kind == "answer" and n == 1:
            return ModelResponse(parts=[ToolCallPart(tool_name="get_driver_state", args={"driver_number": 1})])
        return None

    s = Script([PLAN], [good_draft], before)
    rec = _run(snap, FunctionModel(s))
    assert [c["tool_id"] for c in rec.tool_calls] == ["compare_driver_pace", "get_driver_state"]
    assert rec.status == "COMPLETED"


def test_toolset_is_confined_to_intent(snap, good_draft):
    s = Script([PLAN], [good_draft])
    _run(snap, FunctionModel(s))
    assert set(s.seen_tools) == set(toolset_for(IntentClass.DRIVER_PACE, Q))
    assert "get_session_summary" not in s.seen_tools


def test_unknown_tool_call_from_model_is_rejected(snap, good_draft):
    def before(kind, n, messages):
        if kind == "answer" and n == 1:
            return ModelResponse(parts=[ToolCallPart(tool_name="delete_everything", args={})])
        return None

    rec = _run(snap, FunctionModel(Script([PLAN], [good_draft], before)))
    assert "delete_everything" not in [c["tool_id"] for c in rec.tool_calls]
    assert rec.answer is not None and rec.status in {"COMPLETED", "ABSTAINED"}


class HTTPError(Exception):
    def __init__(self, status, headers=None):
        super().__init__(f"HTTP {status}")
        self.status_code = status
        self.response = type("R", (), {"status_code": status, "headers": headers or {}})()


def test_rate_limit_is_retried(snap, good_draft):
    def before(kind, n, messages):
        if kind == "plan" and n == 1:
            raise HTTPError(429, {"retry-after": "0.01"})
        return None

    rec = _run(snap, FunctionModel(Script([PLAN], [good_draft], before)))
    assert any(e["type"] == "retry" and e["data"]["error"] == "RateLimit" for e in rec.events)
    assert rec.status == "COMPLETED" and rec.answer.analysis_mode.value == "LLM_VERIFIED"


def test_auth_error_not_retried_falls_back_and_cools_down(snap, good_draft):
    from pulse.llm.router import LLMRouter

    router = LLMRouter(enabled=True, api_key_present=True, sdk_available=True)
    route = router.select("answer")
    calls = {"n": 0}

    def before(kind, n, messages):
        calls["n"] += 1
        raise HTTPError(401)

    rec = _run(snap, FunctionModel(Script([PLAN], [good_draft], before)), router=router, route=route)
    assert calls["n"] == 1  # never retried
    assert rec.answer.analysis_mode.value == "DETERMINISTIC_FALLBACK" and rec.answer.fallback_reason == "AuthError"
    assert rec.status == "COMPLETED"
    assert router.health()["status"] != "HEALTHY"  # auth cooldown recorded
    assert router.usage.records and router.usage.records[-1].model == "test"


def test_usage_limit_ends_in_labelled_fallback(snap, good_draft):
    rec = _run(snap, FunctionModel(Script([PLAN], [good_draft])), policy=Policy(max_llm_requests=1))
    assert rec.answer.analysis_mode.value == "DETERMINISTIC_FALLBACK" and rec.answer.fallback_reason == "BudgetExceeded"


def test_cancel_is_not_a_fallback(snap, good_draft):
    cancel = asyncio.Event()

    def before(kind, n, messages):
        cancel.set()
        return None

    rec = _run(snap, FunctionModel(Script([PLAN], [good_draft], before)), cancel=cancel)
    assert rec.status == "CANCELLED" and rec.answer is None and "fallback" not in _types(rec)


def test_out_of_scope_needs_no_model(snap):
    s = Script([PLAN], [{}])
    rec = _run(snap, FunctionModel(s), q="Who will win the championship next year?")
    assert rec.status == "ABSTAINED" and s.calls == {"plan": 0, "answer": 0}


def test_testmodel_garbage_never_crashes(snap):
    """TestModel fills schemas with arbitrary values: whatever happens, the result is labelled and validated."""
    rec = _run(snap, TestModel(call_tools=[]))
    assert rec.status in {"COMPLETED", "ABSTAINED", "FAILED"}
    if rec.answer is not None:
        assert rec.answer.analysis_mode.value in {"LLM_VERIFIED", "DETERMINISTIC_FALLBACK"}
        assert rec.validation_errors == [] or rec.answer.analysis_mode.value == "DETERMINISTIC_FALLBACK"


def test_no_question_or_prompt_text_in_events(snap, good_draft):
    rec = _run(snap, FunctionModel(Script([PLAN], [good_draft])))
    blob = json.dumps(rec.events, default=str)
    assert Q not in blob and "PULSE Race Analyst" not in blob


# ---- engine selection in the service ---------------------------------------------------------------------------
def test_service_engine_selection(monkeypatch, tmp_path):
    from pulse.analyst.service import AnalystService
    from pulse.config import get_settings
    from pulse.llm import router as router_mod

    svc = AnalystService(audit_dir=str(tmp_path), log_prompts=False, store_provider=lambda: None)
    s = get_settings()
    monkeypatch.setattr(s, "llm_enabled", False)
    eng, why = svc.engine()
    assert type(eng).__name__ == "DeterministicEngine" and eng.mode.value == "DETERMINISTIC" and why is None

    monkeypatch.setattr(s, "llm_enabled", True)
    router_mod.reset_llm_router()
    monkeypatch.setattr(router_mod, "get_llm_router", lambda: router_mod.LLMRouter(enabled=True, api_key_present=False, sdk_available=True))
    eng, why = svc.engine()
    assert eng.mode.value == "DETERMINISTIC_FALLBACK" and why.startswith("LLM_")

    monkeypatch.setattr(router_mod, "get_llm_router", lambda: router_mod.LLMRouter(enabled=True, api_key_present=True, sdk_available=True))
    monkeypatch.setattr(s, "groq_api_key", "test-not-a-real-key")
    eng, why = svc.engine()
    assert type(eng).__name__ == "LLMEngine" and why is None and eng.model_id == s.llm_model  # configured model preferred


# ---- more Phase 9.5 cases ---------------------------------------------------------------------------------------
def test_parallel_tool_calls_in_one_turn(snap, good_draft):
    def before(kind, n, messages):
        if kind == "answer" and n == 1:
            return ModelResponse(parts=[ToolCallPart(tool_name="get_driver_state", args={"driver_number": 1}),
                                        ToolCallPart(tool_name="get_driver_state", args={"driver_number": 4})])
        return None

    rec = _run(snap, FunctionModel(Script([PLAN], [good_draft], before)))
    assert sorted(c["args"].get("driver_number", 0) for c in rec.tool_calls if c["tool_id"] == "get_driver_state") == [1, 4]
    assert rec.status == "COMPLETED"


def test_invalid_tool_args_from_model_return_error_not_crash(snap, good_draft):
    def before(kind, n, messages):
        if kind == "answer" and n == 1:
            return ModelResponse(parts=[ToolCallPart(tool_name="get_driver_state", args={"driver_number": "max", "rm": 1})])
        return None

    rec = _run(snap, FunctionModel(Script([PLAN], [good_draft], before)))
    assert rec.status == "COMPLETED" and rec.answer.analysis_mode.value == "LLM_VERIFIED"


@pytest.mark.parametrize("bad", [
    {},                                                   # empty
    {"status": "ANSWERED", "narrative": 42},              # wrong type
    {"status": "MAYBE", "narrative": "x"},                # bad enum
    "EXTRA",                                              # extra field (filled below)
])
def test_malformed_output_falls_back_labelled(snap, good_draft, bad):
    if bad == "EXTRA":
        bad = {**good_draft, "secret_reasoning": "..."}
    rec = _run(snap, FunctionModel(Script([PLAN], [bad])))
    assert rec.answer.analysis_mode.value == "DETERMINISTIC_FALLBACK"
    assert rec.answer.fallback_reason.startswith("INVALID_OUTPUT")
    assert rec.validation_errors == []  # the deterministic answer that replaced it is itself valid


def test_fabricated_refs_rejected(snap, good_draft):
    fake = json.loads(json.dumps(good_draft))
    fake["claims"][0]["evidence_refs"] = ["f-deadbeef00"]
    s = Script([PLAN], [fake])
    rec = _run(snap, FunctionModel(s))
    assert s.calls["answer"] == 2 and rec.answer.analysis_mode.value == "DETERMINISTIC_FALLBACK"
    assert "f-deadbeef00" not in json.dumps(rec.answer.model_dump(mode="json"))


def test_replan_path(snap, good_draft):
    empty = {"plan_id": "p", "steps": [{"step_id": "s1", "tool_id": "compare_driver_pace",
                                        "args": {"driver_a": 1, "driver_b": 4, "lap_from": 1, "lap_to": 1}}]}
    s = Script([empty, PLAN], [good_draft])
    rec = _run(snap, FunctionModel(s))
    assert rec.tool_calls[0]["ok"] is False
    assert rec.replans == 1 and "REPLANNING" in rec.lifecycle and s.calls["plan"] == 2
    assert rec.status == "COMPLETED" and rec.answer.analysis_mode.value == "LLM_VERIFIED"


def test_deadline_ends_failed_not_hung(snap):
    async def slow(messages, info):
        await asyncio.sleep(5)

    import time as _t
    t0 = _t.perf_counter()
    rec = _run(snap, FunctionModel(slow), policy=Policy(max_execution_s=0.3))
    assert _t.perf_counter() - t0 < 2 and rec.status == "FAILED" and rec.abstain_reason == "DEADLINE_EXCEEDED"


def test_failover_to_other_billing_group(snap, good_draft):
    from pulse.llm.registry import QuotaPool
    from pulse.llm.router import LLMRouter

    pools = (QuotaPool("a", "bg-a", 2, 30, 8000, models=("groq:gpt-oss-120b",)),
             QuotaPool("b", "bg-b", 2, 30, 8000, models=("groq:gpt-oss-120b",)))
    router = LLMRouter(enabled=True, api_key_present=True, sdk_available=True, pools=pools)
    route = router.select("answer")

    def down(kind, n, messages):
        raise HTTPError(401)

    eng = LLMEngine(FunctionModel(Script([PLAN], [good_draft], down)), model_key="groq:gpt-oss-120b", model_id="primary",
                    router=router, route=route, model_factory=lambda r: (FunctionModel(Script([PLAN], [good_draft])), {}))
    rec = ExecutionRecord(request_id="t", thread_id=None, session_id=snap.session_id, run_id=snap.run_id)
    asyncio.run(eng.run(AnalystRequest(Q), snap, Policy(), asyncio.Event(), rec))
    fo = [e for e in rec.events if e["type"] == "failover"]
    assert len(fo) == 1 and eng.route.pool.billing_group != route.pool.billing_group
    assert rec.status == "COMPLETED" and rec.answer.analysis_mode.value == "LLM_VERIFIED"


def test_no_failover_within_one_billing_group(snap, good_draft):
    from pulse.llm.router import LLMRouter

    router = LLMRouter(enabled=True, api_key_present=True, sdk_available=True)  # default: one billing group
    route = router.select("answer")
    made = []

    def down(kind, n, messages):
        raise HTTPError(401)

    eng = LLMEngine(FunctionModel(Script([PLAN], [good_draft], down)), model_key="k", model_id="m", router=router, route=route,
                    model_factory=lambda r: made.append(r) or (FunctionModel(Script([PLAN], [good_draft])), {}))
    rec = ExecutionRecord(request_id="t", thread_id=None, session_id=snap.session_id, run_id=snap.run_id)
    asyncio.run(eng.run(AnalystRequest(Q), snap, Policy(), asyncio.Event(), rec))
    assert made == [] and rec.answer.analysis_mode.value == "DETERMINISTIC_FALLBACK"


def test_api_answers_carry_mode_when_llm_selected(snap, good_draft, monkeypatch, tmp_path):
    """Nothing downstream cares which engine ran: the service records and audits an LLM execution like any other."""
    from pulse.analyst.service import AnalystService

    svc = AnalystService(audit_dir=str(tmp_path), log_prompts=False, store_provider=lambda: None)
    eng = LLMEngine(FunctionModel(Script([PLAN], [good_draft])), model_key="test", model_id="test-model")
    monkeypatch.setattr(svc, "engine", lambda: (eng, None))
    rec = ExecutionRecord(request_id="t", thread_id=None, session_id=snap.session_id, run_id=snap.run_id)
    asyncio.run(svc._run(AnalystRequest(Q), rec, snap, asyncio.Event()))
    assert rec.answer is not None and rec.answer.analysis_mode.value == "LLM_VERIFIED"
    line = json.loads((tmp_path / "executions.jsonl").read_text(encoding="utf-8").splitlines()[-1])
    assert line["analysis_mode"] == "LLM_VERIFIED" and Q not in json.dumps(line)
