"""Evidence-class rules (V5) and the rule-based confidence label (never produced by a model)."""
from __future__ import annotations

from pulse.analyst.domain.answer import ConfidenceLabel, DraftAnswer
from pulse.analyst.domain.evidence import CLASS_RANK, EvidenceClass
from pulse.analyst.tools.spec import ToolResult

# Evidence that is uncalibrated, not finalized or under-sampled caps confidence at LOW; live/unpinned state at MEDIUM.
WEAK_WARNINGS = ("UNCALIBRATED", "PRIOR_UNMEASURED", "NOT_FINAL", "INSUFFICIENT", "SIA_INTEGRITY_UNKNOWN")
SOFT_WARNINGS = ("LIVE_STATE", "LATEST_SAMPLE_ONLY")
NO_REF_CLASSES = {EvidenceClass.UNAVAILABLE, EvidenceClass.UNCERTAIN}
BASE_CLASSES = {EvidenceClass.DIRECT_OBSERVATION, EvidenceClass.DETERMINISTIC_CALCULATION, EvidenceClass.INTEGRITY_VERIFIED}


def ref_owners(trace: list[ToolResult]) -> dict[str, list[ToolResult]]:
    out: dict[str, list[ToolResult]] = {}
    for r in trace:
        if r.ok:
            for ref in r.evidence_refs:
                out.setdefault(ref.ref_id, []).append(r)
    return out


def check_classes(draft: DraftAnswer, trace: list[ToolResult]) -> list[str]:
    errors: list[str] = []
    owners = ref_owners(trace)
    by_id = {c.id: c for c in draft.claims}
    for c in draft.claims:
        if not c.evidence_refs and c.evidence_class not in NO_REF_CLASSES:
            errors.append(f"V5:{c.id}:claim without evidence refs")
            continue
        results = [r for ref in c.evidence_refs for r in owners.get(ref, [])]
        if results:
            ceiling = max(CLASS_RANK[r.evidence_class] for r in results)
            if CLASS_RANK[c.evidence_class] > ceiling and c.evidence_class not in {EvidenceClass.INFERENCE, EvidenceClass.HYPOTHESIS}:
                errors.append(f"V5:{c.id}:class {c.evidence_class.value} exceeds the evidence ceiling")
        if c.evidence_class == EvidenceClass.INTEGRITY_VERIFIED:
            statuses = {ref.sia_status for r in results for ref in r.evidence_refs if ref.ref_id in c.evidence_refs}
            if not results or statuses != {"HEALTHY"}:
                errors.append(f"V5:{c.id}:INTEGRITY_VERIFIED requires HEALTHY SIA evidence")
            elif any("SIA_DECISION_NOT_FINAL" in r.warnings for r in results):
                errors.append(f"V5:{c.id}:INTEGRITY_VERIFIED requires FINAL SIA decisions")
        if c.evidence_class == EvidenceClass.INFERENCE:
            base = [by_id[s] for s in c.supports if s in by_id and by_id[s].evidence_class in BASE_CLASSES]
            if not base:
                errors.append(f"V5:{c.id}:INFERENCE must rest on a direct or calculated claim")
    return errors


def confidence_label(draft: DraftAnswer, trace: list[ToolResult]) -> ConfidenceLabel:
    if draft.status == "ABSTAIN" or not draft.claims:
        return ConfidenceLabel.INSUFFICIENT_EVIDENCE
    owners = ref_owners(trace)
    used = {id(r): r for c in draft.claims for ref in c.evidence_refs for r in owners.get(ref, [])}.values()
    if any(r.integrity_status in {"DEGRADED", "UNKNOWN"} or r.evidence_class == EvidenceClass.UNAVAILABLE for r in used):
        return ConfidenceLabel.INSUFFICIENT_EVIDENCE
    if any(c.evidence_class == EvidenceClass.UNAVAILABLE for c in draft.claims):
        return ConfidenceLabel.INSUFFICIENT_EVIDENCE
    weak = any(r.integrity_status == "SUSPECT" or any(k in w for w in r.warnings for k in WEAK_WARNINGS) for r in used)
    if weak or all(c.evidence_class in {EvidenceClass.INFERENCE, EvidenceClass.HYPOTHESIS, EvidenceClass.UNCERTAIN} for c in draft.claims):
        return ConfidenceLabel.LOW
    if draft.status == "PARTIAL" or any(k in w for r in used for w in r.warnings for k in SOFT_WARNINGS) or any(c.evidence_class in {EvidenceClass.INFERENCE, EvidenceClass.HYPOTHESIS, EvidenceClass.UNCERTAIN} for c in draft.claims):
        return ConfidenceLabel.MEDIUM
    return ConfidenceLabel.HIGH
