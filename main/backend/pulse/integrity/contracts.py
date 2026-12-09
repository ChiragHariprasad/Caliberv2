"""Default F1 Decision Evidence Contracts for PULSE.

Each contract dict conforms to the SIA Core v3 ``parse_contract()`` schema:
  - contract_id, version, epoch, decision_type
  - decision_scope: {scope_class}
  - formula: str (AST text)
  - roles: {name: {kind, scope_class, time_class_required, agreement, freshness, slot, corroboration, ...}}
  - constraints: [{id, kind, operands, tolerance, ...}]
  - fault_model: {diagnosis_budget, resilience_requirement, report_k}
  - simultaneity_window_s

Public API
----------
get_default_contracts()       -> list[dict]   all contracts
load_contracts_for_session()  -> list[dict]   filtered by session type
get_contract_by_id()          -> dict | None  single contract lookup
"""
from __future__ import annotations

from typing import Any, Callable

# FRESHNESS note (Phase 3, reports/engineering_transformation/FUSION_AND_SIA_FINAL.md): every evidence role here
# is a one-shot record of its own decision scope (one lap time per driver-lap, one reading per slot). A record
# does not decay; its timeliness is governed by the slot deadline/lateness (absent -> DEGRADED, late ->
# LATE_EVIDENCE_ADMITTED). With hard_age < (slot cutoff - observation), freshness turned every finalised
# decision DEGRADED regardless of evidence quality, so no freshness ages are declared.

SINGLE_ORIGIN_CAPTURE = "SINGLE_ORIGIN_CAPTURE"
MULTI_ORIGIN = "MULTI_ORIGIN"

_VERSION = "1.0.0"
_EPOCH = 1
_WINDOW_S = 2.0


def _lap_time_contract() -> dict[str, Any]:
    """DRIVER_LAP: validates lap timing with multi-source corroboration."""
    return {
        "contract_id": "lap_time",
        "version": _VERSION,
        "epoch": _EPOCH,
        "decision_type": "lap_time_validation",
        "decision_scope": {"scope_class": "DRIVER_LAP"},
        "formula": "AND(lap_record, lap_start, session_t0)",
        "simultaneity_window_s": _WINDOW_S,
        "roles": {
            "lap_record": {
                "kind": "evidence",
                "scope_class": "DRIVER_LAP",
                "time_class_required": "ABSOLUTE_UTC",
                "admissible_source_origins": [
                    "PITWALL",
                    "TRACINGINSIGHTS",
                    "OPENF1",
                    "CAR_SENSOR",
                    "GPS",
                    "FIA_OFFICIAL",
                    "FASTF1_RESEARCH",
                    "JOLPICA_OPEN",
                    "LAB_ARCHIVE",
                    "SYNTHETIC_SIM",
                ],
                "agreement": {"metric": "abs_diff", "unit": "s", "tolerance": 0.15},
                # CH-30/S-4: a completed lap time is a one-off record, not a stream sample; it does not
                # go stale. A 30 s freshness limit made every finalized lap decision DEGRADED.
                "freshness": {},
                "slot": {"deadline_s": 15, "allowed_lateness_s": 60},
                "corroboration": {"mode": "INFORMATIONAL", "min_source_depth": 0, "min_processing_depth": 0},
            },
            "lap_start": {
                "kind": "reference",
                "scope_class": "DRIVER_LAP",
                "time_class_required": "SESSION_ELAPSED",
                "fact_type": "lap_start",
                "agreement": {"metric": "discrete_equality"},
                "freshness": {},
                "slot": {"deadline_s": 20, "allowed_lateness_s": 60},
                "corroboration": {"mode": "INFORMATIONAL"},
            },
            "session_t0": {
                "kind": "reference",
                "scope_class": "SESSION",
                "time_class_required": "ABSOLUTE_UTC",
                "fact_type": "session_t0",
                "agreement": {"metric": "discrete_equality"},
                "freshness": {},
                "slot": {"deadline_s": 30, "allowed_lateness_s": 120},
                "corroboration": {"mode": "INFORMATIONAL"},
            },
        },
        "constraints": [
            {"id": "lap_time_bounds", "kind": "bounds", "operands": ["lap_record"], "lo": 1.0, "hi": 300.0},
        ],
        "fault_model": {"diagnosis_budget": 1, "resilience_requirement": 0, "report_k": 1},
        "limitations": ["SINGLE_SOURCE_FEED_CAPABLE: corroboration informational unless multi-origin telemetry is attached"],
    }


