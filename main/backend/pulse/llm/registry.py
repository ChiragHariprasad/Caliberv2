"""Central model registry: the single source of truth for which LLM may be used, for what, and at what price.

Capabilities were verified against Groq's documentation on 2026-12-09 (console.groq.com/docs/models, /tool-use,
/structured-outputs, /rate-limits); see reports/agentic_transformation/MODEL_SELECTION_REPORT.md. Env may override
the model id (PULSE_LLM_MODEL) but only to another registered entry.
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class ModelEntry:
    key: str
    provider: str  # "groq" | "test"
    model_id: str
    purposes: frozenset[str]  # "plan", "answer", "classify"
    tool_calling: bool
    structured_output: bool  # strict JSON-schema output
    parallel_tool_calls: bool
    streaming: bool
    context_limit: int
    max_output: int
    timeout_s: float
    price_in_per_1m: float | None  # USD; None = unknown -> cost reported "unknown"
    price_out_per_1m: float | None
    billing_group: str = "groq-default"


@dataclass(frozen=True)
class QuotaPool:
    name: str
    billing_group: str
    max_concurrency: int
    rpm: int
    tpm: int
    models: tuple[str, ...] = field(default_factory=tuple)


MODELS: dict[str, ModelEntry] = {
    "groq:gpt-oss-120b": ModelEntry(
        key="groq:gpt-oss-120b", provider="groq", model_id="openai/gpt-oss-120b",
        purposes=frozenset({"plan", "answer"}), tool_calling=True, structured_output=True,
        parallel_tool_calls=False,  # Groq tool-use table: "Parallel Tool Use Support? No"
        streaming=True, context_limit=131_072, max_output=65_536, timeout_s=20.0,
        price_in_per_1m=0.33, price_out_per_1m=0.71,
    ),
    "groq:gpt-oss-20b": ModelEntry(
        key="groq:gpt-oss-20b", provider="groq", model_id="openai/gpt-oss-20b",
        purposes=frozenset({"classify"}), tool_calling=True, structured_output=True, parallel_tool_calls=False,
        streaming=True, context_limit=131_072, max_output=65_536, timeout_s=10.0,
        price_in_per_1m=0.17, price_out_per_1m=0.36,
    ),
    "groq:llama-3.3-70b-versatile": ModelEntry(
        key="groq:llama-3.3-70b-versatile", provider="groq", model_id="llama-3.3-70b-versatile",
        purposes=frozenset({"plan", "answer"}), tool_calling=True,
        structured_output=False,  # JSON object mode only; no strict schema
        parallel_tool_calls=True, streaming=True, context_limit=131_072, max_output=32_768, timeout_s=20.0,
        price_in_per_1m=None, price_out_per_1m=None,  # "ContactSales" on the models page
    ),
}

DEFAULT_MODEL = "openai/gpt-oss-120b"

# Default: exactly one pool and one model. Groq's two pages disagree on developer limits (models page 1K RPM /
# 250K TPM, rate-limits page 30 RPM / 8K TPM); the lower values are used.
DEFAULT_POOLS: tuple[QuotaPool, ...] = (
    QuotaPool(name="groq-default", billing_group="groq-default", max_concurrency=2, rpm=30, tpm=8_000,
              models=("groq:gpt-oss-120b",)),
)


def entry_for_model_id(model_id: str) -> ModelEntry | None:
    return next((m for m in MODELS.values() if m.model_id == model_id), None)


def eligible(entry: ModelEntry, purpose: str, needs_tools: bool, needs_structured: bool) -> bool:
    """Never route a task to a model lacking a capability it needs."""
    return (purpose in entry.purposes and (entry.tool_calling or not needs_tools)
            and (entry.structured_output or not needs_structured))
