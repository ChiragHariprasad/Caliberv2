"""Phase 7: LLM infrastructure. Offline: no network, no provider calls."""
from __future__ import annotations

import asyncio
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from pulse.llm.errors import ErrorClass, LLMError, classify, with_retries
from pulse.llm.registry import DEFAULT_POOLS, MODELS, QuotaPool, eligible
from pulse.llm.router import LLMRouter
from pulse.llm.usage import UsageLedger, UsageRecord, cost

ROOT = Path(__file__).resolve().parents[3]


class _HTTP(Exception):
    def __init__(self, status: int, headers: dict | None = None) -> None:
        super().__init__(f"HTTP {status}")
        self.status_code = status
        self.headers = headers or {}


class ConnectError(Exception):
    pass


class UsageLimitExceeded(Exception):
    pass


class UnexpectedModelBehavior(Exception):
    pass


@pytest.mark.parametrize("exc,cls,retryable", [
    (_HTTP(401), ErrorClass.AUTH, False),
    (_HTTP(403), ErrorClass.AUTH, False),
    (_HTTP(429, {"retry-after": "3"}), ErrorClass.RATE_LIMIT, True),
    (_HTTP(404), ErrorClass.MODEL_UNAVAILABLE, False),
    (_HTTP(400), ErrorClass.INVALID_REQUEST, False),
    (_HTTP(500), ErrorClass.SERVER, True),
    (_HTTP(503), ErrorClass.SERVER, True),
    (asyncio.TimeoutError(), ErrorClass.TIMEOUT, True),
    (ConnectError("refused"), ErrorClass.NETWORK, True),
    (UsageLimitExceeded("tool_calls_limit"), ErrorClass.BUDGET, False),
    (UnexpectedModelBehavior("bad json"), ErrorClass.INVALID_OUTPUT, False),
    (asyncio.CancelledError(), ErrorClass.CANCELLED, False),
])
def test_retry_classification_table(exc, cls, retryable):
    err = classify(exc)
    assert err.cls == cls and err.retryable == retryable
    if cls == ErrorClass.RATE_LIMIT:
        assert err.retry_after == 3.0


class _Clock:
    def __init__(self) -> None:
        self.t = 0.0
        self.sleeps: list[float] = []

    def now(self) -> float:
        return self.t

    async def sleep(self, d: float) -> None:
        self.sleeps.append(d)
        self.t += d


def _failing(errors: list[BaseException], result: str = "ok"):
    calls = {"n": 0}

    async def fn():
        calls["n"] += 1
        if errors:
            raise errors.pop(0)
        return result

    return fn, calls


def test_retries_bounded_and_succeed_after_transient_errors():
    c = _Clock()
    fn, calls = _failing([_HTTP(503), ConnectError("x")])
    out = asyncio.run(with_retries(fn, deadline=60, sleep=c.sleep, now=c.now, rand=lambda: 1.0))
    assert out == "ok" and calls["n"] == 3 and c.sleeps == [0.5, 1.0]


def test_at_most_two_retries_then_classified_error():
    c = _Clock()
    fn, calls = _failing([_HTTP(500)] * 5)
    with pytest.raises(LLMError) as e:
        asyncio.run(with_retries(fn, deadline=60, sleep=c.sleep, now=c.now, rand=lambda: 1.0))
    assert e.value.cls == ErrorClass.SERVER and calls["n"] == 3


def test_non_retryable_is_not_retried():
    c = _Clock()
    fn, calls = _failing([_HTTP(401)])
    with pytest.raises(LLMError) as e:
        asyncio.run(with_retries(fn, deadline=60, sleep=c.sleep, now=c.now))
    assert e.value.cls == ErrorClass.AUTH and calls["n"] == 1 and c.sleeps == []


def test_backoff_never_sleeps_past_the_deadline_and_honours_retry_after():
    c = _Clock()
    fn, calls = _failing([_HTTP(429, {"retry-after": "10"})])
    with pytest.raises(LLMError) as e:
        asyncio.run(with_retries(fn, deadline=5, sleep=c.sleep, now=c.now))
    # no sleep past the deadline; the error keeps its class and Retry-After so the router cools the pool and failover
    # can run (review 9-11 M2: re-labelling it DEADLINE left the pool hot and blocked failover)
    assert e.value.cls == ErrorClass.RATE_LIMIT and e.value.retry_after == 10 and c.sleeps == [] and calls["n"] == 1
    c2 = _Clock()
    fn, _ = _failing([_HTTP(429, {"retry-after": "2"})])
    assert asyncio.run(with_retries(fn, deadline=5, sleep=c2.sleep, now=c2.now)) == "ok" and c2.sleeps == [2.0]