def _pit_speed_contract() -> dict[str, Any]:
    """SECTOR: validates pit lane speed with cross-check against vehicle telemetry."""
    return {
        "contract_id": "pit_speed",
        "version": _VERSION,
        "epoch": _EPOCH,
        "decision_type": "pit_speed_validation",
        "decision_scope": {"scope_class": "SECTOR"},
        "formula": "AND(timing_speed, vehicle_speed, configured_distance, track_geometry, calibration_bias)",
        "simultaneity_window_s": _WINDOW_S,
        "roles": {
            "timing_speed": {
                "kind": "evidence",
                "scope_class": "SECTOR",
                "time_class_required": "ABSOLUTE_UTC",
                "admissible_source_origins": [
                    "PITWALL",
                    "TRACINGINSIGHTS",
                    "OPENF1",
                    "FIA_OFFICIAL",
                    "FASTF1_RESEARCH",
                    "JOLPICA_OPEN",
                    "LAB_ARCHIVE",
                    "SYNTHETIC_SIM",
                ],
                "agreement": {"metric": "abs_diff", "unit": "kph", "tolerance": 0.5},
                "freshness": {},  # one-shot record: see FRESHNESS note
                "slot": {"deadline_s": 10, "allowed_lateness_s": 30},
                "corroboration": {"mode": "MANDATORY", "min_source_depth": 1, "min_processing_depth": 0},
            },
            "vehicle_speed": {
                "kind": "evidence",
                "scope_class": "SECTOR",
                "time_class_required": "ABSOLUTE_UTC",
                "admissible_source_origins": ["CAR_SENSOR", "SYNTHETIC_SIM", "CALIBRE_SIM"],
                "agreement": {"metric": "abs_diff", "unit": "kph", "tolerance": 0.5},
                "freshness": {},  # one-shot record: see FRESHNESS note
                "slot": {"deadline_s": 10, "allowed_lateness_s": 30},
                "corroboration": {"mode": "MANDATORY", "min_source_depth": 1, "min_processing_depth": 0},
            },
            "configured_distance": {
                "kind": "evidence",
                "scope_class": "SECTOR",
                "time_class_required": "ABSOLUTE_UTC",
                "admissible_source_origins": ["TIMING_CONFIG", "SYNTHETIC_SIM"],
                "agreement": {"metric": "discrete_equality", "unit": "cm"},
                "freshness": {},
                "slot": {"deadline_s": 60, "allowed_lateness_s": 120},
                "corroboration": {"mode": "INFORMATIONAL"},
            },
            "track_geometry": {
                "kind": "reference",
                "scope_class": "SESSION",
                "time_class_required": "ABSOLUTE_UTC",
                "fact_type": "track_geometry",
                "agreement": {"metric": "discrete_equality", "unit": "cm"},
                "freshness": {},
                "slot": {"deadline_s": 60, "allowed_lateness_s": 120},
                "corroboration": {"mode": "INFORMATIONAL"},
            },
            "calibration_bias": {
                "kind": "reference",
                "scope_class": "SESSION",
                "time_class_required": "ABSOLUTE_UTC",
                "fact_type": "calibration_bias",
                "agreement": {"metric": "abs_diff", "unit": "ratio", "tolerance": 0.01},
                "freshness": {},
                "slot": {"deadline_s": 60, "allowed_lateness_s": 120},
                "corroboration": {"mode": "INFORMATIONAL"},
            },
        },
        "constraints": [
            {"id": "speed_ratio", "kind": "ratio", "operands": ["timing_speed", "vehicle_speed"], "tolerance": 0.03},
            {"id": "distance_check", "kind": "abs_diff", "operands": ["configured_distance", "track_geometry"], "tolerance": 10.0},
            {"id": "pit_speed_bounds", "kind": "bounds", "operands": ["timing_speed"], "lo": 0.0, "hi": 80.5, "uncertainty": 0.15},
        ],
        "fault_model": {"diagnosis_budget": 1, "resilience_requirement": 1, "report_k": 1},
        "limitations": ["MULTI_ORIGIN_CROSS_CHECK: requires distinct PITWALL and CAR_SENSOR origins for k>=1 resilience"],
    }


