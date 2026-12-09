"""Tyre/strategy tools over A4 (degradation, pit window) and A1 (neutralisation exposure) findings."""
from __future__ import annotations

from pydantic import Field

from pulse.analyst.domain.evidence import EvidenceClass, ref_for_finding
from pulse.analyst.snapshot import EvidenceSnapshot
from pulse.analyst.tools.driver import DriverInput
from pulse.analyst.tools.integrity import sia_status
from pulse.analyst.tools.spec import Partial, ToolError, ToolInput, ToolSpec


def _deg_row(f: dict) -> dict:
    r = f.get("result") or {}
    return {"compound": r.get("compound"), "stint_age": r.get("stint_age"), "slope_sec_per_lap": r.get("slope_sec_per_lap"),
            "slope_se_sec_per_lap": r.get("slope_se_sec_per_lap"), "sample_laps": r.get("sample_laps"),
            "calibration_status": r.get("calibration_status"), "ref": f["finding_id"]}


def _get_tyre_degradation(s: EvidenceSnapshot, a: DriverInput) -> Partial:
    deg = s.findings_of({"DEGRADATION_ANALYSIS"}, a.driver)
    if not deg:
        return Partial(data={"driver": a.driver}, evidence_class=EvidenceClass.UNAVAILABLE, warnings=["NO_DEGRADATION_FINDINGS"])
    row = _deg_row(deg[-1])
    w = [] if row["calibration_status"] == "DRIVER_STINT_CALIBRATED" else [f"DEGRADATION_{row['calibration_status']}"]
    return Partial(data={"driver": a.driver, **row}, refs=[ref_for_finding(deg[-1])],
                   evidence_class=EvidenceClass.DETERMINISTIC_CALCULATION, warnings=w)


def _get_tyre_compound_history(s: EvidenceSnapshot, a: DriverInput) -> Partial:
    deg = s.findings_of({"DEGRADATION_ANALYSIS"}, a.driver)
    seq: list[str] = []
    for f in deg:
        c = (f.get("result") or {}).get("compound")
        if c and (not seq or seq[-1] != c):
            seq.append(c)
    return Partial(data={"driver": a.driver, "compounds_in_order": seq}, refs=[ref_for_finding(f) for f in deg][-10:],
                   evidence_class=EvidenceClass.DIRECT_OBSERVATION if seq else EvidenceClass.UNAVAILABLE,
                   warnings=[] if seq else ["NO_COMPOUND_FINDINGS"])


def _stint_table(s: EvidenceSnapshot, driver: int) -> list[dict]:
    rows: list[dict] = []
    for f in s.findings_of({"DEGRADATION_ANALYSIS"}, driver):
        row = _deg_row(f)
        if not rows or rows[-1]["compound"] != row["compound"]:
            rows.append({"stint_seq": len(rows) + 1, **row, "_f": f})
        else:
            rows[-1].update(row, _f=f)
    return rows


class StintInput(DriverInput):
    stint_seq: int = Field(ge=1, le=10)


def _get_stint_performance(s: EvidenceSnapshot, a: StintInput) -> Partial:
    rows = _stint_table(s, a.driver)
    if a.stint_seq > len(rows):
        raise ToolError("UNKNOWN_STINT", f"driver {a.driver} has {len(rows)} observed stints")
    r = rows[a.stint_seq - 1]
    return Partial(data={"driver": a.driver, **{k: v for k, v in r.items() if k != "_f"}}, refs=[ref_for_finding(r["_f"])],
                   evidence_class=EvidenceClass.DETERMINISTIC_CALCULATION)


class CompareStintInput(ToolInput):
    driver: int = Field(ge=1, le=99)
    stint_a: int = Field(ge=1, le=10)
    stint_b: int = Field(ge=1, le=10)


def _compare_stint_performance(s: EvidenceSnapshot, a: CompareStintInput) -> Partial:
    rows = _stint_table(s, a.driver)
    if max(a.stint_a, a.stint_b) > len(rows):
        raise ToolError("UNKNOWN_STINT", f"driver {a.driver} has {len(rows)} observed stints")
    ra, rb = rows[a.stint_a - 1], rows[a.stint_b - 1]
    clean = lambda r: {k: v for k, v in r.items() if k != "_f"}  # noqa: E731
    return Partial(data={"driver": a.driver, "a": clean(ra), "b": clean(rb)}, refs=[ref_for_finding(ra["_f"]), ref_for_finding(rb["_f"])],
                   evidence_class=EvidenceClass.DETERMINISTIC_CALCULATION)