def test_cancellation_propagates_without_retry():
    c = _Clock()
    fn, calls = _failing([asyncio.CancelledError()])
    with pytest.raises(asyncio.CancelledError):
        asyncio.run(with_retries(fn, deadline=60, sleep=c.sleep, now=c.now))
    assert calls["n"] == 1


def _router(clock, pools=DEFAULT_POOLS, **kw):
    return LLMRouter(enabled=True, api_key_present=True, pools=pools, now=clock.now, sdk_available=True, **kw)


def test_auth_failure_cools_down_and_recovers_not_a_permanent_latch():
    c = _Clock()
    r = _router(c)
    route = r.select("answer")
    r.report_error(route, LLMError(ErrorClass.AUTH))
    assert r.health()["status"] == "AUTH_FAILED"
    with pytest.raises(LLMError):
        r.select("answer")
    c.t += 301
    assert r.health()["status"] == "HEALTHY" and r.select("answer").entry.key == "groq:gpt-oss-120b"


def test_rate_limit_cooldown_uses_retry_after_and_rpm_window():
    c = _Clock()
    r = _router(c)
    route = r.select("answer")
    r.report_error(route, LLMError(ErrorClass.RATE_LIMIT, retry_after=7))
    assert r.health() == {"status": "RATE_LIMITED", "retry_in_s": 7.0}
    c.t += 8
    r.report_success(route)
    for _ in range(route.pool.rpm):
        r.record_request(route, 10)
    with pytest.raises(LLMError) as e:
        r.select("answer")
    assert e.value.cls == ErrorClass.MODEL_UNAVAILABLE or e.value.cls == ErrorClass.RATE_LIMIT
    c.t += 61
    assert r.select("answer")


def test_capability_matching_never_routes_structured_task_to_json_object_model():
    llama = MODELS["groq:llama-3.3-70b-versatile"]
    assert not eligible(llama, "answer", needs_tools=True, needs_structured=True)
    pools = (QuotaPool("a", "acct-a", 1, 30, 8000, ("groq:gpt-oss-120b",)),
             QuotaPool("b", "acct-b", 1, 30, 8000, ("groq:llama-3.3-70b-versatile",)))
    c = _Clock()
    r = _router(c, pools)
    route = r.select("answer")
    assert route.pool.name == "a"
    assert r.failover(route, "answer", needs_tools=True, needs_structured=True) is None
    assert r.failover(route, "answer", needs_tools=True, needs_structured=False).pool.name == "b"


def test_failover_only_between_distinct_billing_groups():
    two = (QuotaPool("a", "acct-a", 1, 30, 8000, ("groq:gpt-oss-120b",)),
           QuotaPool("b", "acct-b", 1, 30, 8000, ("groq:gpt-oss-120b",)))
    same = (QuotaPool("a", "acct-a", 1, 30, 8000, ("groq:gpt-oss-120b",)),
            QuotaPool("a2", "acct-a", 1, 30, 8000, ("groq:gpt-oss-120b",)))
    c = _Clock()
    r2 = _router(c, two)
    assert r2.failover(r2.select("answer"), "answer").pool.name == "b"
    rs = _router(c, same)
    assert rs.failover(rs.select("answer"), "answer") is None  # two keys, one account: no failover
    r1 = _router(c)
    assert r1.failover(r1.select("answer"), "answer") is None  # default: one pool


def test_usage_sums_and_unknown_cost():
    led = UsageLedger(maxlen=3)
    known = cost(MODELS["groq:gpt-oss-120b"], 1_000_000, 1_000_000)
    assert known == pytest.approx(1.04)
    led.add(UsageRecord("t1", "answer", "groq:gpt-oss-120b", 1000, 200, 2, 3, cost_usd=cost(MODELS["groq:gpt-oss-120b"], 1000, 200)))
    s = led.summary()
    assert s["input_tokens"] == 1000 and s["requests"] == 2 and s["cost_usd"] == pytest.approx(0.000472)
    led.add(UsageRecord("t2", "answer", "groq:llama-3.3-70b-versatile", 500, 50, 1, cost_usd=cost(MODELS["groq:llama-3.3-70b-versatile"], 500, 50)))
    s = led.summary()
    assert s["cost_usd"] == "unknown" and s["executions_with_unknown_cost"] == 1 and s["input_tokens"] == 1500
    for i in range(5):
        led.add(UsageRecord(f"x{i}", "answer", "groq:gpt-oss-120b"))
    assert len(led.records) == 3 and led.summary()["executions"] == 7  # ring bounded, aggregates kept