def _sector_time_contract() -> dict[str, Any]:
    """SECTOR: validates sector timing data."""
    return {
        "contract_id": "sector_time",
        "version": _VERSION,
        "epoch": _EPOCH,
        "decision_type": "sector_time_validation",
        "decision_scope": {"scope_class": "SECTOR"},
        "formula": "sector_record",
        "simultaneity_window_s": _WINDOW_S,
        "roles": {
            "sector_record": {
                "kind": "evidence",
                "scope_class": "SECTOR",
                "time_class_required": "ABSOLUTE_UTC",
                "admissible_source_origins": [
                    "PITWALL",
                    "TRACINGINSIGHTS",
                    "OPENF1",
                    "CAR_SENSOR",
                    "FIA_OFFICIAL",
                    "FASTF1_RESEARCH",
                    "JOLPICA_OPEN",
                    "LAB_ARCHIVE",
                    "SYNTHETIC_SIM",
                ],
                "agreement": {"metric": "abs_diff", "unit": "s", "tolerance": 0.1},
                "freshness": {},  # one-shot record: see FRESHNESS note
                "slot": {"deadline_s": 15, "allowed_lateness_s": 45},
                "corroboration": {"mode": "INFORMATIONAL"},
            },
        },
        "constraints": [
            {"id": "sector_time_bounds", "kind": "bounds", "operands": ["sector_record"], "lo": 0.5, "hi": 120.0},
        ],
        "fault_model": {"diagnosis_budget": 0, "resilience_requirement": 0, "report_k": 1},
        "limitations": ["SINGLE_SOURCE_ASSURANCE_LIMIT: sector timing is single-feed when FOM optical backup is absent"],
    }


def _driver_position_contract() -> dict[str, Any]:
    """DRIVER_LAP: validates driver position reports."""
    return {
        "contract_id": "driver_position",
        "version": _VERSION,
        "epoch": _EPOCH,
        "decision_type": "position_validation",
        "decision_scope": {"scope_class": "DRIVER_LAP"},
        "formula": "position_report",
        "simultaneity_window_s": _WINDOW_S,
        "roles": {
            "position_report": {
                "kind": "evidence",
                "scope_class": "DRIVER_LAP",
                "time_class_required": "ABSOLUTE_UTC",
                "admissible_source_origins": [
                    "PITWALL",
                    "TRACINGINSIGHTS",
                    "OPENF1",
                    "FIA_OFFICIAL",
                    "FASTF1_RESEARCH",
                    "JOLPICA_OPEN",
                    "LAB_ARCHIVE",
                    "SYNTHETIC_SIM",
                ],
                "agreement": {"metric": "discrete_equality", "unit": "enum"},
                # CH-30/S-3: judged once per driver-lap from the end-of-lap position (a record, no ageing),
                # not per 1 Hz POSITION_UPDATE sample.
                "freshness": {},
                "slot": {"deadline_s": 20, "allowed_lateness_s": 60},
                "corroboration": {"mode": "INFORMATIONAL"},
            },
        },
        "constraints": [],
        "fault_model": {"diagnosis_budget": 0, "resilience_requirement": 0, "report_k": 1},
        "limitations": ["SINGLE_SOURCE_ASSURANCE_LIMIT: position report depends on single upstream timing feed"],
    }


def _weather_contract() -> dict[str, Any]:
    """SESSION: validates weather observation data."""
    return {
        "contract_id": "weather_observation",
        "version": _VERSION,
        "epoch": _EPOCH,
        "decision_type": "weather_validation",
        "decision_scope": {"scope_class": "SESSION"},
        "formula": "weather_reading",
        "simultaneity_window_s": 5.0,
        "roles": {
            "weather_reading": {
                "kind": "evidence",
                "scope_class": "SESSION",
                "time_class_required": "ABSOLUTE_UTC",
                "admissible_source_origins": [
                    "WEATHER_SERVICE",
                    "OPENF1",
                    "PITWALL",
                    "FIA_OFFICIAL",
                    "FASTF1_RESEARCH",
                    "JOLPICA_OPEN",
                    "LAB_ARCHIVE",
                    "SYNTHETIC_SIM",
                ],
                "agreement": {"metric": "abs_diff", "unit": "celsius", "tolerance": 1.0},
                "freshness": {},  # one-shot record: see FRESHNESS note
                "slot": {"deadline_s": 30, "allowed_lateness_s": 120},
                "corroboration": {"mode": "INFORMATIONAL"},
            },
        },
        "constraints": [],
        "fault_model": {"diagnosis_budget": 0, "resilience_requirement": 0, "report_k": 1},
        "limitations": ["SINGLE_SOURCE_ASSURANCE_LIMIT: circuit weather telemetry lacks redundant station checks"],
    }


