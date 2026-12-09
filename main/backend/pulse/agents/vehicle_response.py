from __future__ import annotations

import logging
import time
from typing import Any
from uuid import uuid4

from pulse.agents.base import BaseAgent
from pulse.analytics.pace_tyre_model import LINEAGE, PaceTyreModel, parse_seconds
from pulse.contracts import (
    CleanAirStatus,
    Completeness,
    EventEnvelope,
    Finding,
    FindingStatus,
    Interpretation,
    Subject,
)
from pulse.topics import AGENT_TOPICS

logger = logging.getLogger("pulse.agents.vehicle_response")


class VehicleResponseAgent(BaseAgent):
    """
    Agent 03: Vehicle-Response & Clean-Air Pace Intelligence (Scientific v2).

    Replaces hardcoded 76.0s pace baselines and invented intervals with:
    - Causal per-stint rolling clean-air baseline estimation + conformal/MAD 95% PIs.
    - Fuel-burn and persistent weather/evolution shift compensation.
    - Cross-checked stint degradation context so pace anomalies separate traffic,
      genuine thermal degradation, and neutralised/outlier laps honestly.
    """

    def __init__(self, bus: Any = None, model: PaceTyreModel | None = None) -> None:
        super().__init__(
            agent_id="agent-03-vehicle-response",
            name="Vehicle-Response Intelligence",
            output_topic=AGENT_TOPICS["vehicle_response"],
            bus=bus,
            model_version="2.0.0",
        )
        # Shared with the tyre-strategy agent (CH-10); each lap is observed once.
        self.model = model or PaceTyreModel()
        self.pace_estimator = self.model.pace
        self.deg_model = self.model.deg
        # Live dynamically populated baseline cache (never pre-seeded with constants)
        self.driver_baselines: dict[int, float] = {}
        self.driver_stint_laps: dict[int, int] = {}
        self._driver_last_classification: dict[int, str] = {}
        self._driver_last_interval_status: dict[int, str] = {}
        self._driver_event_count: dict[int, int] = {}

    def reset(self) -> None:
        super().reset()
        self.model.reset()
        self.driver_baselines.clear()
        self.driver_stint_laps.clear()
        self._driver_last_classification.clear()
        self._driver_last_interval_status.clear()
        self._driver_event_count.clear()

    async def on_event(self, topic: str, key: str, event: EventEnvelope) -> None:
        t0 = time.perf_counter_ns()
        et = event.event_type.upper()
        payload = event.payload or {}
        session_id = event.session.session_id
        run_id = event.run.run_id
        dn = event.subject.driver_number if event.subject else None

        relevant = et in {
            "SESSION_STARTED",
            "VSC_DEPLOYED",
            "SC_DEPLOYED",
            "SAFETY_CAR_DEPLOYED",
            "RED_FLAG",
            "VSC_ENDED",
            "SC_ENDED",
            "SAFETY_CAR_ENDED",
            "GREEN_FLAG",
            "GREEN_FLAG_RESUMED",
            "TRACK_STATUS_GREEN",
            "LAP_COMPLETED",
            "CAR_TELEMETRY",
        }
        self.record_input(event.event_id, eligible=relevant, filtered=not relevant, run_id=run_id)
        if not relevant:
            self.record_outcome("FILTERED", (time.perf_counter_ns() - t0) / 1_000_000.0)
            return

        try:
            if event.quality.completeness == Completeness.MISSING:
                self.record_outcome("INSUFFICIENT_DATA", (time.perf_counter_ns() - t0) / 1_000_000.0)
                return

            if et == "SESSION_STARTED":
                self.model.set_total_laps(session_id, payload.get("total_laps"))
                self.record_outcome("NO_FINDING", (time.perf_counter_ns() - t0) / 1_000_000.0, reason="SESSION_METADATA")
                return

            if et in {"VSC_DEPLOYED", "SC_DEPLOYED", "SAFETY_CAR_DEPLOYED", "RED_FLAG"}:
                self.model.set_neutralisation(session_id, "VSC" if "VSC" in et else ("RED" if et == "RED_FLAG" else "SC"))
                self.record_outcome("NO_FINDING", (time.perf_counter_ns() - t0) / 1_000_000.0, reason="NEUTRALISATION_STATE_UPDATE")
                return
            if et in {"VSC_ENDED", "SC_ENDED", "SAFETY_CAR_ENDED", "GREEN_FLAG", "GREEN_FLAG_RESUMED", "TRACK_STATUS_GREEN"}:
                self.model.set_neutralisation(session_id, None)
                self.record_outcome("NO_FINDING", (time.perf_counter_ns() - t0) / 1_000_000.0, reason="NEUTRALISATION_STATE_UPDATE")
                return

            if dn is None:
                self.record_outcome("INSUFFICIENT_DATA", (time.perf_counter_ns() - t0) / 1_000_000.0, reason="NO_DRIVER_SUBJECT")
                return

            if et == "CAR_TELEMETRY":
                # Telemetry carries no completed lap; only its interval is remembered for the next lap.
                if parse_seconds(payload.get("interval") or payload.get("interval_sec")) is not None:
                    self.model.observe_interval(session_id, dn, payload)
                self.record_outcome("NO_FINDING", (time.perf_counter_ns() - t0) / 1_000_000.0, reason="TELEMETRY_CONTEXT_UPDATE")
                return

            lap = self.model.observe_lap(session_id, dn, payload, race_state=event.race_state)
            if lap is None or lap.lap_sec is None:
                self.record_outcome("INSUFFICIENT_DATA", (time.perf_counter_ns() - t0) / 1_000_000.0, reason="MISSING_LAP_TIME")
                return
            if lap.tyre_age is not None:
                self.driver_stint_laps[dn] = lap.tyre_age
            pred = lap.prediction
            if pred.baseline_sec is not None:
                self.driver_baselines[dn] = pred.baseline_sec
            lap_seconds, lap_num = lap.lap_sec, lap.lap_number
            clean_air_status, clean_air = lap.clean_air_status, lap.clean_air
            observed_interval, tyre_age, deg_est = lap.interval_sec, lap.tyre_age, lap.degradation_before
            neutralised = lap.neutralised

            pace_delta: float | None = None
            z_score: float | None = None
            is_slow_outlier = False
            if pred.baseline_sec is not None:
                pace_delta = round(lap_seconds - pred.baseline_sec, 3)
                unc = max(pred.uncertainty_sec if pred.uncertainty_sec is not None else 0.45, 0.25)
                z_score = round(pace_delta / unc, 2)
                is_slow_outlier = pace_delta > max(0.35, 1.5 * unc)

            if clean_air is False and (pace_delta is None or pace_delta > 0.20):
                classification = "DIRTY_AIR_IMPEDED"
                reason = "TRAFFIC_CONGESTION_PACE_LOSS"
                interpretation = Interpretation.INFERRED
            elif is_slow_outlier and not neutralised and (
                (tyre_age or 0) >= 10 or (deg_est.slope_sec_per_lap > 0.03 and deg_est.calibration_status != "PRIOR_UNMEASURED")
            ):
                classification = "TYRE_THERMAL_DEGRADATION"
                reason = "EXCEEDED_THERMAL_DEG_WINDOW"
                interpretation = Interpretation.DERIVED
            elif is_slow_outlier and not neutralised:
                classification = "PACE_OUTLIER_SLOW"
                reason = "STATISTICAL_PACE_DEVIATION"
                interpretation = Interpretation.DERIVED
            elif pred.status == "INITIALIZING":
                classification = "BASELINE_INITIALIZING"
                reason = "INSUFFICIENT_CLEAN_HISTORY"
                interpretation = Interpretation.OBSERVED
            else:
                classification = "NOMINAL_PACING"
                reason = "NOMINAL_AERO_STABILITY"
                interpretation = Interpretation.OBSERVED

            prev_class = self._driver_last_classification.get(dn)
            prev_interval_status = self._driver_last_interval_status.get(dn)
            evt_cnt = self._driver_event_count.get(dn, 0) + 1
            self._driver_event_count[dn] = evt_cnt

            if classification != prev_class or pred.interval_status != prev_interval_status or evt_cnt == 1 or evt_cnt % 15 == 0:
                self._driver_last_classification[dn] = classification
                self._driver_last_interval_status[dn] = pred.interval_status
                can_confirm = (
                    pred.baseline_sec is not None
                    and pred.status == "STINT_ROLLING_CALIBRATED"
                    and clean_air_status != CleanAirStatus.CLEAN_AIR_UNKNOWN
                    and pred.sample_count >= 5
                )
                vr_status = (
                    FindingStatus.OBSERVED
                    if (interpretation == Interpretation.OBSERVED and clean_air_status != CleanAirStatus.CLEAN_AIR_UNKNOWN)
                    else (FindingStatus.CONFIRMED if can_confirm else FindingStatus.PROVISIONAL)
                )
                finding = Finding(
                    finding_id=f"f-vr-{uuid4().hex[:8]}",
                    agent_id=self.agent_id,
                    finding_type="PACE_DEVIATION",
                    session_id=session_id,
                    run_id=run_id,
                    subject=Subject(driver_number=dn),
                    trigger_event_id=event.event_id,
                    as_of_event_time=event.time.event_time_utc,
                    model_version=self.model_version,
                    assessment_status=vr_status,
                    interpretation=interpretation,
                    uncertainty={
                        "baseline_status": pred.status,
                        "interval_status": pred.interval_status,
                        "clean_air_status": clean_air_status.value,
                        "ci95_low_sec": pred.ci95_low_sec,
                        "ci95_high_sec": pred.ci95_high_sec,
                        "uncertainty_sec": pred.uncertainty_sec,
                        "sample_count": pred.sample_count,
                    },
                    result={
                        "driver_number": dn,
                        "lap_number": lap_num,
                        "lap_time_sec": round(lap_seconds, 3),
                        "baseline_sec": pred.baseline_sec,
                        "baseline_ci95_low_sec": pred.ci95_low_sec,
                        "baseline_ci95_high_sec": pred.ci95_high_sec,
                        "baseline_uncertainty_sec": pred.uncertainty_sec,
                        "baseline_status": pred.status,
                        "interval_status": pred.interval_status,
                        "baseline_sample_count": pred.sample_count,
                        "fuel_burn_sec_per_lap": pred.fuel_burn_sec_per_lap,
                        "pace_delta_sec": pace_delta,
                        "pace_z_score": z_score,
                        "classification": classification,
                        "clean_air": clean_air,
                        "clean_air_status": clean_air_status.value,
                        "interval_to_ahead_sec": observed_interval,
                        "stint_laps_observed": self.driver_stint_laps.get(dn),
                        "neutralisation_active": neutralised,
                        "source_provenance": event.source.provider,
                        "model_lineage": LINEAGE,
                    },
                    reason_codes=[reason],
                    evidence_refs=[event.event_id],
                )
                await self.emit_finding(finding)
                self.record_outcome("FINDING_EMITTED", (time.perf_counter_ns() - t0) / 1_000_000.0)
            else:
                self.record_outcome("NO_FINDING", (time.perf_counter_ns() - t0) / 1_000_000.0)

        except Exception as e:
            logger.error("VehicleResponseAgent error: %s", e, exc_info=True)
            self.record_outcome("FAILED", (time.perf_counter_ns() - t0) / 1_000_000.0)
