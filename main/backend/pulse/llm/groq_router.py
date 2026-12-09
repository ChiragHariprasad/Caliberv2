"""Account selection and failover for Groq structured completions."""

from __future__ import annotations

import asyncio
import logging
import random
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

import httpx

from pulse.llm.budget import CircuitBreaker, RateBudget

logger = logging.getLogger("pulse.llm.groq_router")


class RouterUnavailable(Exception):
    pass


@dataclass
class Account:
    number: int
    key: str = field(repr=False)
    budget: RateBudget = field(default_factory=RateBudget)
    breaker: CircuitBreaker = field(default_factory=CircuitBreaker)
    disabled: bool = False
    in_flight: int = 0
    reserved_tokens: int = 0
    requests: int = 0
    successes: int = 0
    failures: int = 0
    rate_limits: int = 0


class GroqRouter:
    def __init__(
        self,
        keys: list[str],
        base_url: str,
        transport: httpx.AsyncBaseTransport | None,
        timeout: float,
        max_wait: float,
        attempts: int,
    ) -> None:
        cleaned = (key.strip() for key in keys if key)
        unique = dict.fromkeys(
            k for k in cleaned if k.isascii() and k.isprintable() and k and " " not in k
        )
        self.accounts = [Account(i + 1, key) for i, key in enumerate(unique)]
        self.base_url, self.transport, self.timeout = base_url, transport, timeout
        self.max_wait, self.attempts = max_wait, max(1, attempts)
        self._lock = threading.Lock()
        self._next = 0

    def _reserve(self, excluded: set[int], tokens: int) -> tuple[Account | None, float, str]:
        with self._lock:
            count = len(self.accounts)
            wait = float("inf")
            reason = "ALL_ACCOUNTS_UNAVAILABLE"
            now = time.time()
            for n in range(count):
                index = (self._next + n) % count
                account = self.accounts[index]
                if account.disabled or account.number in excluded:
                    continue
                breaker, budget = account.breaker, account.budget
                if not breaker.allow() or (breaker.state == "HALF_OPEN" and account.in_flight):
                    reason = "CIRCUIT_OPEN"
                    continue
                if (
                    budget.remaining_requests is not None
                    and now < budget.requests_reset_at
                    and 0 < budget.remaining_requests <= account.in_flight
                ):
                    reason = "DAILY_REQUESTS_EXHAUSTED"
                    continue
                allowed, why = budget.allow(tokens + account.reserved_tokens, now)
                if not allowed:
                    reason = why
                    if why == "MINUTE_TOKENS_EXHAUSTED":
                        wait = min(wait, budget.tokens_reset_at - now)
                    elif count > 1 and now < budget.blocked_until:
                        wait = min(wait, budget.blocked_until - now)
                    continue
                self._next = (index + 1) % count
                account.in_flight += 1
                account.reserved_tokens += tokens
                account.requests += 1
                return account, 0, "OK"
            return None, wait, reason

    def snapshot(self) -> list[dict[str, Any]]:
        with self._lock:
            return [
                {
                    "account": str(a.number),
                    "disabled": a.disabled,
                    "in_flight": a.in_flight,
                    "requests": a.requests,
                    "successes": a.successes,
                    "failures": a.failures,
                    "rate_limits": a.rate_limits,
                    "breaker": a.breaker.state,
                    "available": not a.disabled and a.breaker.allow() and a.budget.allow(1)[0],
                    "remaining_requests": a.budget.remaining_requests,
                    "remaining_tokens": a.budget.remaining_tokens,
                }
                for a in self.accounts
            ]

    async def post(
        self,
        body: dict[str, Any],
        estimated_tokens: int,
        *,
        deadline: float | None = None,
        validate: Callable[[httpx.Response], None] | None = None,
    ) -> httpx.Response:
        """One monotonic deadline covers queueing, backoff, transport and all failovers."""
        loop = asyncio.get_running_loop()
        if deadline is None:
            deadline = loop.time() + self.timeout
        queue_until = min(deadline, loop.time() + self.max_wait)
        tried: set[int] = set()
        last_error = None
        single = len(self.accounts) == 1
        limit = self.attempts
        for attempt in range(limit):
            if loop.time() >= deadline:
                raise RouterUnavailable("TIMEOUT")
            account, delay, reason = self._reserve(tried, estimated_tokens)
            if account is None:
                if delay <= 0 or loop.time() + delay >= queue_until:
                    raise RouterUnavailable(last_error or reason)
                await asyncio.sleep(delay)
                if loop.time() >= deadline:
                    raise RouterUnavailable("TIMEOUT")
                account, _, reason = self._reserve(tried, estimated_tokens)
                if account is None:
                    raise RouterUnavailable(last_error or reason)
            if not single:
                tried.add(account.number)
            try:
                remaining = deadline - loop.time()
                if remaining <= 0:
                    raise TimeoutError
                async with asyncio.timeout_at(deadline):
                    async with httpx.AsyncClient(
                        timeout=remaining, transport=self.transport
                    ) as http:
                        response = await http.post(
                            f"{self.base_url}/chat/completions",
                            json=body,
                            headers={"Authorization": f"Bearer {account.key}"},
                        )
                if loop.time() >= deadline:
                    raise TimeoutError
                status = response.status_code
                with self._lock:
                    account.budget.update(dict(response.headers), status)
                if status == 200:
                    if validate:
                        validate(response)
                    with self._lock:
                        account.successes += 1
                        account.breaker.success()
                    return response
                last_error = "RATE_LIMITED" if status == 429 else f"HTTP_{status}"
                if status not in (401, 403, 429) and status < 500:
                    raise RouterUnavailable(last_error)
                with self._lock:
                    if status == 429:
                        account.rate_limits += 1
                        # Without a usable provider reset, use the local breaker policy.
                        if not account.budget.blocked_until:
                            account.breaker.opened_at = time.time()
                    elif status in (401, 403):
                        account.disabled = True
                if single and status < 500:
                    tried.add(account.number)
            except RouterUnavailable:
                with self._lock:
                    account.failures += 1
                    account.breaker.failure()
                raise
            except (TimeoutError, httpx.TimeoutException):
                last_error = "TIMEOUT"
                limit = min(limit, attempt + 2)
                logger.warning("Groq timeout. A retry may incur a duplicate charge.")
            except httpx.TransportError:
                last_error = "TRANSPORT_ERROR"
            finally:
                with self._lock:
                    account.in_flight -= 1
                    account.reserved_tokens -= estimated_tokens

            # A timeout may have been billed. Permit only one further attempt.
            exhausted = (
                attempt + 1 >= limit or len(tried) == len(self.accounts) or loop.time() >= deadline
            )
            with self._lock:
                account.failures += 1
                if (not single or exhausted) and last_error not in (
                    "RATE_LIMITED",
                    "HTTP_401",
                    "HTTP_403",
                ):
                    account.breaker.failure()
            if exhausted:
                break
            if last_error.startswith("HTTP_5") or last_error == "TRANSPORT_ERROR":
                backoff = min(1.0, 0.05 * 2 ** min(attempt, 5)) * random.uniform(0.8, 1.2)
                if loop.time() + backoff >= deadline:
                    break
                await asyncio.sleep(backoff)
        raise RouterUnavailable(last_error or "ALL_ACCOUNTS_UNAVAILABLE")
