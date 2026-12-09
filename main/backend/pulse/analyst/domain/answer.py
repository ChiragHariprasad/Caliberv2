"""DraftAnswer (what an engine returns) and ValidatedAnswer (what the system emits) — Phase 6.3."""
from __future__ import annotations

from enum import Enum
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from pulse.analyst.domain.claims import Claim


class AnalysisMode(str, Enum):
    DETERMINISTIC = "DETERMINISTIC"
    LLM_VERIFIED = "LLM_VERIFIED"
    DETERMINISTIC_FALLBACK = "DETERMINISTIC_FALLBACK"


class ConfidenceLabel(str, Enum):
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"
    INSUFFICIENT_EVIDENCE = "INSUFFICIENT_EVIDENCE"


class Clarification(BaseModel):
    model_config = ConfigDict(extra="forbid")
    reason: str
    question: str
    options: list[str] = Field(default_factory=list, max_length=20)


class DraftAnswer(BaseModel):
    model_config = ConfigDict(extra="forbid")
    status: Literal["ANSWERED", "PARTIAL", "ABSTAIN"]
    narrative: str = Field(max_length=4000)
    claims: list[Claim] = Field(default_factory=list, max_length=24)
    caveats: list[str] = Field(default_factory=list, max_length=12)
    unanswered: list[str] = Field(default_factory=list, max_length=8)
    clarification: Clarification | None = None


class Segment(BaseModel):
    model_config = ConfigDict(extra="forbid")
    text: str
    claim_ids: list[str] = Field(default_factory=list)
    evidence_classes: list[str] = Field(default_factory=list)


class ValidatedAnswer(BaseModel):
    model_config = ConfigDict(extra="forbid")
    status: Literal["ANSWERED", "PARTIAL", "ABSTAIN"]
    narrative: str
    claims: list[Claim]
    caveats: list[str]
    unanswered: list[str]
    clarification: Clarification | None
    confidence_label: ConfidenceLabel
    analysis_mode: AnalysisMode
    as_of: dict
    trace_id: str
    segments: list[Segment]
    validation_errors: list[str] = Field(default_factory=list)
    fallback_reason: str | None = None
