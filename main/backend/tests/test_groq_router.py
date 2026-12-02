"""GroqRouter: round-robin capacity pool over several Groq accounts. Mocked transport only (no quota)."""
from __future__ import annotations

import asyncio
import contextlib
import json
from collections import Counter
from typing import Any

import httpx
import pytest

from pulse.groq_router import (
    GroqRequestError,
    GroqRouter,
    GroqStreamInterrupted,
    GroqUnavailableError,
    RouterConfig,
    parse_duration_s,
)

KEYS = ["key-a", "key-b", "key-c"]
OK = {"choices": [{"message": {"content": "{\"ok\": true}"}}]}


def _acct(request: httpx.Request) -> int:
    return KEYS.index(request.headers["Authorization"].removeprefix("Bearer ")) + 1


def _router(handler, **cfg: Any) -> tuple[GroqRouter, list[int]]:
    calls: list[int] = []

    async def wrapped(request: httpx.Request) -> httpx.Response:
        calls.append(_acct(request))
        return await handler(request) if asyncio.iscoroutinefunction(handler) else handler(request)

    base = dict(backoff_base_s=0.0, max_queue_wait_s=0.0)
    base.update(cfg)
    return GroqRouter(KEYS, RouterConfig(**base), transport=httpx.MockTransport(wrapped)), calls


def _run(coro):
    return asyncio.run(coro)


def _in_flight(r: GroqRouter) -> list[int]:
    return [a.in_flight for a in r.accounts]


# 1
def test_round_robin_across_three_accounts() -> None:
    r, calls = _router(lambda req: httpx.Response(200, json=OK))

    async def go():
        for _ in range(6):
            assert (await r.chat_completion({"messages": []})) == OK

    _run(go())
    assert calls == [1, 2, 3, 1, 2, 3]
    assert _in_flight(r) == [0, 0, 0]


# 2
def test_concurrent_requests_are_spread_evenly() -> None:
    async def slow(req):
        await asyncio.sleep(0.05)
        return httpx.Response(200, json=OK)

    r, calls = _router(slow)

    async def go():
        await asyncio.gather(*(r.chat_completion({"messages": []}) for _ in range(30)))

    _run(go())
    assert Counter(calls) == {1: 10, 2: 10, 3: 10}
    assert _in_flight(r) == [0, 0, 0]


# 3
def test_429_on_account_1_fails_over_to_account_2() -> None:
    def h(req):
        if _acct(req) == 1:
            return httpx.Response(429, headers={"retry-after": "30", "x-ratelimit-remaining-tokens": "0"})
        return httpx.Response(200, json=OK)

    r, calls = _router(h)
    assert _run(r.chat_completion({"messages": []})) == OK
    assert calls == [1, 2]
    a1 = r.accounts[0]
    assert a1.rate_limited == 1 and a1.failovers == 1 and not a1.eligible(__import__("time").monotonic(), 0)
    # the next request skips the cooling account
    calls.clear()
    _run(r.chat_completion({"messages": []}))
    assert 1 not in calls


# 4
def test_accounts_1_and_2_rate_limited_account_3_serves() -> None:
    r, calls = _router(lambda req: httpx.Response(200, json=OK) if _acct(req) == 3
                       else httpx.Response(429, headers={"retry-after": "60"}))
    assert _run(r.chat_completion({"messages": []})) == OK
    assert calls == [1, 2, 3]
    assert _in_flight(r) == [0, 0, 0]


# 5
def test_account_recovers_after_cooldown_and_rejoins_rotation() -> None:
    state = {"limited": True}

    def h(req):
        if _acct(req) == 1 and state["limited"]:
            state["limited"] = False
            return httpx.Response(429, headers={"retry-after": "0.2"})
        return httpx.Response(200, json=OK)

    r, calls = _router(h)

    async def go():
        await r.chat_completion({"messages": []})        # 1 -> 429, 2 serves
        await r.chat_completion({"messages": []})        # 3 (1 is cooling)
        await r.chat_completion({"messages": []})        # rotation is at 1, which is cooling -> 2
        await asyncio.sleep(0.25)
        calls.clear()
        for _ in range(3):
            await r.chat_completion({"messages": []})

    _run(go())
    assert sorted(calls) == [1, 2, 3], calls  # account 1 is back in rotation


def test_all_limited_waits_for_the_earliest_recovery_when_it_fits() -> None:
    state = {"n": 0}

    def h(req):
        state["n"] += 1
        if state["n"] <= 3:
            return httpx.Response(429, headers={"retry-after": "0.3" if _acct(req) == 2 else "60"})
        return httpx.Response(200, json=OK)

    r, calls = _router(h, max_queue_wait_s=2.0)
    assert _run(r.chat_completion({"messages": []})) == OK
    assert calls == [1, 2, 3, 2]  # queued for account 2, the first to recover


# 6
def test_timeout_fails_over() -> None:
    def h(req):
        if _acct(req) == 1:
            raise httpx.ReadTimeout("no response", request=req)
        return httpx.Response(200, json=OK)

    r, calls = _router(h)
    assert _run(r.chat_completion({"messages": []})) == OK
    assert calls == [1, 2]
    assert r.accounts[0].failed == 1 and _in_flight(r) == [0, 0, 0]


