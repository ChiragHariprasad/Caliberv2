"""GroqRouter: one capacity pool over several Groq accounts (billing accounts / API keys).

Every Groq call in the app goes through `get_groq_router()`; callers never see which account
served them. Behaviour (see docs/19-groq-router.md):

- Selection: atomic round-robin (a short `threading.Lock`, never held across network I/O).
  Starting at the next rotation slot, the first *eligible* account wins, unless another eligible
  account has clearly fewer requests in flight (>= `prefer_idle_gap`), which then wins.
  Ineligible: disabled (401/403), in cooldown (429 / repeated failures), request quota exhausted,
  or not enough remaining tokens for this request's estimate until the token window resets.
- Failover: 429 -> cooldown from `retry-after` / `x-ratelimit-reset-*` (fallback if absent) and
  another account immediately; 5xx / transport errors -> short jittered backoff, another account;
  timeout -> another account (optional: a timed-out request may still have been processed and
  billed by Groq); 401/403 -> that account is disabled, another account. Other 4xx are request
  errors and are raised without failover (another key would fail the same way).
- Bounded: at most `max_attempts` attempts and one overall `deadline_s`. If every account is
  unavailable the request waits for the earliest recovery when that fits within
  `max_queue_wait_s` and the deadline, otherwise `GroqUnavailableError` (never dropped silently).
- Streaming: failover only before the first chunk; after that a failure raises
  `GroqStreamInterrupted` (restarting on another account would duplicate output).
- In-flight reservations are released in `finally` on success, failure and cancellation.

State is per process. shortcut: the app runs one uvicorn process and has no Redis, so cooldowns and
counters are local; with several workers each would rotate and rate-limit independently - move the
account state to Redis if the app is ever run multi-worker.
"""
from __future__ import annotations

import asyncio
import json
import logging
import random
import re
import threading
import time
from collections.abc import AsyncIterator
from dataclasses import dataclass, field
from typing import Any

import httpx

logger = logging.getLogger("pulse.groq_router")

DEFAULT_BASE_URL = "https://api.groq.com/openai/v1"
_TRANSIENT = {500, 502, 503, 504}


class GroqError(Exception):
    """Base class for router errors."""


class GroqUnavailableError(GroqError):
    """No account could serve the request within its attempts / deadline."""

    def __init__(self, message: str, reasons: dict[str, str]) -> None:
        super().__init__(f"{message}: {reasons}")
        self.reasons = reasons


class GroqRequestError(GroqError):
    """The request itself was rejected (4xx other than 401/403/429); no failover."""

    def __init__(self, status: int, detail: str) -> None:
        super().__init__(f"Groq rejected the request (HTTP {status}): {detail}")
        self.status = status


class GroqStreamInterrupted(GroqError):
    """A stream failed after content had started; it is not restarted elsewhere."""


def parse_duration_s(value: str | None) -> float | None:
    """'2m59.56s' / '7.66s' / '120ms' / '30' -> seconds."""
    if not value:
        return None
    v = value.strip()
    try:
        return float(v)
    except ValueError:
        pass
    parts = re.findall(r"([\d.]+)(ms|h|m|s)", v)
    if not parts:
        return None
    return sum(float(n) * {"ms": 0.001, "s": 1.0, "m": 60.0, "h": 3600.0}[u] for n, u in parts)


@dataclass
class RouterConfig:
    base_url: str = DEFAULT_BASE_URL
    connect_timeout_s: float = 5.0
    read_timeout_s: float = 60.0        # no byte for this long = timed out (not "slow")
    deadline_s: float = 120.0           # whole request, across all attempts and waits
    max_attempts: int = 4
    max_queue_wait_s: float = 10.0      # how long to wait for an account when all are unavailable
    retry_on_timeout: bool = True       # a timed-out request may still have been billed
    fallback_cooldown_s: float = 30.0   # 429 without any reset header
    failure_threshold: int = 3          # consecutive failures before a failure cooldown
    failure_cooldown_s: float = 5.0     # doubled per extra failure, capped at 60 s
    backoff_base_s: float = 0.2
    prefer_idle_gap: int = 2


