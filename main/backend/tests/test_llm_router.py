"""Multi-account transport regression tests: no network or credentials."""

import asyncio
import json
import time

import dotenv
import httpx
import pytest
from pydantic import BaseModel

from pulse.llm import client
from pulse.llm.budget import RateBudget
from pulse.llm.groq_router import GroqRouter, RouterUnavailable


def router(handler, keys=("one", "two", "three"), attempts=3):
    return GroqRouter(
        list(keys), "https://example.invalid", httpx.MockTransport(handler), 1, 0.1, attempts
    )


@pytest.mark.asyncio
async def test_three_account_round_robin_and_no_extra_retries():
    seen = []

    def send(req):
        seen.append(req.headers["authorization"])
        return httpx.Response(200, json={})

    r = router(send)
    await asyncio.gather(*(r.post({}, 0) for _ in range(6)))
    assert seen == ["Bearer one", "Bearer two", "Bearer three"] * 2
    assert all(a["in_flight"] == 0 for a in r.snapshot())


@pytest.mark.asyncio
async def test_transient_failure_uses_next_account():
    seen = []

    def send(req):
        seen.append(req.headers["authorization"])
        return httpx.Response(503 if len(seen) == 1 else 200, json={})

    r = router(send)
    assert (await r.post({}, 0)).status_code == 200
    assert seen == ["Bearer one", "Bearer two"]


@pytest.mark.asyncio
async def test_permanent_error_is_not_retried_or_exposed():
    seen = []

    def send(req):
        seen.append(1)
        return httpx.Response(400, text="secret content")

    with pytest.raises(RouterUnavailable, match="HTTP_400") as exc:
        await router(send).post({}, 0)
    assert len(seen) == 1 and "secret content" not in str(exc.value)


@pytest.mark.asyncio
async def test_all_accounts_limited_has_bounded_failure():
    r = router(lambda req: httpx.Response(429, headers={"retry-after": "30"}))
    with pytest.raises(RouterUnavailable):
        await asyncio.wait_for(r.post({}, 0), timeout=1)
    assert all(a["in_flight"] == 0 for a in r.snapshot())


class Answer(BaseModel):
    value: int


@pytest.mark.parametrize(
    ("keys", "expected"),
    [
        (("alpha", "beta", "gamma"), ["alpha", "beta", "gamma"]),
        (("alpha", "beta", ""), ["alpha", "beta"]),
        (("alpha", "", ""), ["alpha"]),
        pytest.param(("", " beta ", ""), ["beta"], id="secondary-only"),
        (("", "", "gamma"), ["gamma"]),
        ((" alpha ", "alpha", "bad\nkey"), ["alpha"]),
        ((None, None, None), []),
        ((" ", "bad key", "☃"), []),
    ],
)
async def test_configured_accounts(tmp_path, monkeypatch, keys, expected, caplog):
    monkeypatch.setattr(client, "_client", None)
    monkeypatch.setattr(dotenv, "find_dotenv", lambda **kw: "")
    monkeypatch.setenv("PULSE_LLM_MODE", "live")
    monkeypatch.setenv("PULSE_LLM_RECORDS", str(tmp_path))
    for name, key in zip(("GROQ_API_KEY", "GROQ_API_KEY_2", "GROQ_API_KEY_3"), keys):
        if key is None:
            monkeypatch.delenv(name, raising=False)
        else:
            monkeypatch.setenv(name, key)
    seen = []

    async def send(self, url, *, headers, **kwargs):
        seen.append(headers["Authorization"])
        return httpx.Response(200, json={"choices": [{"message": {"content": '{"value":1}'}}]})

    monkeypatch.setattr(httpx.AsyncClient, "post", send)
    c = client.get_llm_client()
    if not expected:
        with pytest.raises(client.LLMUnavailable, match="NO_API_KEY"):
            await c.structured(model="m", system="s", user_payload={}, output=Answer)
    for i in range(len(expected) * 2):
        await c.structured(model="m", system="s", user_payload={"i": i}, output=Answer)
    assert seen == [f"Bearer {key}" for key in expected] * 2
    assert len(c.status()["accounts"]) == len(expected)
    for key in expected:
        assert key not in json.dumps(c.status()) + caplog.text + repr(c.router.accounts)