def test_timeout_is_not_retried_when_replay_is_disabled() -> None:
    r, calls = _router(lambda req: (_ for _ in ()).throw(httpx.ReadTimeout("x", request=req)), retry_on_timeout=False)
    with pytest.raises(GroqUnavailableError):
        _run(r.chat_completion({"messages": []}))
    assert calls == [1]


def test_slow_but_within_timeout_is_not_a_failure() -> None:
    async def slow(req):
        await asyncio.sleep(0.2)
        return httpx.Response(200, json=OK)

    r, calls = _router(slow, read_timeout_s=2.0)
    assert _run(r.chat_completion({"messages": []})) == OK
    assert calls == [1] and r.accounts[0].failed == 0


# 7
@pytest.mark.parametrize("status", [500, 502, 503, 504])
def test_transient_5xx_fails_over(status: int) -> None:
    r, calls = _router(lambda req: httpx.Response(status) if _acct(req) == 1 else httpx.Response(200, json=OK))
    assert _run(r.chat_completion({"messages": []})) == OK
    assert calls == [1, 2]


def test_repeated_failures_put_an_account_in_cooldown() -> None:
    r, calls = _router(lambda req: httpx.Response(503) if _acct(req) == 1 else httpx.Response(200, json=OK),
                       failure_threshold=2, failure_cooldown_s=60)

    async def go():
        for _ in range(6):
            await r.chat_completion({"messages": []})

    _run(go())
    assert calls.count(1) == 2  # after two consecutive failures account 1 is skipped


# 8
@pytest.mark.parametrize("status", [401, 403])
def test_invalid_credentials_disable_only_that_account(status: int, caplog) -> None:
    r, calls = _router(lambda req: httpx.Response(status) if _acct(req) == 2 else httpx.Response(200, json=OK))

    async def go():
        for _ in range(6):
            await r.chat_completion({"messages": []})

    _run(go())
    assert calls.count(2) == 1  # tried once, never again
    assert r.accounts[1].disabled_reason and not r.accounts[0].disabled_reason and not r.accounts[2].disabled_reason
    assert "key-b" not in caplog.text and "Account 2" in caplog.text


def test_request_errors_are_not_failed_over() -> None:
    r, calls = _router(lambda req: httpx.Response(400, json={"error": "bad schema"}))
    with pytest.raises(GroqRequestError):
        _run(r.chat_completion({"messages": []}))
    assert calls == [1]


# 9
def test_all_accounts_unavailable_gives_a_bounded_meaningful_error() -> None:
    r, calls = _router(lambda req: httpx.Response(429, headers={"retry-after": "120"}), max_queue_wait_s=0.5)
    with pytest.raises(GroqUnavailableError) as e:
        _run(r.chat_completion({"messages": []}))
    assert calls == [1, 2, 3]
    assert set(e.value.reasons) == {"Account 1", "Account 2", "Account 3"}
    assert all("RATE_LIMITED" in v for v in e.value.reasons.values())


def test_attempts_are_bounded() -> None:
    r, calls = _router(lambda req: httpx.Response(500), max_attempts=4)
    with pytest.raises(GroqUnavailableError):
        _run(r.chat_completion({"messages": []}))
    assert len(calls) == 4 and _in_flight(r) == [0, 0, 0]


def test_exhausted_request_quota_takes_account_out_until_reset() -> None:
    r, calls = _router(lambda req: httpx.Response(200, json=OK, headers={
        "x-ratelimit-remaining-requests": "0" if _acct(req) == 1 else "100", "x-ratelimit-reset-requests": "5m"}))

    async def go():
        for _ in range(4):
            await r.chat_completion({"messages": []})

    _run(go())
    assert calls.count(1) == 1


def test_token_budget_skips_account_without_enough_tokens() -> None:
    r, calls = _router(lambda req: httpx.Response(200, json=OK, headers={
        "x-ratelimit-remaining-tokens": "10" if _acct(req) == 1 else "100000", "x-ratelimit-reset-tokens": "30s"}))

    async def go():
        for _ in range(4):
            await r.chat_completion({"messages": [], "max_tokens": 500})

    _run(go())
    assert calls.count(1) == 1


# 10
def _sse(chunks: list[dict], fail_after: int | None = None):
    async def body():
        for i, c in enumerate(chunks):
            if fail_after is not None and i == fail_after:
                raise httpx.ReadError("connection reset")
            yield f"data: {json.dumps(c)}\n\n".encode()
        if fail_after is None:
            yield b"data: [DONE]\n\n"
    return body()


def test_stream_fails_over_before_the_first_chunk() -> None:
    def h(req):
        if _acct(req) == 1:
            return httpx.Response(200, content=_sse([{"n": 1}], fail_after=0))
        return httpx.Response(200, content=_sse([{"n": 1}, {"n": 2}]))

    r, calls = _router(h)

    async def go():
        return [c async for c in r.stream_chat_completion({"messages": []})]

    assert _run(go()) == [{"n": 1}, {"n": 2}]
    assert calls == [1, 2] and _in_flight(r) == [0, 0, 0]