@dataclass
class Account:
    id: int
    _key: str = field(repr=False)
    disabled_reason: str | None = None
    in_flight: int = 0
    cooldown_until: float = 0.0
    cooldown_reason: str | None = None
    requests_blocked_until: float = 0.0
    remaining_requests: int | None = None
    remaining_tokens: int | None = None
    tokens_reset_at: float = 0.0
    limit_requests: int | None = None
    limit_tokens: int | None = None
    consecutive_failures: int = 0
    last_success_at: float | None = None
    # metrics
    total: int = 0
    succeeded: int = 0
    failed: int = 0
    rate_limited: int = 0
    failovers: int = 0
    latency_total_ms: float = 0.0

    @property
    def label(self) -> str:
        return f"Account {self.id}"

    def blocked_until(self) -> float:
        return max(self.cooldown_until, self.requests_blocked_until)

    def eligible(self, now: float, est_tokens: int) -> bool:
        if self.disabled_reason or self.blocked_until() > now:
            return False
        if self.remaining_tokens is not None and self.remaining_tokens < est_tokens and self.tokens_reset_at > now:
            return False
        return True

    def available_at(self, est_tokens: int) -> float:
        t = self.blocked_until()
        if self.remaining_tokens is not None and self.remaining_tokens < est_tokens:
            t = max(t, self.tokens_reset_at)
        return t


