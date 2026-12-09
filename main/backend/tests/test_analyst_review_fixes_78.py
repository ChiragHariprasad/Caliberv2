"""Regression tests for the independent review of phases 7-8 (H1, M1-M8, L1-L3, L5, L7, L8)."""
from __future__ import annotations

import asyncio
import time

import httpx
import pytest
from fastapi import FastAPI

from pulse.analyst.api import analyst_error_handler, analyst_router, execution_events
from pulse.analyst.engine.protocol import ExecutionRecord
from pulse.analyst.service import MAX_QUEUED, AnalystError, AnalystService
from pulse.analyst.store import Thread
from pulse.config import Settings, get_settings
from pulse.llm.errors import ErrorClass, LLMError, _retry_after, with_retries
from pulse.llm.registry import MODELS, QuotaPool
from pulse.llm.router import LLMRouter, pools_for


# ---- H1: no SDK-internal retries -------------------------------------------------------------------------------
def test_groq_client_has_no_internal_retries():
    pytest.importorskip("pydantic_ai")
    from pulse.llm.models import build_model

    m = build_model(MODELS["groq:gpt-oss-120b"], "test-not-a-real-key")
    assert m.client.max_retries == 0


# ---- M1: Retry-After through wrapped exceptions ----------------------------------------------------------------
class _E(Exception):
    pass


def test_retry_after_found_through_cause_and_message():
    sdk = _E()
    sdk.response = type("R", (), {"headers": {"retry-after": "4"}})()
    wrapper = _E()  # like ModelHTTPError: no headers of its own
    wrapper.headers = {"x-other": "1"}
    wrapper.__cause__ = sdk
    assert _retry_after(wrapper) == 4.0
    body = _E()
    body.body = {"error": {"message": "Rate limit reached. Please try again in 1m2.5s."}}
    assert _retry_after(body) == 62.5


# ---- L1: interpreter signals are never retried ----------------------------------------------------------------
def test_keyboard_interrupt_not_retried():
    calls = {"n": 0}

    async def boom():
        calls["n"] += 1
        raise KeyboardInterrupt

    with pytest.raises(KeyboardInterrupt):
        asyncio.run(with_retries(boom, deadline=time.monotonic() + 5, sleep=lambda s: asyncio.sleep(0)))
    assert calls["n"] == 1


# ---- L2 / L3 / M6: router ----------------------------------------------------------------------------------------
def test_local_rate_exhaustion_is_rate_limit_and_no_key_is_auth():
    pools = (QuotaPool("p", "bg", 2, rpm=1500, tpm=10**9, models=("groq:gpt-oss-120b",)),)
    r = LLMRouter(enabled=True, api_key_present=True, sdk_available=True, pools=pools, now=lambda: 100.0)
    route = r.select("answer")
    for _ in range(1500):
        r.record_request(route, 1)
    with pytest.raises(LLMError) as e:
        r.select("answer")
    assert e.value.cls == ErrorClass.RATE_LIMIT  # rpm above the old deque maxlen of 1000 is enforced
    with pytest.raises(LLMError) as e:
        LLMRouter(enabled=True, api_key_present=False, sdk_available=True).select("answer")
    assert e.value.cls == ErrorClass.AUTH


def test_configured_model_is_served():
    llama = next(e for e in MODELS.values() if "llama" in e.model_id)
    pools = pools_for(llama.model_id)
    assert llama.key in pools[0].models
    r = LLMRouter(enabled=True, api_key_present=True, sdk_available=True, pools=pools)
    assert r.select("answer", needs_structured=False, needs_tools=False, prefer_model_id=llama.model_id).entry.key == llama.key \
        or not (llama.purposes & {"answer"})
    # a structured task is still never routed to a model without strict structured output
    assert r.select("answer", prefer_model_id=llama.model_id).entry.structured_output


# ---- L7: tolerant settings ---------------------------------------------------------------------------------------
@pytest.mark.parametrize("raw", ["", "  openai/gpt-oss-120b ", "groq:gpt-oss-120b"])
def test_model_setting_tolerant(raw):
    assert Settings(_env_file=None, llm_model=raw).llm_model == "openai/gpt-oss-120b"


def test_blank_spend_cap_is_no_cap():
    assert Settings(_env_file=None, llm_daily_spend_cap_usd="").llm_daily_spend_cap_usd is None


# ---- M4: limiter bounded -------------------------------------------------------------------------------------------
def test_rate_limiter_is_bounded(tmp_path):
    svc = AnalystService(audit_dir=str(tmp_path), log_prompts=False, store_provider=lambda: None)
    for i in range(5000):
        svc.check_rate(f"client-{i}")
    assert len(svc._hits) <= 1001