async def test_dotenv_precedence_and_empty_optional_overrides(tmp_path, monkeypatch):
    path = tmp_path / ".env"
    path.write_text("GROQ_API_KEY_2=file-key\nLLM_BASE_URL=\nPULSE_LLM_RECORDS=\n")
    monkeypatch.setattr(dotenv, "find_dotenv", lambda **kw: str(path))
    monkeypatch.setattr(client, "_client", None)
    monkeypatch.setattr(client, "_repo_root", lambda: tmp_path)
    monkeypatch.setenv("GROQ_API_KEY_2", "stale-key")
    for name in ("GROQ_API_KEY", "GROQ_API_KEY_3", "LLM_BASE_URL", "PULSE_LLM_RECORDS"):
        monkeypatch.delenv(name, raising=False)
    c = client.get_llm_client()
    assert c.base_url == client.DEFAULT_BASE_URL
    assert c.store.root == tmp_path / "data" / "llm_records"
    assert [a.key for a in c.router.accounts] == ["file-key"]


@pytest.mark.parametrize("status", [401, 403])
async def test_invalid_credentials_disable_only_one_account(status):
    calls = []

    def send(req):
        calls.append(req.headers["authorization"])
        return httpx.Response(status if len(calls) == 1 else 200)

    r = router(send, keys=("a", "b"))
    for _ in range(3):
        await r.post({}, 1)
    assert calls == ["Bearer a", "Bearer b", "Bearer b", "Bearer b"]
    assert r.snapshot()[0]["disabled"]


@pytest.mark.parametrize(
    ("error", "reason", "attempts"),
    [
        (httpx.ConnectError, "TRANSPORT_ERROR", 3),
        (httpx.ReadTimeout, "TIMEOUT", 2),
    ],
)
async def test_transport_attempts_are_bounded_and_redacted(error, reason, attempts, caplog):
    def send(req):
        raise error("sensitive-provider-detail", request=req)

    r = router(send)
    with pytest.raises(RouterUnavailable, match=reason) as exc:
        await r.post({}, 1)
    assert sum(a["failures"] for a in r.snapshot()) == attempts
    assert sum(a["requests"] for a in r.snapshot()) == attempts
    assert "sensitive-provider-detail" not in caplog.text + str(exc.value)


async def test_deadline_includes_failover_and_hung_provider():
    remaining = []

    async def send(req):
        remaining.append(req.extensions["timeout"]["read"])
        if len(remaining) == 1:
            await asyncio.sleep(0.03)
            return httpx.Response(429, headers={"retry-after": "30"})
        await asyncio.sleep(2)
        return httpx.Response(200)

    r = router(send)
    r.timeout = 0.15
    start = time.monotonic()
    with pytest.raises(RouterUnavailable, match="TIMEOUT"):
        await asyncio.wait_for(r.post({}, 1), 0.6)
    assert time.monotonic() - start < 0.5
    assert len(remaining) == 2 and remaining[1] < remaining[0]
    assert not any(a["in_flight"] for a in r.snapshot())


async def test_no_retry_after_backoff_exceeds_deadline():
    r = router(lambda req: httpx.Response(503))
    r.timeout = 0.025
    with pytest.raises(RouterUnavailable, match="HTTP_503|TIMEOUT"):
        await r.post({}, 1)
    assert sum(a["requests"] for a in r.snapshot()) == 1


async def test_cooldown_recovers_under_concurrency(monkeypatch):
    now = time.time()
    monkeypatch.setattr(time, "time", lambda: now)
    seen = []

    async def send(req):
        seen.append(req.headers["authorization"])
        await asyncio.sleep(0)
        return httpx.Response(429 if len(seen) == 1 else 200, headers={"retry-after": "5"})

    r = router(send, keys=("a", "b"))
    await r.post({}, 1)
    await r.post({}, 1)
    assert seen == ["Bearer a", "Bearer b", "Bearer b"]
    now += 6
    await asyncio.gather(*(r.post({}, 1) for _ in range(20)))
    assert seen[3:].count("Bearer a") == 10
    assert all(a["in_flight"] == 0 for a in r.snapshot())