def test_stream_is_not_restarted_after_content_started() -> None:
    r, calls = _router(lambda req: httpx.Response(200, content=_sse([{"n": 1}, {"n": 2}], fail_after=1)))
    got: list[dict] = []

    async def go():
        async for c in r.stream_chat_completion({"messages": []}):
            got.append(c)

    with pytest.raises(GroqStreamInterrupted):
        _run(go())
    assert got == [{"n": 1}] and calls == [1] and _in_flight(r) == [0, 0, 0]


def test_stream_429_before_content_fails_over() -> None:
    r, calls = _router(lambda req: httpx.Response(429, headers={"retry-after": "30"}) if _acct(req) == 1
                       else httpx.Response(200, content=_sse([{"n": 1}])))

    async def go():
        return [c async for c in r.stream_chat_completion({"messages": []})]

    assert _run(go()) == [{"n": 1}] and calls == [1, 2]


# 11
def test_in_flight_released_on_cancellation_and_early_close() -> None:
    async def hang(req):
        await asyncio.sleep(10)
        return httpx.Response(200, json=OK)

    r, _ = _router(hang)

    async def go():
        t = asyncio.create_task(r.chat_completion({"messages": []}))
        await asyncio.sleep(0.05)
        assert sum(_in_flight(r)) == 1
        t.cancel()
        with contextlib.suppress(asyncio.CancelledError):
            await t

    _run(go())
    assert _in_flight(r) == [0, 0, 0]

    r2, _ = _router(lambda req: httpx.Response(200, content=_sse([{"n": i} for i in range(5)])))

    async def early():
        async with contextlib.aclosing(r2.stream_chat_completion({"messages": []})) as s:
            async for _ in s:
                break

    _run(early())
    assert _in_flight(r2) == [0, 0, 0]


def test_snapshot_has_metrics_and_never_keys() -> None:
    r, _ = _router(lambda req: httpx.Response(429, headers={"retry-after": "30"}) if _acct(req) == 1
                   else httpx.Response(200, json=OK))
    _run(r.chat_completion({"messages": []}))
    snap = r.snapshot()
    a1, a2 = snap["accounts"][0], snap["accounts"][1]
    assert a1["rate_limit_events"] == 1 and a1["failovers"] == 1 and a1["cooldown_reason"] == "RATE_LIMITED"
    assert a2["succeeded"] == 1 and a2["avg_latency_ms"] is not None
    assert not any(k in json.dumps(snap) for k in KEYS)
    assert "key-a" not in repr(r.accounts[0])


def test_duplicate_and_empty_keys_are_dropped() -> None:
    r = GroqRouter(["k", "", "k", " ", "j"])
    assert len(r.accounts) == 2
    with pytest.raises(ValueError):
        GroqRouter(["", None])  # type: ignore[list-item]


def test_parse_duration() -> None:
    assert parse_duration_s("2m59.56s") == pytest.approx(179.56)
    assert parse_duration_s("120ms") == pytest.approx(0.12)
    assert parse_duration_s("7") == 7.0 and parse_duration_s(None) is None


# 12
def test_race_analyst_uses_the_pool_and_keeps_its_contract(monkeypatch) -> None:
    from pulse.intelligence import groq_client

    content = {"headline": "H", "narrative": "N", "forecast": "F", "alternative": "A",
               "driver_radio": "R", "confidence": 77, "tactical_recommendation": "STAY OUT"}
    seen: list[dict] = []

    def h(req):
        seen.append(json.loads(req.content))
        if _acct(req) == 1:
            return httpx.Response(429, headers={"retry-after": "30"})
        return httpx.Response(200, json={"choices": [{"message": {"content": json.dumps(content)}}]})

    r, calls = _router(h)
    monkeypatch.setattr(groq_client, "get_groq_router", lambda: r)
    analyst = groq_client.GroqRaceAnalyst()
    assert analyst.is_available
    args = dict(driver_name="Max", driver_number=1, team="Red Bull", position=1, event_type="VSC",
                pit_delta_saving=9.8, stint_laps=12, tyre_compound="M", gap_to_next="+2.1", evidence=["e1"])
    out = _run(analyst.generate_tactical_briefing(**args))
    assert out == content and calls == [1, 2]
    body = seen[-1]
    assert body["model"] == analyst.settings.groq_model and body["temperature"] == 0.2
    assert body["response_format"] == {"type": "json_object"} and body["max_tokens"] == 1024

    # every account down -> the deterministic fallback, as before
    r2, _ = _router(lambda req: httpx.Response(503))
    monkeypatch.setattr(groq_client, "get_groq_router", lambda: r2)
    fb = _run(groq_client.GroqRaceAnalyst().generate_tactical_briefing(**args))
    assert fb["tactical_recommendation"] == "BOX THIS LAP" and fb["confidence"] == 84
