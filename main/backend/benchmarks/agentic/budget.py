"""Precharge every network attempt. A disconnect may still be billable."""
from __future__ import annotations

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from decimal import Decimal
from typing import Any

from pydantic_ai import RunContext
from pydantic_ai.messages import ModelMessage, ModelResponse
from pydantic_ai.models import Model, ModelRequestParameters, StreamedResponse
from pydantic_ai.models.wrapper import WrapperModel
from pydantic_ai.settings import ModelSettings


class UsageLimitExceeded(RuntimeError):
    """Subclasses RuntimeError so direct callers catch RuntimeError and errors.classify stops without retrying."""


class RunBudget:
    def __init__(self, limit: Decimal | float | int | str) -> None:
        self.limit = Decimal(str(limit))
        self.spent = Decimal(0)
        self.stopped: str | None = None

    def reserve(self, amount: Decimal) -> None:
        if self.stopped or amount + self.spent > self.limit:
            self.stopped = self.stopped or "next request could exceed run cap"
            raise UsageLimitExceeded(self.stopped)
        self.spent += amount


class BudgetedModel(WrapperModel):
    def __init__(self, model: Model, entry: Any, budget: RunBudget) -> None:
        super().__init__(model)
        self.entry = entry
        self.budget = budget

    async def request(
        self,
        messages: list[ModelMessage],
        model_settings: ModelSettings | None,
        model_request_parameters: ModelRequestParameters,
    ) -> ModelResponse:
        entry = self.entry
        input_rate = Decimal(str(entry.price_in_per_1m)) / 1_000_000
        output_rate = Decimal(str(entry.price_out_per_1m)) / 1_000_000
        settings: ModelSettings = {**model_settings} if model_settings is not None else {}
        output_cap = min(settings.get("max_tokens") or 2048, 2048, entry.max_output)
        settings["max_tokens"] = output_cap
        reserved = entry.context_limit * input_rate + output_cap * output_rate
        self.budget.reserve(reserved)
        try:
            result = await super().request(messages, settings, model_request_parameters)
        except BaseException:
            # Keep the full reservation when provider accounting is unavailable.
            self.budget.stopped = "provider request failed with unknown cost"
            raise
        usage = result.usage
        if usage.input_tokens and usage.output_tokens:
            actual = usage.input_tokens * input_rate + usage.output_tokens * output_rate
            self.budget.spent += actual - reserved
        else:
            self.budget.stopped = "provider response omitted token usage"
        return result

    @asynccontextmanager
    async def request_stream(
        self,
        messages: list[ModelMessage],
        model_settings: ModelSettings | None,
        model_request_parameters: ModelRequestParameters,
        run_context: RunContext[Any] | None = None,
    ) -> AsyncGenerator[StreamedResponse, None]:
        self.budget.stopped = "streaming is disabled under RunBudget"
        raise UsageLimitExceeded(self.budget.stopped)
        yield
