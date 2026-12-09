"""The single factory mapping a registry entry to a Pydantic AI model. Pydantic AI is imported lazily so PULSE
starts without the optional `llm` extra."""
from __future__ import annotations

from typing import Any

from pulse.llm.errors import ErrorClass, LLMError
from pulse.llm.registry import ModelEntry


def build_model(entry: ModelEntry, api_key: str) -> Any:
    if entry.provider != "groq":
        raise LLMError(ErrorClass.MODEL_UNAVAILABLE, f"unsupported provider {entry.provider}")
    try:
        from pydantic_ai.models.groq import GroqModel
        from pydantic_ai.providers.groq import GroqProvider
    except ImportError as exc:
        raise LLMError(ErrorClass.MODEL_UNAVAILABLE, "SDK_MISSING") from exc
    if not api_key:
        raise LLMError(ErrorClass.AUTH, "no API key configured")
    from groq import AsyncGroq

    # max_retries=0: the SDK would otherwise retry 429/5xx itself, outside our retry budget, deadline and cooldowns
    return GroqModel(entry.model_id, provider=GroqProvider(groq_client=AsyncGroq(api_key=api_key, max_retries=0)))


def model_settings(entry: ModelEntry, max_output_tokens: int, timeout_s: float) -> dict[str, Any]:
    # Groq gpt-oss models do not support parallel tool calls; never request them from a model that lacks it.
    return {"max_tokens": min(max_output_tokens, entry.max_output), "timeout": timeout_s,
            "parallel_tool_calls": entry.parallel_tool_calls, "temperature": 0.0}