def test_daily_spend_cap_blocks_selection():
    c = _Clock()
    r = _router(c, daily_spend_cap_usd=0.001)
    r.usage.add(UsageRecord("t", "answer", "groq:gpt-oss-120b", cost_usd=0.002, requests=1))
    with pytest.raises(LLMError) as e:
        r.select("answer")
    assert e.value.cls == ErrorClass.BUDGET


def test_health_states():
    assert LLMRouter(enabled=False, api_key_present=True).health()["status"] == "DISABLED"
    assert LLMRouter(enabled=True, api_key_present=True, sdk_available=False).health()["status"] == "SDK_MISSING"
    assert LLMRouter(enabled=True, api_key_present=False, sdk_available=True).health()["status"] == "AUTH_FAILED"
    c = _Clock()
    r = _router(c)
    r.report_error(r.select("answer"), LLMError(ErrorClass.NETWORK))
    assert r.health()["status"] == "UNREACHABLE"


def _env(path: Path) -> dict[str, str]:
    out = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            k, _, v = line.partition("=")
            out[k.strip()] = v.strip()
    return out


@pytest.mark.parametrize("env_file", [ROOT / ".env.example", ROOT / "main" / "backend" / ".env.example"])
def test_config_defaults_and_env_example_agree(env_file, monkeypatch):
    from pulse.config import Settings

    for k in ("PULSE_LLM_ENABLED", "PULSE_LLM_MODEL", "PULSE_ANALYST_ENABLED", "PULSE_ANALYST_LOG_PROMPTS", "PULSE_ANALYST_AUDIT_DIR",
              "PULSE_LLM_DAILY_SPEND_CAP_USD"):
        monkeypatch.delenv(k, raising=False)  # compare code defaults, not the developer's environment
    s = Settings(_env_file=None)
    env = _env(env_file)
    expect = {"PULSE_LLM_ENABLED": str(s.llm_enabled).lower(), "PULSE_LLM_MODEL": s.llm_model,
              "PULSE_ANALYST_ENABLED": str(s.analyst_enabled).lower(), "PULSE_ANALYST_LOG_PROMPTS": str(s.analyst_log_prompts).lower(),
              "PULSE_ANALYST_AUDIT_DIR": s.analyst_audit_dir, "PULSE_LLM_DAILY_SPEND_CAP_USD": ""}
    assert s.llm_daily_spend_cap_usd is None
    assert {k: env.get(k) for k in expect} == expect
    assert not any(k in env for k in ("PULSE_GROQ_ENABLED", "PULSE_GROQ_MODEL"))  # the old conflicting keys are gone
    assert s.llm_enabled is False and s.analyst_enabled is False


def test_unregistered_model_is_rejected():
    from pydantic import ValidationError

    from pulse.config import Settings

    with pytest.raises(ValidationError):
        Settings(_env_file=None, llm_model="some/unknown-model")


def test_llm_endpoints_report_disabled_and_usage(monkeypatch):
    import pulse.llm.router as router_mod
    from pulse.llm.api import llm_router

    monkeypatch.setattr(router_mod, "_ROUTER", LLMRouter(enabled=False, api_key_present=False))
    app = FastAPI()
    app.include_router(llm_router)
    with TestClient(app) as client:
        assert client.get("/api/llm/health").json()["status"] == "DISABLED"
        u = client.get("/api/llm/usage").json()
        assert u["requests"] == 0 and u["cost_usd"] == 0


def test_groq_client_is_gone_and_no_hardcoded_fallbacks_remain():
    pulse = ROOT / "main" / "backend" / "pulse"
    assert not (pulse / "intelligence").exists()
    text = "\n".join(p.read_text(encoding="utf-8", errors="ignore") for p in pulse.rglob("*.py"))
    assert '"confidence": 84' not in text and "BOX THIS LAP" not in text
