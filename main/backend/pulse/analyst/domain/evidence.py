"""Canonical evidence reference and evidence classes (Phase 6.1/6.2)."""
from __future__ import annotations

import hashlib
import json
from enum import Enum
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict


class EvidenceClass(str, Enum):
    DIRECT_OBSERVATION = "DIRECT_OBSERVATION"
    DETERMINISTIC_CALCULATION = "DETERMINISTIC_CALCULATION"
    INTEGRITY_VERIFIED = "INTEGRITY_VERIFIED"
    INFERENCE = "INFERENCE"
    HYPOTHESIS = "HYPOTHESIS"
    UNCERTAIN = "UNCERTAIN"
    UNAVAILABLE = "UNAVAILABLE"


# Strength order used for ceilings: a claim's class may not exceed the ceiling of the tool that produced its refs.
CLASS_RANK = {
    EvidenceClass.UNAVAILABLE: 0,
    EvidenceClass.UNCERTAIN: 1,
    EvidenceClass.HYPOTHESIS: 2,
    EvidenceClass.INFERENCE: 3,
    EvidenceClass.DETERMINISTIC_CALCULATION: 4,
    EvidenceClass.DIRECT_OBSERVATION: 4,
    EvidenceClass.INTEGRITY_VERIFIED: 5,
}

# "state" (extension): a read of projected live state (session/driver/integrity summary) at the snapshot sequence.
RefKind = Literal["finding", "assessment", "ledger_entry", "decision", "envelope", "lap", "stint", "contract", "evidence_atom", "artifact", "state"]


def content_hash(obj: Any) -> str:
    return hashlib.blake2b(json.dumps(obj, sort_keys=True, default=str).encode(), digest_size=16).hexdigest()


class EvidenceRef(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    ref_id: str
    kind: RefKind
    session_id: str
    driver_number: int | None = None
    lap: int | None = None
    stint_id: int | None = None
    event_id: str | None = None
    finding_id: str | None = None
    assessment_id: str | None = None
    contract_id: str | None = None
    decision_id: str | None = None
    evidence_id: str | None = None
    source: str
    recorded_at: str | None = None
    valid_time_interval: tuple[str, str] | None = None
    provenance: dict[str, Any] | None = None
    scope: dict[str, str] | None = None
    sia_status: str | None = None
    content_hash: str


def ref_for_finding(f: dict[str, Any], *, sia_status: str | None = None) -> EvidenceRef:
    from pulse.analyst.snapshot import finding_lap

    res = f.get("result") or {}
    prov = res.get("source_provenance")
    return EvidenceRef(
        ref_id=f["finding_id"],
        kind="finding",
        session_id=f["session_id"],
        driver_number=(f.get("subject") or {}).get("driver_number"),
        lap=finding_lap(f),
        event_id=f.get("trigger_event_id") or ((f.get("evidence_refs") or [None])[0]),
        finding_id=f["finding_id"],
        contract_id=res.get("contract_id"),
        decision_id=res.get("decision_instance_id"),
        source=f.get("agent_id", "unknown"),
        recorded_at=f.get("as_of_event_time"),
        provenance=prov if isinstance(prov, dict) else ({"provider": prov} if prov else None),
        sia_status=sia_status or res.get("integrity_state"),
        content_hash=content_hash(f),
    )


def ref_for_assessment(a: dict[str, Any]) -> EvidenceRef:
    return EvidenceRef(
        ref_id=f"{a['assessment_id']}@v{a.get('assessment_version', 1)}",
        kind="assessment",
        session_id=a["session_id"],
        driver_number=(a.get("subject") or {}).get("driver_number"),
        assessment_id=a["assessment_id"],
        source="agent-05-fusion",
        recorded_at=a.get("as_of_event_time"),
        sia_status=None,
        content_hash=content_hash(a),
    )


def ref_for_verdict(v: dict[str, Any], session_id: str) -> EvidenceRef:
    scope = {str(k): str(x) for k, x in (v.get("scope") or {}).items()}
    lap = scope.get("lap_number")
    drv = scope.get("driver_id")
    return EvidenceRef(
        ref_id=str(v["decision_instance_id"]),
        kind="decision",
        session_id=session_id,
        driver_number=int(drv) if drv and drv.isdigit() else None,
        lap=int(lap) if lap and lap.isdigit() else None,
        contract_id=(v.get("contract") or {}).get("id"),
        decision_id=str(v["decision_instance_id"]),
        source="agent-06-integrity/sia_core_v3",
        recorded_at=v.get("knowledge_time"),
        scope=scope,
        sia_status=v.get("integrity_state"),
        content_hash=content_hash(v),
    )


def ref_for_state(session_id: str, key: str, sequence: int, payload: Any, driver: int | None = None, source: str = "StateStore") -> EvidenceRef:
    """Projected state has no finding id; cite it by what it is and the event sequence it was read at."""
    return EvidenceRef(ref_id=f"state:{key}@{sequence}", kind="state", session_id=session_id, driver_number=driver,
                       source=source, content_hash=content_hash(payload))
