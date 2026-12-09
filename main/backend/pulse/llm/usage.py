"""Per-request LLM usage records in a bounded ring, plus aggregates. Never stores prompts or secrets."""
from __future__ import annotations

import time
from collections import deque
from dataclasses import asdict, dataclass, field

from pulse.llm.registry import MODELS, ModelEntry


@dataclass
class UsageRecord:
    trace_id: str
    task: str
    model: str
    input_tokens: int = 0
    output_tokens: int = 0
    requests: int = 0
    tool_calls: int = 0
    cost_usd: float | None = None  # None -> "unknown"
    latency_ms: float = 0.0
    outcome: str = "OK"
    retries: int = 0
    at: float = field(default_factory=time.time)

    def public(self) -> dict:
        d = asdict(self)
        d["cost_usd"] = "unknown" if self.cost_usd is None else round(self.cost_usd, 6)
        return d


def cost(entry: ModelEntry | None, input_tokens: int, output_tokens: int) -> float | None:
    if entry is None or entry.price_in_per_1m is None or entry.price_out_per_1m is None:
        return None
    return input_tokens / 1e6 * entry.price_in_per_1m + output_tokens / 1e6 * entry.price_out_per_1m


class UsageLedger:
    def __init__(self, maxlen: int = 500) -> None:
        self.records: deque[UsageRecord] = deque(maxlen=maxlen)
        self._totals = {"requests": 0, "input_tokens": 0, "output_tokens": 0, "tool_calls": 0, "executions": 0}
        self._known_cost = 0.0
        self._unknown_cost_executions = 0
        self._day_cost: dict[str, float] = {}

    def add(self, rec: UsageRecord) -> None:
        self.records.append(rec)
        self._totals["executions"] += 1
        for k in ("requests", "input_tokens", "output_tokens", "tool_calls"):
            self._totals[k] += getattr(rec, k)
        if rec.cost_usd is None:
            self._unknown_cost_executions += int(rec.requests > 0)
        else:
            self._known_cost += rec.cost_usd
            day = time.strftime("%Y-%m-%d", time.gmtime(rec.at))
            self._day_cost[day] = self._day_cost.get(day, 0.0) + rec.cost_usd
            if len(self._day_cost) > 366:
                del self._day_cost[min(self._day_cost)]

    def spent_today(self) -> float:
        return self._day_cost.get(time.strftime("%Y-%m-%d", time.gmtime()), 0.0)

    def summary(self) -> dict:
        return {
            **self._totals,
            "known_cost_usd": round(self._known_cost, 6),
            "cost_usd": "unknown" if self._unknown_cost_executions else round(self._known_cost, 6),
            "executions_with_unknown_cost": self._unknown_cost_executions,
            "recent": [r.public() for r in list(self.records)[-20:]],
            "models": sorted({r.model for r in self.records}),
        }


def entry_for(model_key: str) -> ModelEntry | None:
    return MODELS.get(model_key)