def _get_pit_window_assessment(s: EvidenceSnapshot, a: DriverInput) -> Partial:
    pw = s.findings_of({"PIT_WINDOW_OPPORTUNITY"}, a.driver)
    if not pw:
        return Partial(data={"driver": a.driver, "pit_window": None}, evidence_class=EvidenceClass.UNAVAILABLE, warnings=["NO_PIT_WINDOW_FINDING"])
    f = pw[-1]
    r, u = f.get("result") or {}, f.get("uncertainty") or {}
    rng = r.get("evidence_lap_range")
    laps = set(range(rng[0], rng[1] + 1)) if isinstance(rng, list) and len(rng) == 2 else None
    status, _ = sia_status(s, a.driver, laps, {"lap_time", "driver_position"})
    warnings = []
    if r.get("calibration_status") == "PRIOR_UNMEASURED" or "PRIOR_UNMEASURED" in str(r.get("calibration_status")):
        warnings.append("PRIOR_UNMEASURED: pit loss is a prior, not measured in this session")
    if str(r.get("reentry_window", "")).startswith("UNMEASURED"):
        warnings.append(f"REENTRY_{r.get('reentry_window')}")
    return Partial(
        data={"driver": a.driver, "neutralisation_mode": r.get("neutralisation_mode"), "current_compound": r.get("current_compound"),
              "target_compound": r.get("target_compound"), "net_time_saving_sec": r.get("net_time_saving_sec"),
              "uncertainty_sec": r.get("uncertainty_sec"), "calibration_status": r.get("calibration_status"),
              "reentry_window": r.get("reentry_window"), "evidence_lap_range": rng, "finding_status": f.get("assessment_status"),
              "assumptions": [str(x)[:120] for x in (u.get("model_limitations") or [])][:4]},
        refs=[ref_for_finding(f)], integrity_status=status, evidence_class=EvidenceClass.DETERMINISTIC_CALCULATION, warnings=warnings)


def _get_neutralisation_impact(s: EvidenceSnapshot, a: DriverInput) -> Partial:
    ex = s.findings_of({"DRIVER_EVENT_EXPOSURE"}, a.driver)
    items = [{"event_type": (f.get("result") or {}).get("event_type"), "exposure_level": (f.get("result") or {}).get("exposure_level"),
              "pit_window_status": (f.get("result") or {}).get("pit_window_status"), "ref": f["finding_id"]} for f in ex]
    return Partial(data={"driver": a.driver, "items": items}, refs=[ref_for_finding(f) for f in ex][-10:],
                   evidence_class=EvidenceClass.DIRECT_OBSERVATION if items else EvidenceClass.UNAVAILABLE,
                   warnings=[] if items else ["NO_NEUTRALISATION_EXPOSURE_FINDINGS"])


TOOLS = [
    ToolSpec("get_tyre_degradation", "Latest fuel-compensated degradation estimate for a driver", DriverInput, _get_tyre_degradation, EvidenceClass.DETERMINISTIC_CALCULATION),
    ToolSpec("get_tyre_compound_history", "Order of compounds observed for a driver", DriverInput, _get_tyre_compound_history, EvidenceClass.DIRECT_OBSERVATION),
    ToolSpec("get_stint_performance", "Degradation summary of one observed stint", StintInput, _get_stint_performance, EvidenceClass.DETERMINISTIC_CALCULATION),
    ToolSpec("compare_stint_performance", "Two stints of one driver side by side", CompareStintInput, _compare_stint_performance, EvidenceClass.DETERMINISTIC_CALCULATION),
    ToolSpec("get_pit_window_assessment", "Latest pit-window evaluation with assumptions and calibration flags", DriverInput, _get_pit_window_assessment, EvidenceClass.DETERMINISTIC_CALCULATION),
    ToolSpec("get_neutralisation_impact", "Safety-car/VSC exposure findings for a driver", DriverInput, _get_neutralisation_impact, EvidenceClass.DIRECT_OBSERVATION),
]
