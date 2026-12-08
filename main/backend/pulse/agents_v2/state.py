"""Typed state and LLM output schemas for the agents graph (Phase 4).

LLM output models use only required fields (nullable where a value may be absent), as Groq's
strict structured output requires.
"""
from __future__ import annotations

import operator
from typing import Annotated, Any, Literal

from pydantic import BaseModel, ConfigDict, Field

Option = Literal["PIT_NOW", "STAY_OUT", "DELAY"]


# ------------------------------------------------------------------ LLM output schemas
class Recommendation(BaseModel):
    model_config = ConfigDict(extra="forbid")
    driver_number: int
    option: Option
    net_delta_low_sec: float | None = Field(description="copied from the tool result, never computed")
    net_delta_high_sec: float | None = Field(description="copied from the tool result, never computed")
    cited_ids: list[str] = Field(description="finding / assessment / SIA decision IDs this rests on")
    rationale: str = Field(description="one or two sentences; only numbers that appear in the tool results")


class ConsequenceOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    recommendations: list[Recommendation]


ReasonCode = Literal["EVIDENCE_NOT_CITED", "SIA_NOT_HEALTHY", "INTERVAL_INCLUDES_LOSS", "NUMBERS_MISMATCH",
                     "CONTRADICTS_OTHER_DRIVER"]


class Review(BaseModel):
    model_config = ConfigDict(extra="forbid")
    driver_number: int
    verdict: Literal["ACCEPT", "HOLD"]
    reasons: list[str]  # deterministic check codes and verified SKEPTIC:<code> entries
    note: str = Field(default="", description="for CONTRADICTS_OTHER_DRIVER: which driver and why, in a few words")


class SkepticReview(BaseModel):
    """What the Skeptic LLM returns: a code per reason, so its claims can be checked."""
    model_config = ConfigDict(extra="forbid")
    driver_number: int
    verdict: Literal["ACCEPT", "HOLD"]
    reasons: list[ReasonCode]
    note: str


class SkepticOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    reviews: list[SkepticReview]


class Explanation(BaseModel):
    model_config = ConfigDict(extra="forbid")
    narrative: str
    cited_ids: list[str]


class RaceControlParse(BaseModel):
    """LLM fallback for race-control text the deterministic parser cannot classify."""
    model_config = ConfigDict(extra="forbid")
    event_type: Literal["VSC_DEPLOYED", "VSC_ENDING", "SAFETY_CAR_DEPLOYED", "SAFETY_CAR_ENDING",
                        "RED_FLAG", "TRACK_STATUS_GREEN", "YELLOW_FLAG", "INCIDENT_NOTICE",
                        "STEWARD_DECISION", "DRIVER_RETIRED", "OTHER"]
    driver_numbers: list[int]
    cited_ids: list[str]


# ------------------------------------------------------------------ graph state
class DriverRow(BaseModel):
    driver_number: int
    tools: dict[str, Any]           # get_gaps / get_tyre_state / simulate_pit / get_integrity_verdict outputs
    pit_finding_id: str | None
    assessment_id: str | None       # fusion's current STRATEGY revision (deterministic, untouched here)
    assessment_status: str | None


class Decision(BaseModel):
    driver_number: int
    option: Option
    net_delta_low_sec: float | None
    net_delta_high_sec: float | None
    status: Literal["HELD", "PROPOSED_AWAITING_APPROVAL", "OPERATOR_READY", "REJECTED_BY_OPERATOR"]
    hold_reasons: list[str] = Field(default_factory=list)
    assessment_id: str | None = None
    assessment_status: str | None = None   # SIA/fusion's own status; the agents never change it
    proposal_source: str = "DETERMINISTIC"


class GraphState(BaseModel):
    trace_id: str
    session_id: str
    trigger: dict[str, Any]
    condition: str                                  # VSC / SC / RED / GREEN
    use_llm: bool = True
    use_skeptic: bool = True
    require_approval: bool = True
    rows: list[DriverRow] = Field(default_factory=list)
    known_ids: list[str] = Field(default_factory=list)
    proposals: list[Recommendation] = Field(default_factory=list)
    proposal_source: str = ""
    reviews: list[Review] = Field(default_factory=list)
    review_source: str = ""
    decisions: list[Decision] = Field(default_factory=list)
    explanation: str = ""
    explanation_cited_ids: list[str] = Field(default_factory=list)
    explanation_source: str = ""
    approval: dict[str, Any] | None = None
    llm_calls: Annotated[list[dict[str, Any]], operator.add] = Field(default_factory=list)
    node_log: Annotated[list[str], operator.add] = Field(default_factory=list)