async def test_wait_for_reset_uses_request_deadline():
    r = router(lambda req: httpx.Response(200))
    r.timeout = 0.05
    for account in r.accounts:
        account.budget.update({"retry-after": "0.09"}, 429)
    with pytest.raises(RouterUnavailable):
        await r.post({}, 1)
    assert sum(a["requests"] for a in r.snapshot()) == 0
    r.timeout = 1
    assert (await r.post({}, 1)).status_code == 200


async def test_cancellation_releases_reservation_without_failover():
    started = asyncio.Event()
    closed = asyncio.Event()

    async def send(req):
        started.set()
        try:
            await asyncio.Event().wait()
        finally:
            closed.set()

    r = router(send)
    task = asyncio.create_task(r.post({}, 1))
    await asyncio.wait_for(started.wait(), 1)
    task.cancel()
    with pytest.raises(asyncio.CancelledError):
        await asyncio.wait_for(task, 0.5)
    assert closed.is_set()
    assert sum(a["requests"] for a in r.snapshot()) == 1
    assert not any(a["in_flight"] or a["failures"] for a in r.snapshot())


def test_malformed_provider_headers_do_not_poison_budget():
    b = RateBudget()
    b.update(
        {
            "x-ratelimit-remaining-tokens": "nan",
            "retry-after": "inf",
            "x-ratelimit-reset-tokens": "2..0s",
            "x-ratelimit-reset-requests": "4s",
        },
        429,
        now=10,
    )
    assert not b.allow(1, now=13)[0]
    assert b.allow(1, now=15)[0]


async def test_recovery_without_reset_uses_existing_breaker(monkeypatch):
    now = time.time()
    monkeypatch.setattr(time, "time", lambda: now)
    seen = []

    def send(req):
        seen.append(req.headers["authorization"])
        return httpx.Response(429 if len(seen) == 1 else 200)

    r = router(send, keys=("a", "b"))
    await r.post({}, 1)
    assert r.snapshot()[0]["breaker"] == "OPEN"
    now += r.accounts[0].breaker.cooldown_s + 1
    await r.post({}, 1)
    assert seen == ["Bearer a", "Bearer b", "Bearer a"]
    assert r.snapshot()[0]["breaker"] == "CLOSED"


async def test_concurrent_reservations_respect_known_capacity():
    seen = []

    async def send(req):
        seen.append(req.headers["authorization"])
        await asyncio.sleep(0)
        return httpx.Response(200)

    r = router(send, keys=("a", "b"))
    r.accounts[0].budget.update(
        {"x-ratelimit-remaining-tokens": "5", "x-ratelimit-reset-tokens": "30s"}, 200
    )
    await asyncio.gather(*(r.post({}, 4) for _ in range(4)))
    assert seen == ["Bearer a", "Bearer b", "Bearer b", "Bearer b"]
    assert all(a.reserved_tokens == 0 for a in r.accounts)


async def test_mixed_failure_preserves_last_reason_and_timeout_retry_cap():
    outcomes = iter([httpx.ReadTimeout("hidden"), httpx.Response(503), httpx.Response(200)])

    def send(req):
        outcome = next(outcomes)
        if isinstance(outcome, Exception):
            raise outcome
        return outcome

    r = router(send)
    with pytest.raises(RouterUnavailable, match="HTTP_503"):
        await r.post({}, 1)
    assert sum(a["requests"] for a in r.snapshot()) == 2


async def test_duplicate_cancellation_releases_waiter_without_cancelling_owner(tmp_path):
    started, finish = asyncio.Event(), asyncio.Event()

    async def send(req):
        started.set()
        await finish.wait()
        return httpx.Response(200, json={"choices": [{"message": {"content": '{"value":1}'}}]})

    c = client.LLMClient(
        mode="live",
        api_key="a",
        store=client.RecordStore(tmp_path),
        transport=httpx.MockTransport(send),
    )

    async def call():
        return await c.structured(model="m", system="s", user_payload={}, output=Answer)

    owner = asyncio.create_task(call())
    await asyncio.wait_for(started.wait(), 1)
    waiter = asyncio.create_task(call())
    await asyncio.sleep(0)
    waiter.cancel()
    with pytest.raises(asyncio.CancelledError):
        await waiter
    finish.set()
    assert (await owner).output.value == 1
    assert (await call()).source == "record_store"
    assert c.status()["network_calls"] == 1
