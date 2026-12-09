"""Typed LLM calls through Groq's OpenAI-compatible API, recorded and replayable.

Modes (`PULSE_LLM_MODE`):
- `live`   : record store first (cache); on a miss, call the provider within budget and record it.
- `replay` : record store only; a miss raises `LLMUnavailable("REPLAY_MISS")`. Never touches the network.
- `off`    : no LLM at all (deterministic-only).
Every failure (no key, quota, 429, timeout, open breaker, invalid output) raises `LLMUnavailable`,
and the caller falls back to its deterministic result. The pipeline never fails because of the LLM.
"""
from __future__ import annotations

import asyncio
import json
import os
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, TypeVar
from weakref import WeakValueDictionary

import httpx
from pydantic import BaseModel, ValidationError

from pulse.llm.budget import CircuitBreaker, RateBudget
from pulse.llm.groq_router import GroqRouter, RouterUnavailable
from pulse.llm.store import RecordStore, canonical, request_key, sha256

T = TypeVar("T", bound=BaseModel)

DEFAULT_BASE_URL = "https://api.groq.com/openai/v1"
# Model tiers, chosen from Groq's docs (2026-12-02): both support strict json_schema output.
DEFAULT_LARGE = "openai/gpt-oss-120b"   # Consequence agent, Explainer
DEFAULT_SMALL = "openai/gpt-oss-20b"    # race-control parsing, Skeptic


class LLMUnavailable(Exception):
    def __init__(self, reason: str) -> None:
        super().__init__(reason)
        self.reason = reason


@dataclass
class LLMResult[T: BaseModel]:
    output: T
    key: str
    model: str
    prompt_hash: str
    input_hash: str
    source: str  # "network" | "record_store"
    usage: dict[str, int]
    latency_ms: float


def _inline_refs(node: Any, defs: dict[str, Any]) -> Any:
    if isinstance(node, dict):
        if "$ref" in node:
            return _inline_refs(defs[node["$ref"].split("/")[-1]], defs)
        return {k: _inline_refs(v, defs) for k, v in node.items() if k not in ("$defs", "title", "default")}
    if isinstance(node, list):
        return [_inline_refs(v, defs) for v in node]
    return node


def strict_schema(model: type[BaseModel]) -> dict[str, Any]:
    """JSON Schema in the form strict structured output needs: refs inlined, every property
    required, no additional properties (optional values are expressed as `null` unions)."""
    raw = model.model_json_schema()
    s = _inline_refs(raw, raw.get("$defs", {}))

    def fix(n: Any) -> None:
        if isinstance(n, dict):
            if n.get("type") == "object" or "properties" in n:
                n["additionalProperties"] = False
                n["required"] = list(n.get("properties", {}))
            for v in n.values():
                fix(v)
        elif isinstance(n, list):
            for v in n:
                fix(v)

    fix(s)
    return s


@dataclass
class LLMStats:
    network_calls: int = 0
    cache_hits: int = 0
    tokens_in: int = 0
    tokens_out: int = 0
    latency_ms: list[float] = field(default_factory=list)
    failures: dict[str, int] = field(default_factory=dict)

    def fail(self, reason: str) -> None:
        self.failures[reason] = self.failures.get(reason, 0) + 1


