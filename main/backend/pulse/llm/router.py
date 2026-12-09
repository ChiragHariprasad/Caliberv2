"""LLM router (separate from the PULSE event router): capability-matched model selection, per-pool concurrency and
rate tracking, cooldown/recovery, failover only across distinct billing groups, budgets and health."""
from __future__ import annotations

import asyncio
import time
from collections import deque
from dataclasses import dataclass, field, replace
from typing import Callable

from pulse.llm.errors import ErrorClass, LLMError
from pulse.llm.registry import DEFAULT_POOLS, MODELS, ModelEntry, QuotaPool, eligible
from pulse.llm.usage import UsageLedger

AUTH_COOLDOWN_S = 300.0
RATE_COOLDOWN_S = 30.0
NETWORK_COOLDOWN_S = 15.0


def _sdk_importable() -> bool:
    try:
        import pydantic_ai  # noqa: F401
    except ImportError:
        return False
    return True


@dataclass
class PoolState:
    pool: QuotaPool
    sem: asyncio.Semaphore
    cooldown_until: float = 0.0
    cooldown_reason: str | None = None  # AUTH_FAILED | RATE_LIMITED | UNREACHABLE
    request_times: deque[float] = field(default_factory=deque)  # pruned to the last 60 s on every select
    tokens: deque[tuple[float, int]] = field(default_factory=deque)


@dataclass(frozen=True)
class Route:
    entry: ModelEntry
    pool: QuotaPool


