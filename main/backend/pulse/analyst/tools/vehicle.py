"""Vehicle-response tools over A3 PACE_DEVIATION findings (clean-air pace, traffic, anomalies)."""
from __future__ import annotations

from pulse.analyst.domain.evidence import EvidenceClass, ref_for_finding
from pulse.analyst.snapshot import EvidenceSnapshot
from pulse.analyst.tools.driver import DriverInput, pace_rows
from pulse.analyst.tools.integrity import sia_status
from pulse.analyst.tools.spec import Partial, ToolSpec


def _latest(s: EvidenceSnapshot, a: DriverInput) -> Partial:
    rows = pace_rows(s, a.driver)
    if not rows:
        return Partial(data={"driver": a.driver}, evidence_class=EvidenceClass.UNAVAILABLE, warnings=["NO_LAP_FINDINGS"])
    r = rows[-1]
    status, _ = sia_status(s, a.driver, {r["lap"]}, {"lap_time"})
    calibrated = r["baseline_status"] == "STINT_ROLLING_CALIBRATED"
    return Partial(data={"driver": a.driver, **{k: v for k, v in r.items() if k != "_f"},
                         "interval_status": "CALIBRATED" if calibrated else "UNCALIBRATED"},
                   refs=[ref_for_finding(r["_f"])], integrity_status=status,
                   evidence_class=EvidenceClass.DETERMINISTIC_CALCULATION,
                   warnings=[] if calibrated else ["UNCALIBRATED_INTERVAL"])


def _get_clean_air_pace(s: EvidenceSnapshot, a: DriverInput) -> Partial:
    rows = [r for r in pace_rows(s, a.driver) if r["clean_air_status"] == "CLEAN_AIR_CONFIRMED" and r["lap_time_sec"] is not None]
    if not rows:
        return Partial(data={"driver": a.driver, "items": []}, evidence_class=EvidenceClass.UNAVAILABLE, warnings=["NO_CLEAN_AIR_LAPS"])
    status, _ = sia_status(s, a.driver, {r["lap"] for r in rows}, {"lap_time"})
    return Partial(data={"driver": a.driver, "clean_air_laps": len(rows),
                         "items": [{"lap": r["lap"], "lap_time_sec": r["lap_time_sec"], "pace_delta_sec": r["pace_delta_sec"], "ref": r["ref"]} for r in rows]},
                   refs=[ref_for_finding(r["_f"]) for r in rows], integrity_status=status,
                   evidence_class=EvidenceClass.DIRECT_OBSERVATION)


def _get_traffic_impact(s: EvidenceSnapshot, a: DriverInput) -> Partial:
    rows = pace_rows(s, a.driver)
    counts: dict[str, int] = {}
    for r in rows:
        counts[str(r["clean_air_status"])] = counts.get(str(r["clean_air_status"]), 0) + 1
    traffic = [r for r in rows if r["clean_air_status"] == "TRAFFIC_AFFECTED"]
    return Partial(data={"driver": a.driver, "clean_air_status_counts": counts,
                         "items": [{"lap": r["lap"], "pace_delta_sec": r["pace_delta_sec"], "ref": r["ref"]} for r in traffic]},
                   refs=[ref_for_finding(r["_f"]) for r in (traffic or rows[-1:])],
                   evidence_class=EvidenceClass.DIRECT_OBSERVATION if rows else EvidenceClass.UNAVAILABLE,
                   warnings=[] if rows else ["NO_LAP_FINDINGS"])


def _get_pace_anomaly(s: EvidenceSnapshot, a: DriverInput) -> Partial:
    rows = pace_rows(s, a.driver)
    anomalies = [r for r in rows if r["classification"] not in (None, "NOMINAL_PACING", "BASELINE_INITIALIZING")]
    return Partial(data={"driver": a.driver, "laps_checked": len(rows),
                         "items": [{"lap": r["lap"], "classification": r["classification"], "pace_delta_sec": r["pace_delta_sec"], "ref": r["ref"]} for r in anomalies]},
                   refs=[ref_for_finding(r["_f"]) for r in (anomalies or rows[-1:])],
                   evidence_class=EvidenceClass.DETERMINISTIC_CALCULATION if rows else EvidenceClass.UNAVAILABLE,
                   warnings=[] if rows else ["NO_LAP_FINDINGS"])


TOOLS = [
    ToolSpec("get_vehicle_response", "Latest lap: time, baseline, delta, clean-air and interval status", DriverInput, _latest, EvidenceClass.DETERMINISTIC_CALCULATION),
    ToolSpec("get_clean_air_pace", "Recorded clean-air laps and their deltas", DriverInput, _get_clean_air_pace, EvidenceClass.DIRECT_OBSERVATION),
    ToolSpec("get_traffic_impact", "Clean-air vs traffic lap counts and traffic-lap deltas", DriverInput, _get_traffic_impact, EvidenceClass.DIRECT_OBSERVATION),
    ToolSpec("get_pace_anomaly", "Laps A3 classified as non-nominal", DriverInput, _get_pace_anomaly, EvidenceClass.DETERMINISTIC_CALCULATION),
]