# ---- M2: queue bound -----------------------------------------------------------------------------------------------
def test_queue_is_bounded(tmp_path, monkeypatch):
    svc = AnalystService(audit_dir=str(tmp_path), log_prompts=False, store_provider=lambda: None)
    acc = type("A", (), {"session_id": lambda self: "s", "run_id": lambda self: "r"})()
    monkeypatch.setattr(svc, "access", lambda: acc)
    svc.tasks = {f"x{i}": None for i in range(MAX_QUEUED)}
    with pytest.raises(AnalystError) as e:
        svc.submit(Thread(session_id="s", run_id="r"), "Give me a race overview")
    assert (e.value.status, e.value.code) == (503, "ANALYST_BUSY")


# ---- M3 / M7 / L8: HTTP layer -------------------------------------------------------------------------------------
def _app(tmp_path, enabled: bool) -> FastAPI:
    app = FastAPI()
    app.include_router(analyst_router)
    app.add_exception_handler(AnalystError, analyst_error_handler)
    app.state.analyst = AnalystService(audit_dir=str(tmp_path), log_prompts=False, store_provider=lambda: None) if enabled else None
    return app


async def _post(app, path, **kw):
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as c:
        return await c.post(path, **kw)


def test_flag_off_is_503_before_body_and_auth(tmp_path, monkeypatch):
    s = get_settings()
    monkeypatch.setattr(s, "analyst_enabled", False)
    monkeypatch.setattr(s, "control_api_key", "secret-key-for-test")
    app = _app(tmp_path, enabled=False)
    for path, kw in [("/api/analyst/threads/x/messages", {"content": b"{not json"}),
                     ("/api/analyst/threads", {}), ("/api/analyst/executions/x/cancel", {})]:
        r = asyncio.run(_post(app, path, **kw))
        assert r.status_code == 503 and r.json()["error"] == "ANALYST_DISABLED" and r.json()["trace_id"]


def test_errors_are_structured_and_body_is_bounded(tmp_path, monkeypatch):
    s = get_settings()
    monkeypatch.setattr(s, "analyst_enabled", True)
    monkeypatch.setattr(s, "control_api_key", "secret-key-for-test")
    app = _app(tmp_path, enabled=True)
    r = asyncio.run(_post(app, "/api/analyst/threads/x/messages", json={"question": "hi"}))
    assert r.status_code == 401 and r.json()["error"] == "UNAUTHORIZED" and r.json()["trace_id"]
    hdr = {"X-PULSE-API-Key": "secret-key-for-test"}

    async def chunks():
        for _ in range(200):
            yield b"x" * 1024

    r = asyncio.run(_post(app, "/api/analyst/threads/x/messages", content=chunks(), headers=hdr))  # chunked, no length
    assert r.status_code == 413 and r.json()["error"] == "REQUEST_TOO_LARGE"
    r = asyncio.run(_post(app, "/api/analyst/threads/x/messages", content=b"{not json", headers=hdr))
    assert r.status_code == 422 and r.json()["error"] == "INVALID_REQUEST" and r.json()["trace_id"]
    r = asyncio.run(_post(app, "/api/analyst/threads/x/messages", json={"question": "hi", "evil": 1}, headers=hdr))
    assert r.status_code == 422


# ---- M5: SSE never drops events appended while suspended ---------------------------------------------------------
def test_sse_does_not_drop_events(tmp_path):
    svc = AnalystService(audit_dir=str(tmp_path), log_prompts=False, store_provider=lambda: None)
    rec = ExecutionRecord(request_id="t", thread_id=None, session_id="s", run_id="r")
    svc.store.add(rec)
    for i in range(3):
        rec.emit("tool", i)

    class Req:
        async def is_disconnected(self):
            return False

    async def consume():
        resp = await execution_events(rec.execution_id, Req(), svc)
        seen = []
        async for chunk in resp.body_iterator:
            seen.append(chunk)
            if len(seen) == 1:  # the producer appends while the stream is suspended at a yield
                rec.emit("tool", "late-1")
                rec.emit("tool", "late-2")
            if len(seen) == 5:  # all five events sent: finish the execution
                rec.emit("state", "COMPLETED")
                rec.finished_at = time.time()
        return seen

    seen = asyncio.run(consume())
    seqs = [int(c.split("\n")[0][4:]) for c in seen if c.startswith("id: ")]
    assert seqs == list(range(len(rec.events))) and seen[-1].startswith("event: result")


# ---- L5: status is visible mid-run ---------------------------------------------------------------------------------
def test_status_follows_lifecycle():
    rec = ExecutionRecord(request_id="t", thread_id=None, session_id="s", run_id="r")
    rec.emit("state", "EXECUTING")
    assert rec.status == "EXECUTING" and rec.live
