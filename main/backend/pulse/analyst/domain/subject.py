"""SubjectRef: a typed pin created by the UI "Explain this" action, so the question needs no guessing (Phase 10.2)."""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class SubjectRef(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    kind: Literal["assessment", "integrity_cell", "stint", "lap", "driver", "finding", "race_control_event"]
    driver: int | None = Field(default=None, ge=1, le=99)
    lap: int | None = Field(default=None, ge=1, le=200)
    stint: int | None = Field(default=None, ge=1, le=10)
    contract_id: str | None = Field(default=None, max_length=40, pattern=r"^[a-z_]+$")
    decision_id: str | None = Field(default=None, max_length=160, pattern=r"^[A-Za-z0-9_@|.:\-]+$")
    ref_id: str | None = Field(default=None, max_length=160, pattern=r"^[A-Za-z0-9_@|.:\-]+$")
    as_of_lap: int | None = Field(default=None, ge=1, le=200)