def _stream_completeness_contract() -> dict[str, Any]:
    """DRIVER_LAP: the consumer found events missing from a driver's stream (D7: at-most-once delivery).

    Evidence comes only from the pipeline's own sequence-gap detector; any missing event violates
    the bound, so the driver's data for that lap is DEGRADED instead of silently thinner.
    """
    return {
        "contract_id": "stream_completeness",
        "version": _VERSION,
        "epoch": _EPOCH,
        "decision_type": "stream_completeness_validation",
        "decision_scope": {"scope_class": "DRIVER_LAP"},
        "formula": "missing_events",
        "simultaneity_window_s": _WINDOW_S,
        "roles": {
            "missing_events": {
                "kind": "evidence",
                "scope_class": "DRIVER_LAP",
                "time_class_required": "ABSOLUTE_UTC",
                "admissible_source_origins": ["PULSE_PIPELINE"],
                "agreement": {"metric": "abs_diff", "unit": "count", "tolerance": 0.0},
                "freshness": {},
                "slot": {"deadline_s": 15, "allowed_lateness_s": 60},
                "corroboration": {"mode": "INFORMATIONAL"},
            },
        },
        "constraints": [
            {"id": "no_missing_events", "kind": "bounds", "operands": ["missing_events"], "lo": 0.0, "hi": 0.0},
        ],
        "fault_model": {"diagnosis_budget": 0, "resilience_requirement": 0, "report_k": 1},
        "limitations": ["AT_MOST_ONCE_DELIVERY: lost events are detected from per-driver sequence numbers, not recovered"],
    }


# ---------------------------------------------------------------------------
# Registry
# ---------------------------------------------------------------------------
_ALL_CONTRACTS: dict[str, Callable[[], dict[str, Any]]] = {
    "lap_time": _lap_time_contract,
    "pit_speed": _pit_speed_contract,
    "sector_time": _sector_time_contract,
    "driver_position": _driver_position_contract,
    "weather_observation": _weather_contract,
    "stream_completeness": _stream_completeness_contract,
}

_SESSION_CONTRACTS: dict[str, list[str]] = {
    "RACE": ["lap_time", "pit_speed", "sector_time", "driver_position", "weather_observation", "stream_completeness"],
    "QUALIFYING": ["lap_time", "sector_time", "driver_position", "weather_observation"],
    "SPRINT": ["lap_time", "pit_speed", "sector_time", "driver_position", "weather_observation", "stream_completeness"],
    "PRACTICE": ["lap_time", "sector_time", "weather_observation"],
    "FP1": ["lap_time", "sector_time", "weather_observation"],
    "FP2": ["lap_time", "sector_time", "weather_observation"],
    "FP3": ["lap_time", "sector_time", "weather_observation"],
}


def get_default_contracts() -> list[dict[str, Any]]:
    """Return all default contracts as raw dicts for ``parse_contract()``."""
    return [fn() for fn in _ALL_CONTRACTS.values()]


def apply_evaluation_profile(contract: dict[str, Any], profile: str) -> dict[str, Any]:
    """SINGLE_ORIGIN_CAPTURE: identical quantitative checks; independence is reported as not established
    (limitation) instead of failed, because one origin cannot demonstrate it. MULTI_ORIGIN keeps full strictness."""
    if profile != SINGLE_ORIGIN_CAPTURE:
        return contract
    demands = any(
        (r.get("corroboration") or {}).get("mode") == "MANDATORY" for r in contract["roles"].values()
    ) or contract["fault_model"].get("resilience_requirement", 0) > 0
    if not demands:
        return contract
    for role in contract["roles"].values():
        if (role.get("corroboration") or {}).get("mode") == "MANDATORY":
            role["corroboration"] = {"mode": "INFORMATIONAL", "min_source_depth": 0, "min_processing_depth": 0}
    contract["fault_model"] = {**contract["fault_model"], "resilience_requirement": 0}
    contract["limitations"] = [*contract.get("limitations", []),
                               "INDEPENDENCE_NOT_ESTABLISHED: SINGLE_ORIGIN_CAPTURE profile; corroboration and resilience cannot be demonstrated"]
    return contract


def evaluation_profile_for_origins(declared_source_origins: list[str] | None) -> str:
    """Profile comes from the declared source registry, never from observed data quality. Undeclared => strict."""
    if declared_source_origins is None:
        return MULTI_ORIGIN
    return MULTI_ORIGIN if len(set(declared_source_origins)) >= 2 else SINGLE_ORIGIN_CAPTURE


def load_contracts_for_session(session_type: str = "RACE", profile: str = MULTI_ORIGIN) -> list[dict[str, Any]]:
    """Return contracts applicable to the given session type under an evaluation profile."""
    key = session_type.upper()
    ids = _SESSION_CONTRACTS.get(key, _SESSION_CONTRACTS["RACE"])
    return [apply_evaluation_profile(_ALL_CONTRACTS[cid](), profile) for cid in ids if cid in _ALL_CONTRACTS]


def get_contract_by_id(contract_id: str) -> dict[str, Any] | None:
    """Return a single contract dict by its ID, or None."""
    fn = _ALL_CONTRACTS.get(contract_id)
    return fn() if fn else None
