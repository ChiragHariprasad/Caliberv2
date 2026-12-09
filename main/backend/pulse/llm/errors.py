"""Provider/framework error classification and bounded, deadline-aware retries. Imports no LLM SDK: errors are
classified by type name and attributes so this module works when the `llm` extra is absent."""
from __future__ import annotations

import asyncio
import json
import math
import random
import re
import time
from enum import Enum
from typing import Any, Awaitable, Callable, TypeVar

T = TypeVar("T")


class ErrorClass(str, Enum):
    AUTH = "AuthError"
    RATE_LIMIT = "RateLimit"
    TIMEOUT = "Timeout"
    NETWORK = "NetworkError"
    SERVER = "ProviderServerError"
    MODEL_UNAVAILABLE = "ModelUnavailable"
    INVALID_REQUEST = "InvalidRequest"
    INVALID_OUTPUT = "InvalidOutput"
    TOOL_FAILURE = "ToolFailure"
    DEADLINE = "DeadlineExceeded"
    CANCELLED = "Cancelled"
    BUDGET = "BudgetExceeded"  # extension: a usage limit (tokens/requests/tool calls) was hit


RETRYABLE = frozenset({ErrorClass.RATE_LIMIT, ErrorClass.TIMEOUT, ErrorClass.NETWORK, ErrorClass.SERVER})


class LLMError(Exception):
    def __init__(self, cls: ErrorClass, message: str = "", retry_after: float | None = None) -> None:
        super().__init__(f"{cls.value}: {message}"[:500])
        self.cls = cls
        self.retry_after = retry_after

    @property
    def retryable(self) -> bool:
        return self.cls in RETRYABLE


_TRY_AGAIN = re.compile(r"try again in\s+(?:(\d+)h)?(?:(\d+)m)?([\d.]+)(ms|s)\b", re.I)


def _retry_after(exc: BaseException) -> float | None:
    """Retry-After from the exception or anything it wraps (Pydantic AI's ModelHTTPError carries no headers; the SDK
    error it wraps does): headers, then a numeric body field, then Groq's "Please try again in 1m2.5s" message."""
    e: BaseException | None = exc
    for _ in range(5):
        if e is None:
            break
        for holder in (e, getattr(e, "response", None)):
            headers = getattr(holder, "headers", None)
            if headers is not None:
                try:
                    v = headers.get("retry-after") or headers.get("Retry-After")
                    if v is not None and math.isfinite(float(v)) and float(v) >= 0:  # "nan" would disable the cooldown
                        return float(v)
                except (TypeError, ValueError):
                    pass
        body = getattr(e, "body", None)
        if isinstance(body, dict):
            if isinstance(body.get("retry_after"), (int, float)):
                return float(body["retry_after"])
            m = _TRY_AGAIN.search(json.dumps(body, default=str))
            if m:
                return int(m.group(1) or 0) * 3600 + int(m.group(2) or 0) * 60 + float(m.group(3)) / (1000 if m.group(4) == "ms" else 1)
        e = e.__cause__ or e.__context__
    return None


def classify(exc: BaseException) -> LLMError:
    if isinstance(exc, LLMError):
        return exc
    name = type(exc).__name__
    names = {c.__name__ for c in type(exc).__mro__}
    if isinstance(exc, asyncio.CancelledError):
        return LLMError(ErrorClass.CANCELLED, "cancelled")
    if isinstance(exc, (asyncio.TimeoutError, TimeoutError)) or "TimeoutException" in names or name == "APITimeoutError":
        return LLMError(ErrorClass.TIMEOUT, str(exc))
    if "UsageLimitExceeded" in names:
        return LLMError(ErrorClass.BUDGET, str(exc))
    if names & {"UnexpectedModelBehavior", "ValidationError", "IncompleteToolCall"}:
        return LLMError(ErrorClass.INVALID_OUTPUT, str(exc))
    status = getattr(exc, "status_code", None) or getattr(getattr(exc, "response", None), "status_code", None)
    if isinstance(status, int):
        if status in (401, 403):
            return LLMError(ErrorClass.AUTH, f"HTTP {status}")
        if status == 429:
            return LLMError(ErrorClass.RATE_LIMIT, "HTTP 429", _retry_after(exc))
        if status == 404:
            return LLMError(ErrorClass.MODEL_UNAVAILABLE, "HTTP 404")
        if status == 408:
            return LLMError(ErrorClass.TIMEOUT, "HTTP 408")
        if status >= 500:
            return LLMError(ErrorClass.SERVER, f"HTTP {status}")
        if 400 <= status < 500:
            return LLMError(ErrorClass.INVALID_REQUEST, f"HTTP {status}")
    if names & {"ConnectError", "NetworkError", "APIConnectionError", "RemoteProtocolError", "ReadError"} or isinstance(exc, ConnectionError):
        return LLMError(ErrorClass.NETWORK, str(exc))
    if name in {"AuthenticationError", "PermissionDeniedError"}:
        return LLMError(ErrorClass.AUTH, name)
    return LLMError(ErrorClass.INVALID_REQUEST if isinstance(exc, (ValueError, TypeError)) else ErrorClass.SERVER, f"{name}: {exc}")


async def with_retries(fn: Callable[[], Awaitable[T]], *, deadline: float, max_retries: int = 2, base_s: float = 0.5,
                       cap_s: float = 8.0, sleep: Callable[[float], Awaitable[Any]] = asyncio.sleep,
                       now: Callable[[], float] = time.monotonic, rand: Callable[[], float] = random.random,
                       on_retry: Callable[[LLMError, float], None] | None = None) -> T:
    """Retry only retryable classes, at most `max_retries` times, exponential backoff with full jitter, honouring
    Retry-After, and never sleeping past `deadline` (monotonic seconds)."""
    attempt = 0
    while True:
        if now() >= deadline:
            raise LLMError(ErrorClass.DEADLINE, "deadline reached before attempt")
        try:
            return await fn()
        except (Exception, asyncio.CancelledError) as exc:  # KeyboardInterrupt/SystemExit propagate untouched
            err = classify(exc)
            if err.cls == ErrorClass.CANCELLED:
                raise
            if not err.retryable or attempt >= max_retries:
                raise err from exc
            delay = err.retry_after if err.retry_after is not None else rand() * min(cap_s, base_s * 2 ** attempt)
            if now() + delay >= deadline:  # keep the provider's class and Retry-After: the router cools the pool, failover can run
                raise err from exc
            attempt += 1
            if on_retry:
                on_retry(err, delay)
            await sleep(delay)
