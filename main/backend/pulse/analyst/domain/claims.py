"""Claims: the unit of grounding. Every factual sentence of an answer points at ≥1 claim, every claim at evidence."""
from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from pulse.analyst.domain.evidence import EvidenceClass


class ClaimValue(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(max_length=64)
    value: float | int | str | None
    unit: str | None = Field(default=None, max_length=16)
    ref: str | None = Field(default=None, max_length=200)


class Claim(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str = Field(pattern=r"^c\d{1,3}$")
    text: str = Field(max_length=400)
    evidence_class: EvidenceClass
    evidence_refs: list[str] = Field(default_factory=list, max_length=20)
    values: list[ClaimValue] = Field(default_factory=list, max_length=12)
    artifact_ids: list[str] = Field(default_factory=list, max_length=4)
    supports: list[str] = Field(default_factory=list, max_length=6)  # claim ids an INFERENCE rests on
