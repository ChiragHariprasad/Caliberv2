"""Driver tools: state, lap history, stints, pace comparison. Values come from A3/A4 findings; no new math
beyond counting and a mean of recorded deltas (shown with its inputs)."""
from __future__ import annotations

from pydantic import Field, model_validator

from pulse.analyst.domain.evidence import EvidenceClass, ref_for_finding, ref_for_state
from pulse.analyst.snapshot import EvidenceSnapshot
from pulse.analyst.tools.integrity import sia_status
from pulse.analyst.tools.spec import ArtifactSpec, Partial, ToolError, ToolInput, ToolSpec


class DriverInput(ToolInput):
    driver: int = Field(ge=1, le=99)


class LapHistoryInput(DriverInput):
    lap_from: int | None = Field(default=None, ge=1, le=200)
    lap_to: int | None = Field(default=None, ge=1, le=200)

    @model_validator(mode="after")
    def _order(self) -> "LapHistoryInput":
        if self.lap_from is not None and self.lap_to is not None and self.lap_to < self.lap_from:
            raise ValueError("lap_to must be >= lap_from")
        return self


def pace_rows(s: EvidenceSnapshot, driver: int, lap_from: int | None = None, lap_to: int | None = None) -> list[dict]:
    out = []
    for f in s.findings_of({"PACE_DEVIATION"}, driver):
        r = f.get("result") or {}
        lap = r.get("lap_number")
        if not isinstance(lap, int) or (lap_from and lap < lap_from) or (lap_to and lap > lap_to):
            continue
        out.append({"lap": lap, "lap_time_sec": r.get("lap_time_sec"), "baseline_sec": r.get("baseline_sec"),
                    "interval_status": r.get("interval_status", "UNCALIBRATED"),
                    "pace_delta_sec": r.get("pace_delta_sec"), "baseline_status": r.get("baseline_status"),
                    "clean_air_status": r.get("clean_air_status"), "classification": r.get("classification"),
                    "neutralised": r.get("neutralisation_active"), "ref": f["finding_id"], "_f": f})
    out.sort(key=lambda x: x["lap"])
    return out


def _strip(rows: list[dict]) -> list[dict]:
    return [{k: v for k, v in r.items() if k != "_f"} for r in rows]


def _get_driver_state(s: EvidenceSnapshot, a: DriverInput) -> Partial:
    d = s.driver(a.driver) or {}
    keys = ("number", "name", "team", "position", "lap", "tyre", "stint", "tyreAge", "status", "positionMode")
    warnings = ["LIVE_STATE_IS_CURRENT_NOT_PINNED"] if s.as_of.pinned else []
    return Partial(data={k: d.get(k) for k in keys}, evidence_class=EvidenceClass.DIRECT_OBSERVATION, warnings=warnings,
                   refs=[ref_for_state(s.session_id, f"driver-{a.driver}", s.as_of.sequence, d, driver=a.driver)])


def _get_driver_lap_history(s: EvidenceSnapshot, a: LapHistoryInput) -> Partial:
    rows = pace_rows(s, a.driver, a.lap_from, a.lap_to)
    laps = {r["lap"] for r in rows}
    status, _ = sia_status(s, a.driver, laps or None, {"lap_time"})
    art = ArtifactSpec(artifact_id=f"laps-{a.driver}", kind="series", title=f"Lap times, driver {a.driver}",
                       columns=["lap", "lap_time_sec", "baseline_sec"],
                       rows=[[r["lap"], r["lap_time_sec"], r["baseline_sec"]] for r in rows][-30:])
    return Partial(data={"driver": a.driver, "items": _strip(rows)}, refs=[ref_for_finding(r["_f"]) for r in rows],
                   integrity_status=status, evidence_class=EvidenceClass.DIRECT_OBSERVATION if rows else EvidenceClass.UNAVAILABLE,
                   warnings=[] if rows else ["NO_LAP_FINDINGS"], artifacts=[art] if rows else [])


def _get_driver_stints(s: EvidenceSnapshot, a: DriverInput) -> Partial:
    deg = s.findings_of({"DEGRADATION_ANALYSIS"}, a.driver)
    pace = pace_rows(s, a.driver)
    items: list[dict] = []
    for f in deg:  # a compound change between consecutive A4 findings starts a new stint
        r = f.get("result") or {}
        if not items or items[-1]["compound"] != r.get("compound"):
            items.append({"stint_seq": len(items) + 1, "compound": r.get("compound"), "max_stint_age": r.get("stint_age"), "ref": f["finding_id"]})
        else:
            items[-1].update(max_stint_age=r.get("stint_age"), ref=f["finding_id"])
    d = s.driver(a.driver) or {}
    return Partial(
        data={"driver": a.driver, "current_stint": d.get("stint"), "current_compound": d.get("tyre"),
              "items": items, "laps_observed": len(pace)},
        refs=[ref_for_state(s.session_id, f"driver-{a.driver}", s.as_of.sequence, d, driver=a.driver)] + [ref_for_finding(f) for f in deg],
        evidence_class=EvidenceClass.DIRECT_OBSERVATION,
        warnings=[] if deg else ["NO_DEGRADATION_FINDINGS"],
    )


