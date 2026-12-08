"""Rate-limit budget and circuit breaker. No quota numbers are hard-coded.

`RateBudget` learns the limits from the provider: Groq returns `x-ratelimit-remaining-requests`
(per day), `x-ratelimit-remaining-tokens` (per minute) and their `x-ratelimit-reset-*` times on
every response, and `retry-after` on a 429. Before a call the budget is asked whether the estimated
tokens fit; after a 429 or an exhausted counter it refuses until the reset time, and the caller
degrades to deterministic-only output.
"""
from __future__ import annotations

import math
import re
import threading
import time
from dataclasses import dataclass, field


def parse_duration_s(value: str | None) -> float | None:
    """'2m59.56s' / '7.66s' / '120ms' / '30' -> seconds."""
    if not value:
        return None
    v = value.strip()
    if re.fullmatch(r"\d+(?:\.\d+)?", v):
        total = float(v)
    elif re.fullmatch(r"(?:\d+(?:\.\d+)?(?:ms|h|m|s))+", v):
        total = sum(float(num) * {"ms": 0.001, "s": 1.0, "m": 60.0, "h": 3600.0}[unit]
                    for num, unit in re.findall(r"([\d.]+)(ms|h|m|s)", v))
    else:
        return None
    return total if math.isfinite(total) else None


def _remaining(value: str | None) -> int | None:
    try:
        return int(float(value)) if value is not None else None
    except (ValueError, OverflowError):
        return None



@dataclass
class RateBudget:
    remaining_requests: int | None = None
    remaining_tokens: int | None = None
    requests_reset_at: float = 0.0
    tokens_reset_at: float = 0.0
    blocked_until: float = 0.0
    last_limits: dict[str, str] = field(default_factory=dict)
    _lock: threading.Lock = field(default_factory=threading.Lock, repr=False)

    def allow(self, est_tokens: int, now: float | None = None) -> tuple[bool, str]:
        now = time.time() if now is None else now
        with self._lock:
            if now < self.blocked_until:
                return False, f"RATE_LIMITED_UNTIL_{int(self.blocked_until - now)}s"
            if self.remaining_requests is not None and self.remaining_requests <= 0 and now < self.requests_reset_at:
                return False, "DAILY_REQUESTS_EXHAUSTED"
            if self.remaining_tokens is not None and self.remaining_tokens < est_tokens and now < self.tokens_reset_at:
                return False, "MINUTE_TOKENS_EXHAUSTED"
            return True, "OK"

    def update(self, headers: dict[str, str], status: int, now: float | None = None) -> None:
        now = time.time() if now is None else now
        h = {k.lower(): v for k, v in headers.items()}
        with self._lock:
            self.last_limits = {k: v for k, v in h.items() if k.startswith("x-ratelimit") or k == "retry-after"}
            requests = _remaining(h.get("x-ratelimit-remaining-requests"))
            tokens = _remaining(h.get("x-ratelimit-remaining-tokens"))
            request_reset = parse_duration_s(h.get("x-ratelimit-reset-requests"))
            token_reset = parse_duration_s(h.get("x-ratelimit-reset-tokens"))
            if requests is not None:
                self.remaining_requests = requests
                self.requests_reset_at = now + (request_reset or 0.0)
            if tokens is not None:
                self.remaining_tokens = tokens
                self.tokens_reset_at = now + (token_reset or 0.0)
            if status == 429:
                wait = parse_duration_s(h.get("retry-after"))
                if wait is None:
                    wait = request_reset if requests == 0 and request_reset is not None else token_reset
                if wait is None:
                    wait = request_reset
                if wait is not None:
                    self.blocked_until = max(self.blocked_until, now + wait)
                elif self.blocked_until <= now:
                    self.blocked_until = 0.0



@dataclass
class CircuitBreaker:
    """Opens after `threshold` consecutive failures; half-opens after `cooldown_s`."""
    threshold: int = 3
    cooldown_s: float = 60.0
    failures: int = 0
    opened_at: float | None = None

    @property
    def state(self) -> str:
        if self.opened_at is None:
            return "CLOSED"
        return "HALF_OPEN" if time.time() - self.opened_at >= self.cooldown_s else "OPEN"

    def allow(self) -> bool:
        return self.state != "OPEN"

    def success(self) -> None:
        self.failures = 0
        self.opened_at = None

    def failure(self) -> None:
        self.failures += 1
        if self.failures >= self.threshold or self.opened_at is not None:
            self.opened_at = time.time()
