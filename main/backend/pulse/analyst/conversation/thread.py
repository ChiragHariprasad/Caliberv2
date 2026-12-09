"""Thread turn state (Phase 10.1/10.3). A thread is bound to exactly one session and run (store.Thread); each finished
execution leaves one structured TurnState — never prose — that later turns build their context from."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from pulse.analyst.domain.evidence import EvidenceRef
from pulse.analyst.domain.subject import SubjectRef

MAX_CLAIMS_PER_TURN = 24


@dataclass(frozen=True)
class TurnState:
    execution_id: str
    status: str
    intent: str | None
    entities: dict[str, Any]
    subject: SubjectRef | None
    as_of_lap: int | None
    claims: tuple[dict[str, Any], ...] = ()  # {id, text, evidence_class, refs: [EvidenceRef...]} of the validated answer
    resolved_at_turn: int = 0
    needs_clarification: bool = False  # the turn asked the user something; the next message answers it


def turn_from_record(rec: Any, subject: SubjectRef | None, index: int) -> TurnState:
    """Only validated answers contribute claims; refs keep the exact EvidenceRef (with content_hash) the tool returned."""
    refs: dict[str, EvidenceRef] = {r.ref_id: r for res in rec.trace for r in res.evidence_refs}
    claims: list[dict[str, Any]] = []
    if rec.answer is not None and not rec.validation_errors:
        for c in rec.answer.claims[:MAX_CLAIMS_PER_TURN]:
            claims.append({"id": c.id, "text": c.text, "evidence_class": c.evidence_class.value if hasattr(c.evidence_class, "value") else c.evidence_class,
                           "refs": [refs[r] for r in c.evidence_refs if r in refs]})
    return TurnState(execution_id=rec.execution_id, status=rec.status, intent=rec.intent, entities=dict(rec.entities or {}),
                     subject=subject, as_of_lap=(rec.as_of or {}).get("lap"), claims=tuple(claims), resolved_at_turn=index,
                     needs_clarification=bool(rec.answer is not None and rec.answer.clarification is not None))

