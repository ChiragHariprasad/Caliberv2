"""Integrity tools: SIA verdicts, provenance and uncertainty (read-only views of A6 / SIA Core v3 output)."""
from __future__ import annotations

from typing import Literal

from pydantic import Field

from pulse.analyst.domain.evidence import EvidenceClass, ref_for_finding, ref_for_state, ref_for_verdict
from pulse.analyst.snapshot import EvidenceSnapshot, verdict_lap
from pulse.analyst.tools.spec import Partial, ToolError, ToolInput, ToolSpec, worst_state

ContractId = Literal["lap_time", "sector_time", "driver_position", "weather_observation", "pit_speed"]


def verdicts_for(snapshot: EvidenceSnapshot, driver: int | None, laps: set[int] | None, contracts: set[str] | None) -> list[dict]:
    out = []
    for v in snapshot.verdicts:
        scope = v.get("scope") or {}
        cid = (v.get("contract") or {}).get("id")
        if contracts is not None and cid not in contracts:
            continue
        d = scope.get("driver_id")
        if driver is not None and d is not None and str(d) != str(driver):
            continue
        lap = verdict_lap(v)
        if laps is not None and lap is not None and lap not in laps:
            continue
        out.append(v)
    return out


def sia_status(snapshot: EvidenceSnapshot, driver: int | None, laps: set[int] | None, contracts: set[str]) -> tuple[str, list]:
    vs = verdicts_for(snapshot, driver, laps, contracts)
    return worst_state([v.get("integrity_state") for v in vs]), vs


def _summary(v: dict) -> dict:
    return {
        "decision_id": v.get("decision_instance_id"),
        "contract_id": (v.get("contract") or {}).get("id"),
        "scope": v.get("scope"),
        "state": v.get("integrity_state"),
        "finality": v.get("finality_status"),
        "witnesses": [w.get("code") for w in (v.get("witnesses") or [])][:6],
        "diagnosis": (v.get("diagnosis") or {}).get("result"),
    }


class VerdictInput(ToolInput):
    contract_id: ContractId
    driver: int | None = Field(default=None, ge=1, le=99)
    lap: int | None = Field(default=None, ge=1, le=200)


def _get_sia_verdict(s: EvidenceSnapshot, a: VerdictInput) -> Partial:
    vs = verdicts_for(s, a.driver, {a.lap} if a.lap else None, {a.contract_id})
    if a.driver is not None:
        vs = [v for v in vs if (v.get("scope") or {}).get("driver_id") is not None]
    items = [_summary(v) for v in sorted(vs, key=lambda v: (verdict_lap(v) or 0))]
    status = worst_state([v.get("integrity_state") for v in vs])
    return Partial(
        data={"contract_id": a.contract_id, "items": items, "state_counts": _counts(vs)},
        refs=[ref_for_verdict(v, s.session_id) for v in vs],
        integrity_status=status,
        evidence_class=EvidenceClass.INTEGRITY_VERIFIED if vs else EvidenceClass.UNAVAILABLE,
        warnings=(["SIA_DECISION_NOT_FINAL"] if _open(vs) else []) if vs else ["NO_SIA_DECISION_FOR_SCOPE"],
    )


def _open(vs: list[dict]) -> bool:
    """Any decision still revisable (finality OPEN): it may not be presented as verified."""
    return any(v.get("finality_status") != "FINAL" for v in vs)


def _counts(vs: list[dict]) -> dict[str, int]:
    out: dict[str, int] = {}
    for v in vs:
        out[str(v.get("integrity_state"))] = out.get(str(v.get("integrity_state")), 0) + 1
    return out


class DriverOptInput(ToolInput):
    driver: int | None = Field(default=None, ge=1, le=99)


def _get_integrity_findings(s: EvidenceSnapshot, a: DriverOptInput) -> Partial:
    vs = verdicts_for(s, a.driver, None, None)
    non_healthy = [v for v in vs if v.get("integrity_state") != "HEALTHY"]
    return Partial(
        data={
            "driver": a.driver,
            "decision_count": len(vs),
            "state_counts": _counts(vs),
            "items": [_summary(v) for v in non_healthy],
            "summary": {k: s.integrity_summary.get(k) for k in ("overall_state", "quarantined_count", "chain_verified", "finality_violations")},
        },
        refs=[ref_for_verdict(v, s.session_id) for v in non_healthy]
        + [ref_for_state(s.session_id, "integrity-summary", s.as_of.sequence, s.integrity_summary, source="agent-06-integrity")],
        integrity_status=worst_state([v.get("integrity_state") for v in vs]),
        evidence_class=EvidenceClass.INTEGRITY_VERIFIED,
    )


class DecisionInput(ToolInput):
    decision_id: str = Field(min_length=3, max_length=160, pattern=r"^[A-Za-z0-9_@|.:\-]+$")


def _find_decision(s: EvidenceSnapshot, decision_id: str) -> dict:
    v = next((v for v in s.verdicts if v.get("decision_instance_id") == decision_id), None)
    if v is None:
        raise ToolError("UNKNOWN_DECISION", f"no SIA decision {decision_id} in this snapshot")
    return v