class GroqRouter:
    def __init__(self, keys: list[str], config: RouterConfig | None = None,
                 transport: httpx.AsyncBaseTransport | None = None) -> None:
        unique = list(dict.fromkeys(k.strip() for k in keys if k and k.strip()))
        if not unique:
            raise ValueError("GroqRouter needs at least one API key")
        self.accounts = [Account(i + 1, k) for i, k in enumerate(unique)]
        self.config = config or RouterConfig()
        self._transport = transport
        self._lock = threading.Lock()
        self._rr = 0

    # ------------------------------------------------------------------ selection
    def _select(self, exclude: set[int], est_tokens: int) -> Account | None:
        """Atomically pick and reserve an account (no I/O under the lock)."""
        now = time.monotonic()
        with self._lock:
            n = len(self.accounts)
            start = self._rr
            self._rr = (start + 1) % n
            ordered = [self.accounts[(start + i) % n] for i in range(n)]
            eligible = [a for a in ordered if a.id not in exclude and a.eligible(now, est_tokens)]
            if not eligible:
                return None
            pick = eligible[0]
            idlest = min(eligible, key=lambda a: a.in_flight)  # min() keeps the first (rotation order) on ties
            if pick.in_flight - idlest.in_flight >= self.config.prefer_idle_gap:
                pick = idlest
            pick.in_flight += 1
            pick.total += 1
            return pick

    def _release(self, acc: Account) -> None:
        with self._lock:
            acc.in_flight -= 1

    # ------------------------------------------------------------------ outcomes
    def _observe_headers(self, acc: Account, headers: httpx.Headers, status: int) -> None:
        now = time.monotonic()
        with self._lock:
            def num(name: str) -> int | None:
                v = headers.get(name)
                try:
                    return int(float(v)) if v is not None else None
                except ValueError:
                    return None

            acc.limit_requests = num("x-ratelimit-limit-requests") or acc.limit_requests
            acc.limit_tokens = num("x-ratelimit-limit-tokens") or acc.limit_tokens
            rem_req, rem_tok = num("x-ratelimit-remaining-requests"), num("x-ratelimit-remaining-tokens")
            reset_req = parse_duration_s(headers.get("x-ratelimit-reset-requests"))
            reset_tok = parse_duration_s(headers.get("x-ratelimit-reset-tokens"))
            if rem_req is not None:
                acc.remaining_requests = rem_req
                if rem_req <= 0:  # request quota exhausted: out of rotation until it resets
                    acc.requests_blocked_until = now + (reset_req if reset_req is not None else self.config.fallback_cooldown_s)
            if rem_tok is not None:
                acc.remaining_tokens = rem_tok
                acc.tokens_reset_at = now + (reset_tok if reset_tok is not None else self.config.fallback_cooldown_s)
            if status == 429:
                acc.rate_limited += 1
                wait = parse_duration_s(headers.get("retry-after"))
                if wait is None:
                    wait = reset_tok if (rem_tok is not None and rem_tok <= 0) else reset_req
                if wait is None:
                    wait = self.config.fallback_cooldown_s
                acc.cooldown_until = max(acc.cooldown_until, now + wait)
                acc.cooldown_reason = "RATE_LIMITED"

    def _success(self, acc: Account, latency_ms: float) -> None:
        with self._lock:
            acc.succeeded += 1
            acc.consecutive_failures = 0
            acc.latency_total_ms += latency_ms
            acc.last_success_at = time.time()

    def _failure(self, acc: Account, reason: str) -> None:
        with self._lock:
            acc.failed += 1
            acc.consecutive_failures += 1
            extra = acc.consecutive_failures - self.config.failure_threshold
            if extra >= 0:
                acc.cooldown_until = time.monotonic() + min(60.0, self.config.failure_cooldown_s * 2 ** extra)
                acc.cooldown_reason = reason
                logger.warning("[GroqRouter] %s entered cooldown after %d consecutive failures (%s)",
                               acc.label, acc.consecutive_failures, reason)

    def _disable(self, acc: Account, status: int) -> None:
        with self._lock:
            acc.failed += 1
            acc.disabled_reason = f"HTTP_{status}_CREDENTIALS_REJECTED"
        logger.error("[GroqRouter] %s rejected its credentials (HTTP %d); disabled until restart. "
                     "Check that account's key in the environment.", acc.label, status)

    # ------------------------------------------------------------------ waiting / errors
    def _reasons(self) -> dict[str, str]:
        now = time.monotonic()
        out = {}
        for a in self.accounts:
            if a.disabled_reason:
                out[a.label] = a.disabled_reason
            elif a.blocked_until() > now:
                out[a.label] = f"{a.cooldown_reason or 'QUOTA_EXHAUSTED'} for {a.blocked_until() - now:.1f}s"
            else:
                out[a.label] = "available"
        return out

    async def _wait_for_account(self, deadline: float, est_tokens: int) -> None:
        """All accounts unavailable: wait for the earliest one if that fits, else raise."""
        live = [a for a in self.accounts if not a.disabled_reason]
        if not live:
            raise GroqUnavailableError("All Groq accounts are disabled", self._reasons())
        now = time.monotonic()
        wait = max(0.0, min(a.available_at(est_tokens) for a in live) - now)
        if wait > self.config.max_queue_wait_s or now + wait > deadline:
            raise GroqUnavailableError(f"No Groq account available within {min(self.config.max_queue_wait_s, deadline - now):.1f}s "
                                       f"(earliest in {wait:.1f}s)", self._reasons())
        logger.warning("[GroqRouter] All accounts busy or limited; waiting %.2fs for the earliest", wait)
        await asyncio.sleep(wait + 0.01)

    def _timeout(self, deadline: float) -> httpx.Timeout:
        left = max(0.1, deadline - time.monotonic())
        return httpx.Timeout(connect=min(self.config.connect_timeout_s, left), read=min(self.config.read_timeout_s, left),
                             write=min(self.config.connect_timeout_s, left), pool=min(self.config.connect_timeout_s, left))

    @staticmethod
    def _estimate_tokens(body: dict[str, Any]) -> int:
        return len(json.dumps(body.get("messages", []), default=str)) // 4 + int(body.get("max_tokens") or body.get("max_completion_tokens") or 1024)

    # ------------------------------------------------------------------ attempts
    async def _attempts(self, body: dict[str, Any], *, stream: bool, deadline_s: float | None) -> AsyncIterator[tuple[Account, float]]:
        """Yields reserved (account, deadline) pairs within the attempt and deadline budget."""
        deadline = time.monotonic() + (deadline_s if deadline_s is not None else self.config.deadline_s)
        est = self._estimate_tokens(body)
        tried: set[int] = set()
        attempts = 0
        while attempts < self.config.max_attempts:
            if time.monotonic() >= deadline:
                break
            if len(tried) >= len(self.accounts):
                tried.clear()  # every account tried once: allow a recovered one again (still bounded)
            acc = self._select(tried, est)
            if acc is None:
                if tried:  # untried accounts are all unavailable: try the tried ones once they recover
                    tried.clear()
                    acc = self._select(tried, est)
                if acc is None:
                    await self._wait_for_account(deadline, est)
                    continue
            attempts += 1
            tried.add(acc.id)
            logger.debug("[GroqRouter] Request assigned to %s (attempt %d%s)", acc.label, attempts, ", stream" if stream else "")
            yield acc, deadline
        raise GroqUnavailableError(f"Groq request failed after {attempts} attempt(s)", self._reasons())

    async def _backoff(self, n: int, deadline: float) -> None:
        delay = min(self.config.backoff_base_s * 2 ** n + random.uniform(0, self.config.backoff_base_s), max(0.0, deadline - time.monotonic()))
        if delay > 0:
            await asyncio.sleep(delay)

    def _handle_status(self, acc: Account, resp: httpx.Response, text: str) -> str:
        """Classify a non-200 response: returns 'failover' or 'backoff'; raises for request errors."""
        if resp.status_code == 429:
            logger.warning("[GroqRouter] %s returned HTTP 429; cooling down and failing over", acc.label)
            return "failover"
        if resp.status_code in (401, 403):
            self._disable(acc, resp.status_code)
            return "failover"
        if resp.status_code in _TRANSIENT or resp.status_code >= 500:
            self._failure(acc, f"HTTP_{resp.status_code}")
            logger.warning("[GroqRouter] %s returned HTTP %d; failing over", acc.label, resp.status_code)
            return "backoff"
        raise GroqRequestError(resp.status_code, text[:300])

    # ------------------------------------------------------------------ public API
    async def chat_completion(self, body: dict[str, Any], *, deadline_s: float | None = None) -> dict[str, Any]:
        """POST /chat/completions with failover; returns the parsed JSON response.

        `deadline_s` overrides the configured overall deadline for this call (attempts + waits)."""
        body = {**body, "stream": False}
        prev: Account | None = None
        n_backoff = 0
        async for acc, deadline in self._attempts(body, stream=False, deadline_s=deadline_s):
            if prev is not None:
                prev.failovers += 1
                logger.info("[GroqRouter] Retrying through %s", acc.label)
            prev = acc
            t0 = time.perf_counter()
            try:
                async with httpx.AsyncClient(timeout=self._timeout(deadline), transport=self._transport) as http:
                    resp = await http.post(f"{self.config.base_url}/chat/completions", json=body,
                                           headers={"Authorization": f"Bearer {acc._key}"})
                self._observe_headers(acc, resp.headers, resp.status_code)
                if resp.status_code == 200:
                    self._success(acc, (time.perf_counter() - t0) * 1000.0)
                    logger.debug("[GroqRouter] Request completed successfully on %s", acc.label)
                    return resp.json()
                if self._handle_status(acc, resp, resp.text) == "backoff":
                    await self._backoff(n_backoff, deadline)
                    n_backoff += 1
            except httpx.TimeoutException:
                self._failure(acc, "TIMEOUT")
                logger.warning("[GroqRouter] %s timed out", acc.label)
                if not self.config.retry_on_timeout:
                    raise GroqUnavailableError("Groq request timed out (retry_on_timeout disabled)", self._reasons()) from None
            except httpx.TransportError as e:
                self._failure(acc, type(e).__name__)
                logger.warning("[GroqRouter] %s transport error (%s); failing over", acc.label, type(e).__name__)
                await self._backoff(n_backoff, deadline)
                n_backoff += 1
            finally:
                self._release(acc)
        raise AssertionError("unreachable")  # _attempts raises when exhausted

    async def stream_chat_completion(self, body: dict[str, Any], *, deadline_s: float | None = None) -> AsyncIterator[dict[str, Any]]:
        """Streamed /chat/completions: yields parsed SSE chunks.

        Failover happens only before the first chunk. Consume with `contextlib.aclosing(...)` (or
        run to completion / cancel) so the connection and reservation are released promptly.
        """
        body = {**body, "stream": True}
        prev: Account | None = None
        n_backoff = 0
        async for acc, deadline in self._attempts(body, stream=True, deadline_s=deadline_s):
            if prev is not None:
                prev.failovers += 1
                logger.info("[GroqRouter] Retrying stream through %s", acc.label)
            prev = acc
            started = False
            t0 = time.perf_counter()
            try:
                async with httpx.AsyncClient(timeout=self._timeout(deadline), transport=self._transport) as http:
                    async with http.stream("POST", f"{self.config.base_url}/chat/completions", json=body,
                                           headers={"Authorization": f"Bearer {acc._key}"}) as resp:
                        self._observe_headers(acc, resp.headers, resp.status_code)
                        if resp.status_code != 200:
                            text = (await resp.aread()).decode("utf-8", "replace")
                            if self._handle_status(acc, resp, text) == "backoff":
                                await self._backoff(n_backoff, deadline)
                                n_backoff += 1
                            continue
                        async for line in resp.aiter_lines():
                            if not line.startswith("data:"):
                                continue
                            data = line[5:].strip()
                            if data == "[DONE]":
                                break
                            started = True
                            yield json.loads(data)
                self._success(acc, (time.perf_counter() - t0) * 1000.0)
                return
            except (httpx.TimeoutException, httpx.TransportError) as e:
                self._failure(acc, "TIMEOUT" if isinstance(e, httpx.TimeoutException) else type(e).__name__)
                if started:
                    logger.error("[GroqRouter] Stream on %s failed after content started; not restarted", acc.label)
                    raise GroqStreamInterrupted(f"stream interrupted on {acc.label}: {type(e).__name__}") from None
                if isinstance(e, httpx.TimeoutException) and not self.config.retry_on_timeout:
                    raise GroqUnavailableError("Groq stream timed out (retry_on_timeout disabled)", self._reasons()) from None
                logger.warning("[GroqRouter] %s stream failed before the first chunk (%s); failing over", acc.label, type(e).__name__)
            finally:
                self._release(acc)

    # ------------------------------------------------------------------ observability
    def snapshot(self) -> dict[str, Any]:
        """Per-account metrics; never includes keys."""
        now = time.monotonic()
        with self._lock:
            accounts = [{
                "account": a.label,
                "available": a.eligible(now, 0),
                "disabled_reason": a.disabled_reason,
                "in_flight": a.in_flight,
                "total_requests": a.total,
                "succeeded": a.succeeded,
                "failed": a.failed,
                "rate_limit_events": a.rate_limited,
                "failovers": a.failovers,
                "avg_latency_ms": round(a.latency_total_ms / a.succeeded, 1) if a.succeeded else None,
                "cooldown_remaining_s": round(max(0.0, a.blocked_until() - now), 1),
                "cooldown_reason": a.cooldown_reason if a.blocked_until() > now else None,
                "remaining_requests": a.remaining_requests,
                "remaining_tokens": a.remaining_tokens,
                "consecutive_failures": a.consecutive_failures,
                "last_success_utc": a.last_success_at,
            } for a in self.accounts]
        return {"accounts": accounts, "pool_size": len(accounts), "state_scope": "PER_PROCESS"}