class LLMClient:
    def __init__(
        self,
        *,
        mode: str,
        api_key: str | None,
        store: RecordStore,
        extra_keys: list[str] | None = None,
        base_url: str = DEFAULT_BASE_URL,
        budget: RateBudget | None = None,
        breaker: CircuitBreaker | None = None,
        transport: httpx.AsyncBaseTransport | None = None,
        timeout_s: float = 30.0,
        max_retries: int = 2,
        max_budget_wait_s: float = 65.0,
    ) -> None:
        self.mode = mode
        self.store = store
        self.base_url = base_url.rstrip("/")
        keys = [k for k in (api_key, *(extra_keys or [])) if k]
        self.router = GroqRouter(keys, self.base_url, transport, timeout_s, max_budget_wait_s, max_retries + 1)
        self.budget = budget or RateBudget()
        self.breaker = breaker or CircuitBreaker()
        if self.router.accounts:
            self.router.accounts[0].budget = self.budget
        self._request_locks: WeakValueDictionary[str, asyncio.Lock] = WeakValueDictionary()
        self.stats = LLMStats()
        self.last_unavailable: tuple[str, float] | None = None

    @property
    def breaker(self) -> CircuitBreaker:
        return self._breaker

    @breaker.setter
    def breaker(self, value: CircuitBreaker) -> None:
        self._breaker = value
        if self.router.accounts:
            self.router.accounts[0].breaker = value

    # ------------------------------------------------------------------ status
    def status(self) -> dict[str, Any]:
        accounts = self.router.snapshot()
        reason = None
        if self.mode == "off":
            reason = "LLM_MODE_OFF"
        elif self.mode == "live" and not accounts:
            reason = "NO_API_KEY"
        elif accounts and not any(a["available"] for a in accounts):
            reason = "ALL_ACCOUNTS_UNAVAILABLE"
            if len(accounts) == 1 and not accounts[0]["disabled"]:
                reason = "CIRCUIT_OPEN" if not self.breaker.allow() else self.budget.allow(1)[1]
        elif self.last_unavailable and time.time() - self.last_unavailable[1] < 60:
            reason = self.last_unavailable[0]
        lat = sorted(self.stats.latency_ms)
        return {
            "mode": self.mode,
            "accounts": accounts,
            "degraded": reason is not None,
            "degraded_reason": reason,
            "breaker": self.breaker.state,
            "remaining_requests": self.budget.remaining_requests,
            "remaining_tokens": self.budget.remaining_tokens,
            "network_calls": self.stats.network_calls,
            "cache_hits": self.stats.cache_hits,
            "tokens_in": self.stats.tokens_in,
            "tokens_out": self.stats.tokens_out,
            "latency_p50_ms": lat[len(lat) // 2] if lat else None,
            "failures": dict(self.stats.failures),
        }

    def _unavailable(self, reason: str) -> LLMUnavailable:
        self.stats.fail(reason)
        self.last_unavailable = (reason, time.time())
        return LLMUnavailable(reason)

    # ------------------------------------------------------------------ call
    async def structured(
        self,
        *,
        model: str,
        system: str,
        user_payload: dict[str, Any],
        output: type[T],
        temperature: float = 0.0,
        max_tokens: int = 2048,
        reasoning_effort: str | None = "low",
    ) -> LLMResult[T]:
        deadline = asyncio.get_running_loop().time() + self.router.timeout
        if self.mode == "off":
            raise self._unavailable("LLM_MODE_OFF")
        messages = [{"role": "system", "content": system}, {"role": "user", "content": canonical(user_payload)}]
        schema = strict_schema(output)
        params: dict[str, Any] = {"temperature": temperature, "max_tokens": max_tokens, "seed": 7}
        if reasoning_effort and model.startswith("openai/gpt-oss"):
            params["reasoning_effort"] = reasoning_effort  # fewer hidden reasoning tokens on the free tier
        key = request_key(model, messages, params, schema)
        prompt_hash, input_hash = sha256(system), sha256(user_payload)

        # One lock per active request hash. Waiting duplicates share the recorded result.
        lock = self._request_locks.setdefault(key, asyncio.Lock())
        try:
            async with asyncio.timeout_at(deadline):
                await lock.acquire()
        except TimeoutError:
            raise self._unavailable("TIMEOUT") from None
        try:
            rec = self.store.get(key)
            if rec is not None:
                self.stats.cache_hits += 1
                return LLMResult(output.model_validate(rec["parsed"]), key, model, prompt_hash, input_hash,
                                 "record_store", rec.get("usage") or {}, 0.0)
            if self.mode != "live":
                raise self._unavailable("REPLAY_MISS")
            if not self.router.accounts:
                raise self._unavailable("NO_API_KEY")

            body = {"model": model, "messages": messages, **params,
                    "response_format": {"type": "json_schema", "json_schema":
                        {"name": output.__name__, "strict": True, "schema": schema}}}
            t0 = time.perf_counter()
            parsed: T
            data: dict[str, Any]
            text: str
            usage: dict[str, int]

            def validate(response: httpx.Response) -> None:
                nonlocal parsed, data, text, usage
                try:
                    data = response.json()
                    text = data["choices"][0]["message"]["content"]
                    parsed = output.model_validate_json(text)
                    usage = {k: int(v) for k, v in (data.get("usage") or {}).items()
                             if isinstance(v, (int, float))}
                except (ValidationError, ValueError, KeyError, IndexError, TypeError, AttributeError, OverflowError):
                    raise RouterUnavailable("INVALID_OUTPUT") from None

            try:
                await self.router.post(body, len(canonical(messages)) // 3 + max_tokens,
                                       deadline=deadline, validate=validate)
            except RouterUnavailable as exc:
                raise self._unavailable(str(exc)) from None
            latency = (time.perf_counter() - t0) * 1000
            self.last_unavailable = None
            self.stats.network_calls += 1
            self.stats.tokens_in += usage.get("prompt_tokens", 0)
            self.stats.tokens_out += usage.get("completion_tokens", 0)
            self.stats.latency_ms.append(latency)
            self.store.put(key, {
                "key": key, "model": model, "params": params, "messages": messages, "schema": schema,
                "response_text": text, "parsed": json.loads(parsed.model_dump_json()), "usage": usage,
                "latency_ms": round(latency, 1), "recorded_at": time.time(), "provider_model": data.get("model"),
            })
            return LLMResult(parsed, key, model, prompt_hash, input_hash, "network", usage, latency)
        finally:
            lock.release()


_client: LLMClient | None = None


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[4]


def get_llm_client() -> LLMClient:
    """Configured from the environment; `.env` is loaded with python-dotenv (key never logged)."""
    global _client
    if _client is None:
        from dotenv import dotenv_values, find_dotenv, load_dotenv

        path = find_dotenv(usecwd=True)
        if path:
            load_dotenv(path, override=False)
        mode = os.environ.get("PULSE_LLM_MODE", "live").lower()
        store = RecordStore(os.environ.get("PULSE_LLM_RECORDS") or _repo_root() / "data" / "llm_records")
        # The project's .env is the declared home of the key; it wins over a (possibly stale) OS-level
        # variable of the same name, which is only the fallback. The value is never logged.
        env_values = dotenv_values(path) if path else {}
        keys = [env_values.get(name) or os.environ.get(name, "")
                for name in ("GROQ_API_KEY", "GROQ_API_KEY_2", "GROQ_API_KEY_3")]
        _client = LLMClient(mode=mode, api_key=keys[0], store=store, extra_keys=keys[1:],
                            base_url=os.environ.get("LLM_BASE_URL") or DEFAULT_BASE_URL)
    return _client


def model_large() -> str:
    return os.environ.get("LLM_MODEL") or DEFAULT_LARGE


def model_small() -> str:
    return os.environ.get("LLM_MODEL_SMALL") or DEFAULT_SMALL