def _get_provenance_chain(s: EvidenceSnapshot, a: DecisionInput) -> Partial:
    v = _find_decision(s, a.decision_id)
    roles = v.get("roles") or {}
    origins = sorted({d for r in roles.values() for d in (r.get("dependencies") or []) if str(d).startswith("S:")})
    return Partial(
        data={
            "decision_id": a.decision_id,
            "state": v.get("integrity_state"),
            "witnesses": [{"code": w.get("code"), "role": w.get("role")} for w in (v.get("witnesses") or [])][:8],
            "source_origins": origins,
            "support_atoms": sum(len(r.get("support_atom_ids") or []) for r in roles.values()),
            "chain_verified": a.decision_id not in s.chain_status.get("failed", []),
            "chain_scope": {"decisions": s.chain_status.get("decisions"), "verified": s.chain_status.get("verified")},
        },
        refs=[ref_for_verdict(v, s.session_id)],
        integrity_status=v.get("integrity_state") or "UNKNOWN",
        evidence_class=EvidenceClass.INTEGRITY_VERIFIED,
    )


def _explain_integrity_decision(s: EvidenceSnapshot, a: DecisionInput) -> Partial:
    v = _find_decision(s, a.decision_id)
    roles = v.get("roles") or {}
    return Partial(
        data={
            **_summary(v),
            "roles": {name: {"has_evidence": r.get("has_evidence"), "closed": r.get("closed")} for name, r in list(roles.items())[:6]},
            "decision_maturity": v.get("decision_maturity"),
        },
        refs=[ref_for_verdict(v, s.session_id)],
        integrity_status=v.get("integrity_state") or "UNKNOWN",
        evidence_class=EvidenceClass.INTEGRITY_VERIFIED,
    )


class FindingRefInput(ToolInput):
    driver: int = Field(ge=1, le=99)


def _get_uncertainty_details(s: EvidenceSnapshot, a: FindingRefInput) -> Partial:
    pace = sorted(s.findings_of({"PACE_DEVIATION"}, a.driver), key=lambda f: (f.get("result") or {}).get("lap_number") or 0)
    pit = s.findings_of({"PIT_WINDOW_OPPORTUNITY"}, a.driver)
    items = []
    refs = []
    warnings: list[str] = []
    if pace:
        u = pace[-1].get("uncertainty") or {}
        ist = u.get("interval_status", "UNCALIBRATED")
        items.append({"source": "pace_baseline", "interval_status": ist,
                      "baseline_status": u.get("baseline_status"), "ci95_low_sec": u.get("ci95_low_sec"),
                      "ci95_high_sec": u.get("ci95_high_sec"), "uncertainty_sec": u.get("uncertainty_sec"),
                      "sample_count": u.get("sample_count")})
        refs.append(ref_for_finding(pace[-1]))
        if ist != "CALIBRATED":
            warnings.append("UNCALIBRATED_INTERVAL")
    if pit:
        u = pit[-1].get("uncertainty") or {}
        items.append({"source": "pit_window", "calibration_status": u.get("calibration_status"), "uncertainty_sec": u.get("uncertainty_sec")})
        refs.append(ref_for_finding(pit[-1]))
    if not items:
        warnings.append("NO_UNCERTAINTY_RECORDED")
    return Partial(data={"driver": a.driver, "items": items}, refs=refs,
                   evidence_class=EvidenceClass.DETERMINISTIC_CALCULATION if items else EvidenceClass.UNAVAILABLE,
                   warnings=warnings)



def _get_evidence_references(s: EvidenceSnapshot, a: FindingRefInput) -> Partial:
    fs = [f for f in s.findings if (f.get("subject") or {}).get("driver_number") == a.driver and f.get("finding_type") != "INTEGRITY_ASSESSMENT"]
    return Partial(
        data={"driver": a.driver, "items": [{"ref_id": f["finding_id"], "type": f["finding_type"], "agent": f["agent_id"]} for f in fs]},
        refs=[ref_for_finding(f) for f in fs],
        evidence_class=EvidenceClass.DIRECT_OBSERVATION,
    )


TOOLS = [
    ToolSpec("get_sia_verdict", "SIA verdicts for a contract, optionally one driver/lap", VerdictInput, _get_sia_verdict, EvidenceClass.INTEGRITY_VERIFIED),
    ToolSpec("get_integrity_findings", "Integrity state counts and non-healthy SIA decisions", DriverOptInput, _get_integrity_findings, EvidenceClass.INTEGRITY_VERIFIED),
    ToolSpec("get_provenance_chain", "Witnesses, source origins and hash-chain status of one SIA decision", DecisionInput, _get_provenance_chain, EvidenceClass.INTEGRITY_VERIFIED),
    ToolSpec("explain_integrity_decision", "Why an SIA decision has its state", DecisionInput, _explain_integrity_decision, EvidenceClass.INTEGRITY_VERIFIED),
    ToolSpec("get_uncertainty_details", "Interval/calibration status behind a driver's pace and pit numbers", FindingRefInput, _get_uncertainty_details, EvidenceClass.DETERMINISTIC_CALCULATION),
    ToolSpec("get_evidence_references", "Recent evidence ids for a driver", FindingRefInput, _get_evidence_references, EvidenceClass.DIRECT_OBSERVATION),
]
