"""Precharge every network attempt. A disconnect may still be billable."""
from decimal import Decimal

from pydantic_ai.models.wrapper import WrapperModel


class UsageLimitExceeded(RuntimeError):
    """Subclasses RuntimeError so direct callers catch RuntimeError and errors.classify stops without retrying."""


class RunBudget:
    def __init__(self, limit):
        self.limit = Decimal(str(limit))
        self.spent = Decimal(0)
        self.stopped = None

    def reserve(self, amount):
        if self.stopped or amount + self.spent > self.limit:
            self.stopped = self.stopped or "next request could exceed run cap"
            raise UsageLimitExceeded(self.stopped)
        self.spent += amount


class BudgetedModel(WrapperModel):
    def __init__(self, model, entry, budget):
        super().__init__(model)
        self.entry = entry
        self.budget = budget

    async def request(self, messages, model_settings, model_request_parameters):
        entry = self.entry
        input_rate = Decimal(str(entry.price_in_per_1m)) / 1_000_000
        output_rate = Decimal(str(entry.price_out_per_1m)) / 1_000_000
        settings = dict(model_settings or {})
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

    async def request_stream(self, messages, model_settings, model_request_parameters, run_context=None):
        self.budget.stopped = "streaming is disabled under RunBudget"
        raise UsageLimitExceeded(self.budget.stopped)