_router: GroqRouter | None = None
_router_lock = threading.Lock()


def configured_keys() -> list[str]:
    """Account keys from settings, in account order: GROQ_API_KEY, GROQ_API_KEY_2, GROQ_API_KEY_3."""
    from pulse.config import get_settings

    s = get_settings()
    keys = []
    for name, value in (("GROQ_API_KEY", s.groq_api_key), ("GROQ_API_KEY_2", s.groq_api_key_2), ("GROQ_API_KEY_3", s.groq_api_key_3)):
        if value and value.strip():
            keys.append(value)
        else:
            logger.warning("[GroqRouter] %s is not set; that account is left out of the pool", name)
    return keys


def get_groq_router() -> GroqRouter | None:
    """The process-wide router, or None if no key is configured (LLM features then fall back)."""
    global _router
    with _router_lock:
        if _router is None:
            from pulse.config import get_settings

            keys = configured_keys()
            if not keys:
                logger.warning("[GroqRouter] No Groq API key configured; LLM features use deterministic fallbacks")
                return None
            s = get_settings()
            _router = GroqRouter(keys, RouterConfig(
                base_url=s.groq_base_url, connect_timeout_s=s.groq_connect_timeout_s, read_timeout_s=s.groq_read_timeout_s,
                deadline_s=s.groq_request_deadline_s, max_attempts=s.groq_max_attempts, max_queue_wait_s=s.groq_max_queue_wait_s,
            ))
            logger.info("[GroqRouter] Initialised with %d account(s)", len(_router.accounts))
        return _router


def reset_groq_router() -> None:
    """Drop the singleton (tests, or after changing keys)."""
    global _router
    with _router_lock:
        _router = None