class LLMRouter:
    def __init__(self, *, enabled: bool, api_key_present: bool, pools: tuple[QuotaPool, ...] = DEFAULT_POOLS,
                 daily_spend_cap_usd: float | None = None, now: Callable[[], float] = time.monotonic,
                 sdk_available: bool | None = None) -> None:
        self.enabled = enabled
        self.api_key_present = api_key_present
        self.daily_spend_cap_usd = daily_spend_cap_usd
        self.now = now
        self.sdk_available = _sdk_importable() if sdk_available is None else sdk_available
        self.pools = {p.name: PoolState(p, asyncio.Semaphore(p.max_concurrency)) for p in pools}
        self.usage = UsageLedger()

    # ---- health -------------------------------------------------------------------------------------------
    def health(self) -> dict:
        if not self.enabled:
            return {"status": "DISABLED", "reason": "PULSE_LLM_ENABLED is false"}
        if not self.sdk_available:
            return {"status": "SDK_MISSING", "reason": "install the 'llm' extra (pydantic-ai-slim[groq])"}
        if not self.api_key_present:
            return {"status": "AUTH_FAILED", "reason": "no API key configured"}
        t = self.now()
        states = [s for s in self.pools.values() if s.cooldown_until > t]
        if states and len(states) == len(self.pools):  # every pool cooling down
            s = min(states, key=lambda x: x.cooldown_until)
            return {"status": s.cooldown_reason or "UNREACHABLE", "retry_in_s": round(s.cooldown_until - t, 1)}
        return {"status": "HEALTHY", "pools": [p for p in self.pools]}

    # ---- selection ----------------------------------------------------------------------------------------
    def select(self, purpose: str, *, needs_tools: bool = True, needs_structured: bool = True,
               exclude_billing_groups: frozenset[str] = frozenset(), prefer_model_id: str | None = None) -> Route:
        if self.health()["status"] in {"DISABLED", "SDK_MISSING"} or not self.api_key_present:
            raise LLMError(ErrorClass.MODEL_UNAVAILABLE if self.api_key_present else ErrorClass.AUTH, self.health()["status"])
        if self.daily_spend_cap_usd is not None and self.usage.spent_today() >= self.daily_spend_cap_usd:
            raise LLMError(ErrorClass.BUDGET, "daily spend cap reached")
        t = self.now()
        local_limit = False
        for st in self.pools.values():
            if st.cooldown_reason and st.cooldown_until <= t:
                st.cooldown_reason = None  # cooldown expired
            if st.cooldown_until > t or st.pool.billing_group in exclude_billing_groups:
                continue
            if self._rate_exhausted(st, t):
                local_limit = True
                continue
            keys = sorted(st.pool.models, key=lambda k: MODELS[k].model_id != prefer_model_id if k in MODELS else True)
            for key in keys:  # the configured model first, if this pool serves it
                entry = MODELS.get(key)
                if entry and eligible(entry, purpose, needs_tools, needs_structured):
                    return Route(entry, st.pool)
        if local_limit or any(s.cooldown_reason == "RATE_LIMITED" and s.cooldown_until > t for s in self.pools.values()):
            raise LLMError(ErrorClass.RATE_LIMIT, f"rate limit reached for {purpose}", retry_after=1.0)
        raise LLMError(ErrorClass.MODEL_UNAVAILABLE, f"no eligible model for {purpose}")

    def failover(self, failed: Route, purpose: str, **caps: bool) -> Route | None:
        """Cross-pool failover only to a pool with a different billing group: two keys on one account share quota."""
        try:
            return self.select(purpose, exclude_billing_groups=frozenset({failed.pool.billing_group}), **caps)
        except LLMError:
            return None

    def _rate_exhausted(self, st: PoolState, t: float) -> bool:
        while st.request_times and t - st.request_times[0] > 60:
            st.request_times.popleft()
        while st.tokens and t - st.tokens[0][0] > 60:
            st.tokens.popleft()
        return len(st.request_times) >= st.pool.rpm or sum(n for _, n in st.tokens) >= st.pool.tpm

    # ---- accounting & cooldown ----------------------------------------------------------------------------
    def slot(self, route: Route) -> asyncio.Semaphore:
        return self.pools[route.pool.name].sem

    def record_request(self, route: Route, tokens: int) -> None:
        st = self.pools[route.pool.name]
        t = self.now()
        st.request_times.append(t)
        st.tokens.append((t, tokens))

    def report_error(self, route: Route, err: LLMError) -> None:
        st = self.pools[route.pool.name]
        t = self.now()
        if err.cls == ErrorClass.AUTH:  # cooldown and re-check, not a permanent latch
            st.cooldown_until, st.cooldown_reason = t + AUTH_COOLDOWN_S, "AUTH_FAILED"
        elif err.cls == ErrorClass.RATE_LIMIT:
            st.cooldown_until, st.cooldown_reason = t + (err.retry_after or RATE_COOLDOWN_S), "RATE_LIMITED"
        elif err.cls in {ErrorClass.NETWORK, ErrorClass.SERVER, ErrorClass.MODEL_UNAVAILABLE}:
            st.cooldown_until, st.cooldown_reason = t + NETWORK_COOLDOWN_S, "UNREACHABLE"

    def report_success(self, route: Route) -> None:
        st = self.pools[route.pool.name]
        st.cooldown_until, st.cooldown_reason = 0.0, None


def pools_for(model_id: str) -> tuple[QuotaPool, ...]:
    """The configured model is served by the default Groq pool (same key, same billing group)."""
    entry = next((e for e in MODELS.values() if e.model_id == model_id), None)
    if entry is None or any(entry.key in p.models for p in DEFAULT_POOLS):
        return DEFAULT_POOLS
    first = DEFAULT_POOLS[0]
    return (replace(first, models=(entry.key, *first.models)), *DEFAULT_POOLS[1:])


_ROUTER: LLMRouter | None = None


def get_llm_router() -> LLMRouter:
    global _ROUTER
    if _ROUTER is None:
        from pulse.config import get_settings

        s = get_settings()
        _ROUTER = LLMRouter(enabled=s.llm_enabled, api_key_present=bool(s.groq_api_key),
                            daily_spend_cap_usd=s.llm_daily_spend_cap_usd, pools=pools_for(s.llm_model))
    return _ROUTER


def reset_llm_router() -> None:
    global _ROUTER
    _ROUTER = None