class CompareInput(ToolInput):
    driver_a: int = Field(ge=1, le=99)
    driver_b: int = Field(ge=1, le=99)
    last_n_laps: int = Field(default=5, ge=1, le=30)
    lap_from: int | None = Field(default=None, ge=1, le=200)
    lap_to: int | None = Field(default=None, ge=1, le=200)

    @model_validator(mode="after")
    def _distinct(self) -> "CompareInput":
        if self.driver_a == self.driver_b:
            raise ValueError("drivers must differ")
        if self.lap_from is not None and self.lap_to is not None and self.lap_to < self.lap_from:
            raise ValueError("lap_to must be >= lap_from")
        return self


def _get_compare_driver_pace(s: EvidenceSnapshot, a: CompareInput) -> Partial:
    """Mean green-flag lap time of both drivers over the SAME laps: the last N laps both completed under green
    (or every such lap inside lap_from..lap_to)."""
    green = {}
    for drv in (a.driver_a, a.driver_b):
        rows = {r["lap"]: r for r in pace_rows(s, drv, a.lap_from, a.lap_to) if r["lap_time_sec"] is not None and not r["neutralised"]}
        if not rows:
            raise ToolError("NO_DATA", f"no green-flag lap findings for driver {drv}")
        green[drv] = rows
    common = sorted(set(green[a.driver_a]) & set(green[a.driver_b]))
    if not common:
        raise ToolError("NO_DATA", f"drivers {a.driver_a} and {a.driver_b} have no green-flag lap in common")
    laps = common if a.lap_from is not None else common[-a.last_n_laps:]
    out, refs, statuses, warnings = {}, [], [], []
    for key, drv in (("a", a.driver_a), ("b", a.driver_b)):
        rows = [green[drv][lap] for lap in laps]
        times = [r["lap_time_sec"] for r in rows]
        calibrated = rows[-1]["interval_status"] == "CALIBRATED"
        out[key] = {"driver": drv, "mean_lap_time_sec": round(sum(times) / len(times), 3),
                    "last_pace_delta_sec": rows[-1]["pace_delta_sec"],
                    "interval_status": "CALIBRATED" if calibrated else "UNCALIBRATED"}
        if not calibrated:
            warnings.append(f"UNCALIBRATED_INTERVAL:driver_{drv}")
        refs += [ref_for_finding(r["_f"]) for r in rows]
        st, _ = sia_status(s, drv, set(laps), {"lap_time"})
        statuses.append(st)
    gap = round(out["a"]["mean_lap_time_sec"] - out["b"]["mean_lap_time_sec"], 3)
    from pulse.analyst.tools.spec import worst_state
    return Partial(data={**out, "laps": laps, "n_laps": len(laps), "first_lap": laps[0], "last_lap": laps[-1],
                         "mean_gap_sec": gap, "faster": a.driver_a if gap < 0 else a.driver_b if gap > 0 else None,
                         "method": "mean of recorded green-flag lap times over the laps both drivers completed"},
                   refs=refs, integrity_status=worst_state(statuses), evidence_class=EvidenceClass.DETERMINISTIC_CALCULATION,
                   warnings=warnings)


def _get_driver_telemetry(s: EvidenceSnapshot, a: DriverInput) -> Partial:
    d = s.driver(a.driver) or {}
    tel = d.get("telemetry") or {}
    data = {k: (tel.get(k) or {}).get("value") for k in ("speed", "throttle", "brake", "gear", "rpm", "drs")}
    return Partial(data={"driver": a.driver, "latest": data}, evidence_class=EvidenceClass.DIRECT_OBSERVATION,
                   refs=[ref_for_state(s.session_id, f"driver-{a.driver}", s.as_of.sequence, d, driver=a.driver)],
                   warnings=["LATEST_SAMPLE_ONLY_NO_HISTORY"] + (["LIVE_STATE_IS_CURRENT_NOT_PINNED"] if s.as_of.pinned else []))


TOOLS = [
    ToolSpec("get_driver_state", "Position, lap, tyre and status of one driver", DriverInput, _get_driver_state, EvidenceClass.DIRECT_OBSERVATION),
    ToolSpec("get_driver_lap_history", "Recorded lap times, baseline and pace delta per lap", LapHistoryInput, _get_driver_lap_history, EvidenceClass.DIRECT_OBSERVATION),
    ToolSpec("get_driver_stints", "Stints and compounds observed for one driver", DriverInput, _get_driver_stints, EvidenceClass.DIRECT_OBSERVATION),
    ToolSpec("compare_driver_pace", "Compare two drivers' recent green-flag pace with interval status", CompareInput, _get_compare_driver_pace, EvidenceClass.DETERMINISTIC_CALCULATION),
    ToolSpec("get_driver_telemetry", "Latest telemetry sample (no history available)", DriverInput, _get_driver_telemetry, EvidenceClass.DIRECT_OBSERVATION),
]
