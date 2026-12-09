"""Plan model and bounded execution policy (Phase 8.2)."""
from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field, model_validator


class PlanStep(BaseModel):
    model_config = ConfigDict(extra="forbid")
    step_id: str = Field(pattern=r"^s\d{1,2}$")
    tool_id: str = Field(max_length=64)
    args: dict[str, Any] = Field(default_factory=dict)
    depends_on: list[str] = Field(default_factory=list, max_length=8)
    purpose: str = Field(default="", max_length=200)


class Plan(BaseModel):
    model_config = ConfigDict(extra="forbid")
    plan_id: str = Field(max_length=64)
    steps: list[PlanStep] = Field(min_length=1, max_length=8)

    @model_validator(mode="after")
    def _dag(self) -> "Plan":
        ids = [s.step_id for s in self.steps]
        if len(set(ids)) != len(ids):
            raise ValueError("duplicate step ids")
        known = set(ids)
        for s in self.steps:
            if not set(s.depends_on) <= known or s.step_id in s.depends_on:
                raise ValueError(f"step {s.step_id} depends on an unknown step")
        # acyclic: repeatedly remove steps whose deps are satisfied
        remaining = {s.step_id: set(s.depends_on) for s in self.steps}
        while remaining:
            ready = [k for k, d in remaining.items() if not d]
            if not ready:
                raise ValueError("plan dependencies contain a cycle")
            for k in ready:
                del remaining[k]
            for d in remaining.values():
                d.difference_update(ready)
        return self


class Policy(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    max_steps: int = 8
    max_tool_calls: int = 12
    max_replans: int = 2
    max_execution_s: float = 25.0
    max_input_tokens: int = 12000
    max_output_tokens: int = 2000
    max_concurrent_tools: int = 4
    max_llm_requests: int = 8  # model requests per execution (planner + executor + one repair), Pydantic AI UsageLimits
