from __future__ import annotations

import json
import logging
import time
from collections.abc import Sequence
from typing import Any
from uuid import NAMESPACE_URL, uuid4, uuid5

from pulse.agents.base import BaseAgent
from pulse.analytics.pace_and_tyre import PitWindowStrategySimulator, normalize_compound
from pulse.analytics.pace_tyre_model import LINEAGE, PaceTyreModel
from pulse.circuits.pit_loss import pit_loss_prior
from pulse.contracts import (
    Completeness,
    EventEnvelope,
    Finding,
    FindingStatus,
    Interpretation,
    Subject,
)
from pulse.sessions.registry import get_session_by_id
from pulse.topics import AGENT_TOPICS

logger = logging.getLogger("pulse.agents.tyre_strategy")


class TyreStrategyAgent(BaseAgent):
    """
    Agent 04: Tyre Degradation & Strategic Pit-Window Intelligence (Scientific v2).

    Replaces fabricated +0.12/+0.08/+0.04 slopes and hardcoded age-23 driver stints with:
    - Fuel-burn compensated causal stint regression + hierarchical empirical-Bayes pooling.
    - Live session pit-loss learning from observed pit-in / pit-out transitions.
    - Field-gap re-entry rank projection & explicit calibration/uncertainty metadata.
    """

    def __init__(self, bus: Any = None, model: PaceTyreModel | None = None) -> None:
        super().__init__(
            agent_id="agent-04-tyre-strategy",
            name="Tyre Strategy & Degradation",
            output_topic=AGENT_TOPICS["tyre_strategy"],
            bus=bus,
            model_version="2.0.0",
        )
        # Shared with the vehicle-response agent (CH-10); each lap is observed once.
        self.model = model or PaceTyreModel()
        self.deg_model = self.model.deg
        self.pace_tracker = self.model.pace
        self.pit_sim = PitWindowStrategySimulator()
        # Dynamically populated observed driver stint summary (never pre-seeded)
        self.driver_stints: dict[int, dict[str, Any]] = {}
        self.session_current_lap: dict[str, int] = {}
        self._last_deg_emit_count: dict[tuple[str, int], int] = {}
        self._retired: set[tuple[str, int]] = set()
        self._pending_stops: dict[tuple[str, int], int] = {}  # (session, driver) -> in-lap awaiting field reference

    def reset(self) -> None:
        super().reset()
        self.model.reset()
        self.pit_sim.reset()
        self.driver_stints.clear()
        self.session_current_lap.clear()
        self._last_deg_emit_count.clear()
        self._retired.clear()
        self._pending_stops.clear()

    def _ensure_circuit_prior(self, session_id: str) -> None:
        if session_id in self.pit_sim._circuit_priors:
            return
        try:
            meta = get_session_by_id(session_id)
        except Exception:
            meta = None
        self.pit_sim.set_circuit_prior(session_id, pit_loss_prior(meta.circuit_id, meta.season) if meta else None)

    def _resolve_pending_stops(self, session_id: str, current_lap: int) -> None:
        """Measure each finished stop against the field on the same two laps (in-race calibration)."""
        for key, in_lap in list(self._pending_stops.items()):
            if key[0] != session_id:
                continue
            a, b = self.model.lap(session_id, key[1], in_lap), self.model.lap(session_id, key[1], in_lap + 1)
            ra, rb = self.model.field_reference(session_id, in_lap), self.model.field_reference(session_id, in_lap + 1)
            if a and b and a.lap_sec and b.lap_sec and ra and rb:
                loss = (a.lap_sec + b.lap_sec) - (ra + rb)
                self.pit_sim.record_stop_loss(session_id, loss, neutralised=a.neutralised or b.neutralised)
                del self._pending_stops[key]
            elif current_lap > in_lap + 3:
                del self._pending_stops[key]  # never got a usable reference

    def remaining_laps(self, session_id: str) -> int | None:
        total = self.model.total_laps(session_id)
        cur = self.session_current_lap.get(session_id)
        return (total - cur) if (total is not None and cur is not None and total >= cur) else None

    def simulate_pit(self, session_id: str, driver: int, mode: str) -> dict[str, Any]:
        """Deterministic pit-now evaluation for one driver under `mode` (GREEN/VSC/SC); a pure read.

        The same evaluation the VSC/SC exposure findings use; exposed as a tool for the agents layer.
        """
        stint = self.deg_model.get_active_stint(session_id, driver)
        return self.pit_sim.evaluate_pit_window(
            session_id, driver, mode,
            current_compound=stint["compound"],
            stint_age=stint["stint_age"],
            deg_estimate=self.deg_model.estimate_degradation(session_id, driver),
            remaining_laps=self.remaining_laps(session_id),
            compounds_used=self.deg_model.compounds_used(session_id, driver),
        )

    def _stint_lap_range(self, session_id: str, driver_number: int | None) -> list[int] | None:
        cur = self.session_current_lap.get(session_id)
        age = (self.driver_stints.get(driver_number) or {}).get("stint_age") if driver_number is not None else None
        if not isinstance(cur, int) or not isinstance(age, int) or age <= 0:
            return None  # unknown: Fusion falls back to every lap of the driver (fails closed)
        return [max(1, cur - age + 1), cur]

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
            "VSC_ENDED",
            "SC_ENDED",
            "SAFETY_CAR_ENDED",
            "GREEN_FLAG",
            "GREEN_FLAG_RESUMED",
            "TRACK_STATUS_GREEN",
            "LAP_COMPLETED",
            "PIT_ENTRY",
            "PIT_EXIT",
            "PIT_STOP",
            "PIT_STOP_RECORDED",
            "TYRE_FITTED",
            "DRIVER_RETIRED",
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

            if et in {"VSC_ENDED", "SC_ENDED", "SAFETY_CAR_ENDED", "GREEN_FLAG", "GREEN_FLAG_RESUMED", "TRACK_STATUS_GREEN"}:
                self.model.set_neutralisation(session_id, None)
                self.record_outcome("NO_FINDING", (time.perf_counter_ns() - t0) / 1_000_000.0, reason="NEUTRALISATION_STATE_UPDATE")
                return

            if et == "DRIVER_RETIRED" and dn is not None:
                self._retired.add((session_id, dn))
                self.record_outcome("NO_FINDING", (time.perf_counter_ns() - t0) / 1_000_000.0, reason="SESSION_LEVEL_CONTEXT")
                return

            if et == "PIT_ENTRY" and dn is not None:
                self.model.record_pit_entry(session_id, dn, payload.get("lap") or payload.get("lap_number"))
                self.record_outcome("NO_FINDING", (time.perf_counter_ns() - t0) / 1_000_000.0, reason="PIT_STATE_UPDATE")
                return

            if et in {"PIT_EXIT", "TYRE_FITTED"} and dn is not None:
                comp = normalize_compound(payload.get("compound") or payload.get("tyre_compound"))
                self.model.record_pit_exit(
                    session_id, dn, payload.get("lap") or payload.get("lap_number"), comp, out_lap=(et == "PIT_EXIT"),
                )
                stint = self.model.deg.get_active_stint(session_id, dn)
                self.driver_stints[dn] = {
                    "compound": stint["compound"],
                    "stint_age": 0,
                    "position": payload.get("position"),
                }
                self.record_outcome("NO_FINDING", (time.perf_counter_ns() - t0) / 1_000_000.0, reason="PIT_STATE_UPDATE")
                return

            if et == "LAP_COMPLETED" and dn is not None:
                lap = self.model.observe_lap(session_id, dn, payload, race_state=event.race_state)
                if lap is None or lap.lap_number is None:
                    self.record_outcome("INSUFFICIENT_DATA", (time.perf_counter_ns() - t0) / 1_000_000.0)
                    return
                self.session_current_lap[session_id] = max(self.session_current_lap.get(session_id, 0), lap.lap_number)
                self.pit_sim.update_driver_state(
                    session_id,
                    dn,
                    position=lap.position,
                    gap_to_leader_sec=lap.gap_to_leader_sec,
                    interval_sec=lap.interval_sec,
                )
                if lap.is_pit_out and lap.lap_number >= 3:  # lap-1 stops mix in the standing start
                    self._pending_stops[(session_id, dn)] = lap.lap_number - 1
                self._resolve_pending_stops(session_id, lap.lap_number)

                active_stint = lap.active_stint_after
                self.driver_stints[dn] = {
                    **active_stint,
                    "position": lap.position,
                    "gap_to_leader_sec": lap.gap_to_leader_sec,
                    "interval_sec": lap.interval_sec,
                }

                n_obs = active_stint["sample_laps"]
                last_emitted_n = self._last_deg_emit_count.get((session_id, dn), 0)
                if n_obs >= 5 and (n_obs - last_emitted_n >= 5 or last_emitted_n == 0):
                    deg_est = lap.degradation_after
                    if deg_est.calibration_status == "DRIVER_STINT_CALIBRATED":
                        self._last_deg_emit_count[(session_id, dn)] = n_obs
                        finding = Finding(
                            finding_id=f"f-deg-{uuid4().hex[:8]}",
                            agent_id=self.agent_id,
                            finding_type="DEGRADATION_ANALYSIS",
                            session_id=session_id,
                            run_id=run_id,
                            subject=Subject(driver_number=dn),
                            trigger_event_id=event.event_id,
                            as_of_event_time=event.time.event_time_utc,
                            model_version=self.model_version,
                            assessment_status=FindingStatus.CONFIRMED,
                            interpretation=Interpretation.DERIVED,
                            uncertainty={
                                "slope_se_sec_per_lap": deg_est.slope_se_sec_per_lap,
                                "sample_laps": deg_est.n_driver_laps,
                                "n_session_stints": deg_est.n_session_stints,
                            },
                            result={
                                "driver_number": dn,
                                "compound": deg_est.compound,
                                "stint_age": active_stint["stint_age"],
                                "slope_sec_per_lap": deg_est.slope_sec_per_lap,
                                "raw_uncompensated_slope_sec_per_lap": deg_est.raw_uncompensated_slope_sec_per_lap,
                                "slope_se_sec_per_lap": deg_est.slope_se_sec_per_lap,
                                "sample_laps": deg_est.n_driver_laps,
                                "n_session_stints": deg_est.n_session_stints,
                                "fuel_burn_sec_per_lap": deg_est.fuel_burn_sec_per_lap,
                                "r_squared": deg_est.r_squared,
                                "calibration_status": deg_est.calibration_status,
                                "source_provenance": event.source.provider,
                                "model_lineage": LINEAGE,
                            },
                            reason_codes=["FUEL_COMPENSATED_STINT_REGRESSION"],
                            evidence_refs=[event.event_id],
                        )
                        await self.emit_finding(finding)
                        self.record_outcome("FINDING_EMITTED", (time.perf_counter_ns() - t0) / 1_000_000.0)
                        return

                self.record_outcome("NO_FINDING", (time.perf_counter_ns() - t0) / 1_000_000.0)
                return

            if et in {"VSC_DEPLOYED", "SC_DEPLOYED", "SAFETY_CAR_DEPLOYED"}:
                mode = "VSC" if "VSC" in et else "SC"
                self.model.set_neutralisation(session_id, mode)
                self._ensure_circuit_prior(session_id)
                # Race control's list is only a label to compare against (CH-08); exposure is
                # computed for every running driver.
                listed = {
                    int(d)
                    for d in (payload.get("affected_drivers") or [])
                    if isinstance(d, (int, float)) and 1 <= int(d) <= 99
                }
                running = sorted(d for d in self.driver_stints if (session_id, d) not in self._retired)
                target_drivers: Sequence[int | None]
                if running:
                    target_drivers = running
                elif dn is not None:
                    target_drivers = [dn]
                else:
                    target_drivers = [None]

                total_laps = self.model.total_laps(session_id)
                cur_lap = self.session_current_lap.get(session_id)
                remaining_laps = (total_laps - cur_lap) if (total_laps is not None and cur_lap is not None and total_laps >= cur_lap) else None

                for target_dn in target_drivers:
                    if target_dn is not None:
                        deg_est = self.deg_model.estimate_degradation(session_id, target_dn)
                        strat = self.simulate_pit(session_id, target_dn, mode)
                    else:
                        deg_est = self.deg_model.estimate_degradation(session_id, -1)
                        strat = self.pit_sim.evaluate_pit_window(
                            session_id,
                            -1,
                            mode,
                            current_compound="UNKNOWN",
                            stint_age=None,
                            deg_estimate=deg_est,
                            remaining_laps=remaining_laps,
                        )

                    is_calibrated = (
                        deg_est.calibration_status not in {"PRIOR_UNMEASURED", "INSUFFICIENT_SAMPLES"}
                        and "EMPIRICAL_PIT_CALIBRATED" in strat["calibration_status"]
                    )
                    finding = Finding(
                        finding_id="f-strat-" + uuid5(
                            NAMESPACE_URL,
                            json.dumps([
                                session_id, event.source.provider, event.source.capture_id,
                                event.source.source_record_id, et,
                                event.time.event_time_utc.isoformat(), target_dn,
                            ], separators=(",", ":")),
                        ).hex,
                        agent_id=self.agent_id,
                        finding_type="PIT_WINDOW_OPPORTUNITY",
                        session_id=session_id,
                        run_id=run_id,
                        subject=Subject(driver_number=target_dn),
                        trigger_event_id=event.event_id,
                        as_of_event_time=event.time.event_time_utc,
                        model_version=self.model_version,
                        assessment_status=FindingStatus.CONFIRMED if is_calibrated else FindingStatus.PROVISIONAL,
                        interpretation=Interpretation.PREDICTED if is_calibrated else Interpretation.INFERRED,
                        uncertainty={
                            "uncertainty_sec": strat["uncertainty_sec"],
                            "calibration_status": strat["calibration_status"],
                            "slope_se_sec_per_lap": deg_est.slope_se_sec_per_lap,
                            "strategy_scope": strat["strategy_scope"],
                            "is_globally_optimal": strat["is_globally_optimal"],
                            "model_limitations": strat["model_limitations"],
                        },
                        result={
                            # Laps of the current stint the strategy was built from (for scoped integrity checks).
                            "evidence_lap_range": self._stint_lap_range(session_id, target_dn),
                            "driver_number": target_dn,
                            "neutralisation_mode": mode,
                            "model_lineage": LINEAGE,
                            "listed_by_race_control": (target_dn in listed) if listed else None,
                            **strat,
                            "degradation_estimate": {
                                "compound": deg_est.compound,
                                "slope_sec_per_lap": deg_est.slope_sec_per_lap,
                                "raw_uncompensated_slope_sec_per_lap": deg_est.raw_uncompensated_slope_sec_per_lap,
                                "slope_se_sec_per_lap": deg_est.slope_se_sec_per_lap,
                                "sample_laps": deg_est.n_driver_laps,
                                "n_session_stints": deg_est.n_session_stints,
                                "fuel_burn_sec_per_lap": deg_est.fuel_burn_sec_per_lap,
                                "calibration_status": deg_est.calibration_status,
                            },
                            "assumptions": {
                                "calculation_version": self.model_version,
                                "pit_loss_calibration": strat["calibration_status"],
                                "degradation_calibration": deg_est.calibration_status,
                                "fuel_burn_sec_per_lap": deg_est.fuel_burn_sec_per_lap,
                                "uncertainty_basis": "EMPIRICAL_MAD_AND_SLOPE_SE" if is_calibrated else "UNMEASURED_F1_PRIOR",
                                "strategy_scope": strat["strategy_scope"],
                                "is_globally_optimal": strat["is_globally_optimal"],
                                "model_limitations": strat["model_limitations"],
                                "data_provenance": event.source.provider,
                            },
                        },
                        reason_codes=[
                            f"{mode}_PIT_LOSS_ARBITRAGE",
                            "EMPIRICALLY_CALIBRATED" if is_calibrated else "UNMEASURED_PRIOR_ADVISORY",
                        ],
                        evidence_refs=[event.event_id],
                    )
                    await self.emit_finding(finding)

                self.record_outcome("FINDING_EMITTED", (time.perf_counter_ns() - t0) / 1_000_000.0)
                return

            # Declared-relevant shapes with no handler (e.g. PIT_STOP without driver) are explicit policy no-ops.
            self.record_outcome("IGNORED", (time.perf_counter_ns() - t0) / 1_000_000.0, reason="NO_HANDLER_FOR_EVENT_SHAPE")

        except Exception as e:
            logger.error("TyreStrategyAgent error: %s", e, exc_info=True)
            self.record_outcome("FAILED", (time.perf_counter_ns() - t0) / 1_000_000.0)
