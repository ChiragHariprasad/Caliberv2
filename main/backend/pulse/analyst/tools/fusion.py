"""Fusion tools: assessments, their history and a deterministic explanation of their status (A5 output)."""
from __future__ import annotations

from pulse.analyst.domain.evidence import EvidenceClass, ref_for_assessment, ref_for_finding
from pulse.analyst.snapshot import EvidenceSnapshot
from pulse.analyst.tools.driver import DriverInput
from pulse.analyst.tools.integrity import sia_status
from pulse.analyst.tools.spec import Partial, ToolSpec


def _view(a: dict) -> dict:
    u = a.get("uncertainty") or {}
    imp = a.get("impact") or {}
    return {
        "assessment_ref": f"{a['assessment_id']}@v{a.get('assessment_version', 1)}",
        "status": a.get("status"),
        "version": a.get("assessment_version"),
        "summary": imp.get("summary"),
        "trigger": (a.get("trigger") or {}).get("type"),
        "calibration_status": u.get("calibration_status"),
        "confirmation_basis": u.get("confirmation_basis"),
        "integrity_reasons": u.get("integrity_reasons") or [],
        "conflicts": [str(c) for c in (u.get("conflicts") or [])][:6],
        "evidence_coverage": u.get("evidence_coverage"),
        "confidence_basis": u.get("confidence_basis", "unavailable"),
        "dependency": u.get("dependency"),
    }


def _dep_status(s: EvidenceSnapshot, a: dict, driver: int) -> str:
    dep = (a.get("uncertainty") or {}).get("dependency") or {}
    contracts = set(dep.get("contracts") or [])
    if not contracts:
        return "NOT_APPLICABLE"
    laps = {int(x) for x in dep["laps"]} if dep.get("laps") else None
    return sia_status(s, driver, laps, contracts)[0]


def _get_driver_assessment(s: EvidenceSnapshot, a: DriverInput) -> Partial:
    cur = s.latest_assessment(a.driver)
    if cur is None:
        return Partial(data={"driver": a.driver, "assessment": None}, evidence_class=EvidenceClass.UNAVAILABLE, warnings=["NO_ASSESSMENT"])
    return Partial(data={"driver": a.driver, **_view(cur)}, refs=[ref_for_assessment(cur)],
                   integrity_status=_dep_status(s, cur, a.driver), evidence_class=EvidenceClass.DETERMINISTIC_CALCULATION)


def _get_assessment_history(s: EvidenceSnapshot, a: DriverInput) -> Partial:
    hist = s.assessments_for(a.driver)
    return Partial(data={"driver": a.driver, "items": [{"assessment_ref": _view(x)["assessment_ref"], "status": x.get("status"),
                                                         "summary": (x.get("impact") or {}).get("summary")} for x in hist]},
                   refs=[ref_for_assessment(x) for x in hist],
                   evidence_class=EvidenceClass.DETERMINISTIC_CALCULATION if hist else EvidenceClass.UNAVAILABLE,
                   warnings=[] if hist else ["NO_ASSESSMENT"])


def _get_fusion_findings(s: EvidenceSnapshot, a: DriverInput) -> Partial:
    cur = s.latest_assessment(a.driver)
    if cur is None:
        return Partial(data={"driver": a.driver, "items": []}, evidence_class=EvidenceClass.UNAVAILABLE, warnings=["NO_ASSESSMENT"])
    ids = set(cur.get("supporting_finding_refs") or [])
    fs = [f for f in s.findings if f["finding_id"] in ids and f.get("finding_type") != "INTEGRITY_ASSESSMENT"]
    return Partial(data={"driver": a.driver, "assessment_ref": _view(cur)["assessment_ref"],
                         "items": [{"ref": f["finding_id"], "type": f["finding_type"], "agent": f["agent_id"],
                                    "status": f.get("assessment_status")} for f in fs],
                         "integrity_supporting_count": len(ids) - len(fs)},
                   refs=[ref_for_assessment(cur)] + [ref_for_finding(f) for f in fs],
                   evidence_class=EvidenceClass.DETERMINISTIC_CALCULATION)


_STATUS_RULES = {
    "REJECTED": "an SIA decision the assessment depends on is DEGRADED, or the evidence contradicts it",
    "PROVISIONAL": "the evidence is insufficient, uncalibrated, not finalized, or SUSPECT",
    "CONFIRMED": "calibrated evidence with finalized HEALTHY SIA support or independent corroboration",
    "OBSERVED": "a direct observation with no strategic inference",
}


def _explain_assessment_status(s: EvidenceSnapshot, a: DriverInput) -> Partial:
    cur = s.latest_assessment(a.driver)
    if cur is None:
        return Partial(data={"driver": a.driver}, evidence_class=EvidenceClass.UNAVAILABLE, warnings=["NO_ASSESSMENT"])
    v = _view(cur)
    return Partial(
        data={"driver": a.driver, "assessment_ref": v["assessment_ref"], "status": v["status"],
              "rule": _STATUS_RULES.get(str(v["status"]), "unknown status"),
              "reasons": (v["integrity_reasons"] + v["conflicts"])[:8], "calibration_status": v["calibration_status"],
              "confirmation_basis": v["confirmation_basis"], "dependency": v["dependency"], "evidence_coverage": v["evidence_coverage"]},
        refs=[ref_for_assessment(cur)], integrity_status=_dep_status(s, cur, a.driver),
        evidence_class=EvidenceClass.DETERMINISTIC_CALCULATION,
        warnings=sorted({str(x).split(":")[0] for x in v["integrity_reasons"]}))  # e.g. SIA_EVIDENCE_NOT_FINALIZED


TOOLS = [
    ToolSpec("get_driver_assessment", "Latest fused assessment card for a driver", DriverInput, _get_driver_assessment, EvidenceClass.DETERMINISTIC_CALCULATION),
    ToolSpec("get_assessment_history", "All versions of a driver's assessment", DriverInput, _get_assessment_history, EvidenceClass.DETERMINISTIC_CALCULATION),
    ToolSpec("get_fusion_findings", "Agent findings that support the current assessment", DriverInput, _get_fusion_findings, EvidenceClass.DETERMINISTIC_CALCULATION),
    ToolSpec("explain_assessment_status", "Why an assessment is CONFIRMED/PROVISIONAL/REJECTED", DriverInput, _explain_assessment_status, EvidenceClass.DETERMINISTIC_CALCULATION),
]
