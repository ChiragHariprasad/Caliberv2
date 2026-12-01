"""Typed result schema per finding type (CH-20).

`Finding.result` stays a dict on the wire (Kafka/JSON), but every agent's output is validated
against the model for its `finding_type` when it is emitted, and fusion reads typed fields
through `typed_result()` instead of dict keys. Unknown extra keys are kept (explanations,
scenarios, provenance), but a known key with the wrong type is a contract violation.
"""
from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict


class FindingResult(BaseModel):
    """Fields any finding may carry; fusion reads these on every type."""
    model_config = ConfigDict(extra="allow", frozen=True)

    driver_number: int | None = None
    lap_number: int | None = None
    model_lineage: str | None = None
    # Data-quality flags an agent can raise on its own finding.
    missing_telemetry: bool | None = None
    completeness: str | None = None
    contradicts: bool | None = None
    unit_validation_failed: bool | None = None
    conflicting_evidence: bool | None = None
    independently_corroborated: bool | None = None
    calibration_status: str | None = None
    sample_count: int | None = None


class PaceDeviationResult(FindingResult):
    lap_time_sec: float | None = None
    baseline_sec: float | None = None
    baseline_uncertainty_sec: float | None = None
    baseline_status: str | None = None
    baseline_sample_count: int | None = None
    pace_delta_sec: float | None = None  # lap - baseline: > 0 is slower
    pace_z_score: float | None = None
    classification: str | None = None
    clean_air: bool | None = None
    clean_air_status: str | None = None
    interval_to_ahead_sec: float | None = None
    neutralisation_active: bool | None = None


class DegradationAnalysisResult(FindingResult):
    compound: str | None = None
    stint_age: int | None = None
    slope_sec_per_lap: float | None = None
    slope_se_sec_per_lap: float | None = None
    sample_laps: int | None = None


class PitWindowOpportunityResult(FindingResult):
    neutralisation_mode: str | None = None
    net_time_saving_sec: float | None = None
    uncertainty_sec: float | None = None
    stint_age_current: int | None = None
    current_compound: str | None = None
    target_compound: str | None = None
    reentry_window: str | None = None
    projected_reentry_pos: int | None = None
    current_position: int | None = None
    positions_lost_if_pit: int | None = None
    gap_ahead_sec: float | None = None
    gap_behind_sec: float | None = None
    degradation_estimate: dict[str, Any] | None = None
    stint_plan: dict[str, Any] | None = None
    listed_by_race_control: bool | None = None
    explanation: str | None = None


class DriverEventExposureResult(FindingResult):
    exposure_level: str | None = None
    pit_window_status: str | None = None
    event_type: str | None = None


class IntegrityAssessmentResult(FindingResult):
    integrity_state: str | None = None
    verdict: str | None = None
    status: str | None = None
    finalized: bool | None = None
    finality_status: str | None = None
    decision_instance_id: str | None = None
    contract_id: str | None = None
    primary_witness: str | None = None
    reason: str | None = None
    diagnosis: str | None = None
    witness_count: int | None = None

    @property
    def verdict_label(self) -> str:
        return str(self.integrity_state or self.verdict or self.status or "UNKNOWN").upper()


class RaceEventLifecycleResult(FindingResult):
    event_type: str | None = None
    lifecycle: str | None = None
    scope: str | None = None


class DriverRetirementResult(FindingResult):
    status: str | None = None
    reason: str | None = None  # "UNKNOWN" when the source gives none (P-5)


class WeatherResult(FindingResult):
    rain_risk_percent: float | None = None


RESULT_MODELS: dict[str, type[FindingResult]] = {
    "PACE_DEVIATION": PaceDeviationResult,
    "VEHICLE_ANOMALY": PaceDeviationResult,
    "DEGRADATION_ANALYSIS": DegradationAnalysisResult,
    "PIT_WINDOW_OPPORTUNITY": PitWindowOpportunityResult,
    "DRIVER_EVENT_EXPOSURE": DriverEventExposureResult,
    "INTEGRITY_ASSESSMENT": IntegrityAssessmentResult,
    "INTEGRITY_VERDICT": IntegrityAssessmentResult,
    "INTEGRITY_ALERT": IntegrityAssessmentResult,
    "SIA_VERDICT": IntegrityAssessmentResult,
    "RACE_EVENT_LIFECYCLE": RaceEventLifecycleResult,
    "STEWARD_ACTION": RaceEventLifecycleResult,
    "INCIDENT_TRACK_HAZARD": RaceEventLifecycleResult,
    "DRIVER_RETIREMENT": DriverRetirementResult,
    "WEATHER_STATE": WeatherResult,
    "WEATHER_TRANSITION": WeatherResult,
    "TRACK_CONDITION_STATE": WeatherResult,
}


def typed_result(finding: Any) -> FindingResult:
    """Validate `finding.result` against its type's model. Raises pydantic.ValidationError if malformed."""
    model = RESULT_MODELS.get(finding.finding_type, FindingResult)
    return model.model_validate(finding.result or {})
