from __future__ import annotations

import logging
import hashlib
import json
import time
from collections import OrderedDict, deque
from collections.abc import Mapping
from typing import Any

from pulse.agents.base import BaseAgent, EventDisposition
from pulse.agents.fusion_state import AlertIndex, Dependency, canonical_lap
from pulse.contracts import (
    Assessment,
    CleanAirStatus,
    Completeness,
    Finding,
    FindingStatus,
    Forecast,
    Impact,
    Interpretation,
    Subject,
    mark_superseded,
)
from pulse.findings import typed_result
from pulse.topics import INTELLIGENCE_TOPICS

logger = logging.getLogger("pulse.agent.fusion")

# Reasons that keep an assessment PROVISIONAL (DEGRADED additionally rejects).
_SIA_BLOCKING_PREFIXES = (
    "SIA_INTEGRITY_", "SIA_EVIDENCE_NOT_FINALIZED", "evidence_quarantined",
)
# Which data domain each finding type is evidence for (P-6: coverage is computed, not claimed).
_DOMAIN_OF = {
    "RACE_EVENT_LIFECYCLE": "event_context", "DRIVER_EVENT_EXPOSURE": "event_context",
    "STEWARD_ACTION": "event_context", "DRIVER_RETIREMENT": "event_context", "INCIDENT_TRACK_HAZARD": "event_context",
    "WEATHER_STATE": "track_state", "WEATHER_TRANSITION": "track_state", "TRACK_CONDITION_STATE": "track_state",
    "DEGRADATION_ANALYSIS": "strategy", "PIT_WINDOW_OPPORTUNITY": "strategy",
    "PACE_DEVIATION": "vehicle_response", "VEHICLE_ANOMALY": "vehicle_response",
}
# P-10: a revision cites its own evidence plus the revision it supersedes; the rest of the
# lineage is reachable through `supersedes_assessment_id`, so refs never grow with the chain.
MAX_EVIDENCE_REFS = 64


def _bounded_refs(refs: list[str]) -> list[str]:
    return list(dict.fromkeys(refs))[-MAX_EVIDENCE_REFS:]


# Domains that describe the whole session; the others must arrive for this driver.
_SESSION_DOMAINS = {"event_context", "track_state"}


class ConsequenceFusionEngine(BaseAgent):
    """Agent 5: Race Consequence, Conflict-Detection & Forecast Intelligence (v3).

    - Session-isolated bounded correlation buffers (never leaks findings across sessions
      or grows without bound).
    - Propagates real epistemic calibration, uncertainty intervals, and SIA integrity status.
    - Explicitly detects cross-agent conflicts (dirty-air/traffic vs pit-window opportunity,
      uncalibrated priors, or SIA SUSPECT/QUARANTINED blocks) instead of rubber-stamping.
    """

    K_VERSIONS = 8

    def __init__(self, bus: Any = None, max_history: int = 500) -> None:
        super().__init__(
            agent_id="agent-05-fusion",
            name="Race Consequence & Forecast Intelligence",
            output_topic=INTELLIGENCE_TOPICS["driver_impact"],
            bus=bus,
            model_version="3.0.0",
        )
        self._max_history = max_history
        self._dedupe_limit = max(100, max_history * 2)
        self._seen_input_ids: set[str] = set()
        self._seen_input_order: deque[str] = deque()
        # Bounded correlation buffers keyed by (session_id, driver_number)
        self._correlation_buffer: dict[tuple[str, int], deque[Finding]] = {}
        self._session_findings: deque[Finding] = deque(maxlen=250)
        # Integrity alerts keyed by (session, contract, canonical decision scope) with lifecycle.
        self._integrity_alerts = AlertIndex()
        # Closed-session assessment heads: (session, driver) -> {version_count, head_hash}
        self.closed_heads: dict[tuple[str, int], dict[str, Any]] = {}
        self._closed_head_sessions: OrderedDict[str, None] = OrderedDict()
        # (session, driver) -> the finding the current scoped assessment was built from; re-evaluated when SIA revises.
        self._assessment_source: dict[tuple[str, int, str], Finding] = {}
        # Head revision of each (session, driver, chain). PACE and STRATEGY version independently (CH-02, P-1);
        # `_scoped_assessments` keeps the latest revision of either chain per driver.
        self._chain_heads: dict[tuple[str, int, str], Assessment] = {}
        # Latest assessments per driver (latest session) + scoped lookup
        self.latest_assessments: dict[int, Assessment] = {}
        self._scoped_assessments: dict[tuple[str, int], Assessment] = {}
        self.assessment_history: deque[Assessment] = deque(maxlen=max_history)
        # Domains that have produced at least one finding: session-wide (-1) and per driver.
        self._domains_seen: dict[tuple[str, int], set[str]] = {}

    def _note_domain(self, finding: Finding) -> None:
        domain = _DOMAIN_OF.get(finding.finding_type)
        if domain is None:
            return
        dn = finding.subject.driver_number
        key = (finding.session_id, -1 if domain in _SESSION_DOMAINS or not dn else dn)
        self._domains_seen.setdefault(key, set()).add(domain)

    def _coverage(self, session_id: str, driver_number: int) -> dict[str, Completeness | str]:
        """COMPLETE for a domain that has produced a finding (session-wide or for this driver), else MISSING."""
        seen = self._domains_seen.get((session_id, -1), set()) | self._domains_seen.get((session_id, driver_number), set())
        return {
            d: (Completeness.COMPLETE if d in seen else Completeness.MISSING)
            for d in ("event_context", "strategy", "track_state", "vehicle_response")
        }

    def reset(self) -> None:
        """Resets correlation buffer and assessment history on scenario restart."""
        self._correlation_buffer.clear()
        self._session_findings.clear()
        self._integrity_alerts.clear()
        self._seen_input_ids.clear()
        self._seen_input_order.clear()
        self.latest_assessments.clear()
        self._scoped_assessments.clear()
        self._assessment_source.clear()
        self._chain_heads.clear()
        self.closed_heads.clear()
        self._domains_seen.clear()
        self._closed_head_sessions.clear()
        self.assessment_history.clear()
        self.reset_metrics()
        logger.info("ConsequenceFusionEngine state reset.")

    def _driver_label(self, session_id: str, driver_number: int) -> str:
        try:
            from pulse.state.store import get_state_store

            store = get_state_store()
            if session_id and store.current_session_id and store.current_session_id != session_id:
                return f"Driver #{driver_number}"
            drv = store.projector.driver_registry.get(driver_number)
            if drv is None:
                return f"Driver #{driver_number}"
            if isinstance(drv, Mapping):
                name = drv.get("display_name") or drv.get("name")
                code = drv.get("code") or drv.get("initials")
            else:
                name = getattr(drv, "display_name", None) or getattr(drv, "name", None)
                code = getattr(drv, "code", None) or getattr(drv, "initials", None)
            if isinstance(name, str) and name.strip():
                return name.strip()
            if isinstance(code, str) and code.strip():
                return f"#{driver_number} ({code.strip()})"
        except Exception:
            pass
        return f"Driver #{driver_number}"

    def _buf(self, session_id: str, driver_number: int) -> deque[Finding]:
        key = (session_id, driver_number)
        if key not in self._correlation_buffer:
            self._correlation_buffer[key] = deque(maxlen=25)
        return self._correlation_buffer[key]

    def _remember_input_once(self, identity: str) -> bool:
        if identity in self._seen_input_ids:
            return False
        if len(self._seen_input_order) >= self._dedupe_limit:
            self._seen_input_ids.discard(self._seen_input_order.popleft())
        self._seen_input_order.append(identity)
        self._seen_input_ids.add(identity)
        return True

    @staticmethod
    def _integrity_alert_identity(finding: Finding) -> tuple[str, dict[str, Any]]:
        """(contract_id, scope) of the SIA decision. The decision scope, not the trigger event's subject,
        identifies the driver: one tick can revise decisions of drivers other than the trigger's."""
        result = finding.result or {}
        scope = dict(result.get("scope") or {}) if isinstance(result.get("scope"), Mapping) else {}
        contract_id = str(result.get("contract_id") or "")
        if not contract_id:
            # No declared contract: keep each such alert distinct rather than merging unrelated evidence.
            contract_id = f"undeclared:{result.get('decision_instance_id') or finding.finding_id}"
        return contract_id, scope

    def _integrity_alerts_for(self, session_id: str, driver_number: int) -> list[dict[str, Any]]:
        from pulse.agents.fusion_state import Dependency
        contracts = frozenset(e.contract_id for e in self._integrity_alerts._entries.values())
        dep = Dependency(session_id=session_id, driver_id=str(driver_number), contracts=contracts)
        return [e.latest for e in self._integrity_alerts.applicable(dep)]

    @staticmethod
    def _dependency_for(session_id: str, driver_number: int, finding: Finding) -> Dependency:
        """Which SIA contracts and laps an assessment built from this finding depends on."""
        res = finding.result or {}
        drv = str(driver_number)
        if finding.finding_type in ("PACE_DEVIATION", "VEHICLE_ANOMALY"):
            lap = res.get("lap_number")
            return Dependency(session_id, drv, frozenset({"lap_time"}), frozenset({canonical_lap(lap)}) if lap is not None else None)
        if finding.finding_type == "PIT_WINDOW_OPPORTUNITY":
            rng = res.get("evidence_lap_range")
            laps = None
            if isinstance(rng, (list, tuple)) and len(rng) == 2 and all(isinstance(x, int) for x in rng):
                laps = frozenset(str(lap) for lap in range(rng[0], rng[1] + 1))
            return Dependency(session_id, drv, frozenset({"lap_time", "driver_position"}), laps)
        return Dependency(session_id, drv, frozenset())  # race-control exposure: no integrity contract

    def _integrity_reasons(self, dep: Dependency) -> list[str]:
        """Map the applicable SIA states to Fusion reasons (FUSION_AND_SIA_FINAL.md, semantics table)."""
        reasons: list[str] = []
        for e in sorted(self._integrity_alerts.applicable(dep), key=lambda x: x.key):
            a = e.latest
            verdict = str(a.get("verdict", "UNKNOWN")).upper()
            where = f"{e.contract_id}@lap{e.scope.get('lap_number', '*')}"
            why = str(a.get("reason") or verdict).split(":")[0]
            if verdict == "DEGRADED":
                reasons.append(f"SIA_INTEGRITY_DEGRADED:{where}:{why}")
            elif verdict == "SUSPECT":
                reasons.append(f"SIA_INTEGRITY_SUSPECT:{where}:{why}")
            elif verdict in {"QUARANTINED", "VOID"}:
                reasons.append(f"evidence_quarantined:{where}")
            elif verdict == "HEALTHY":
                if not a.get("finalized", False):
                    reasons.append("SIA_EVIDENCE_NOT_FINALIZED")
            else:
                reasons.append(f"SIA_INTEGRITY_UNKNOWN:insufficient_evidence:{where}:{why}")
        return list(dict.fromkeys(reasons))

    def _cells(self, dep: Dependency) -> tuple[int, int, int]:
        """(dependency cells, cells all of whose covering alerts are HEALTHY, ... and finalized). Cells are the
        declared contracts x laps (one cell per contract when no laps are known). A cell with no alert has not been
        evaluated by SIA: insufficient evidence, never confirmation."""
        if not dep.contracts:
            return 0, 0, 0
        laps = sorted(dep.laps) if dep.laps is not None else ["*"]
        alerts = self._integrity_alerts.applicable(dep)
        total = healthy = final = 0
        for contract in sorted(dep.contracts):
            for lap in laps:
                total += 1
                cover = [e.latest for e in alerts if e.contract_id == contract and (lap == "*" or e.scope.get("lap_number") in (None, lap))]
                if cover and all(str(a.get("verdict", "")).upper() == "HEALTHY" for a in cover):
                    healthy += 1
                    final += all(bool(a.get("finalized")) for a in cover)
        return total, healthy, final

    def _evidence_coverage(self, dep: Dependency) -> float | None:
        """Deterministic share of dependency cells (contract x lap) whose SIA verdict is HEALTHY; in [0, 1]."""
        total, healthy, _ = self._cells(dep)
        return round(healthy / total, 4) if total else None

    def close_session(self, session_id: str) -> dict[str, int]:
        """Close a session: alerts -> CLOSED (evicted beyond retention), correlation buffers released,
        in-memory assessment versions trimmed to K_VERSIONS per driver. StateStore keeps the full history."""
        evicted = self._integrity_alerts.close_session(session_id)
        released = 0
        for key in [k for k in self._correlation_buffer if k[0] == session_id]:
            released += len(self._correlation_buffer.pop(key))
        for key in [k for k in self._assessment_source if k[0] == session_id]:
            del self._assessment_source[key]
        kept: list[Assessment] = []
        per_driver: dict[int, list[Assessment]] = {}
        for a in self.assessment_history:
            if a.session_id == session_id and a.subject.driver_number is not None:
                per_driver.setdefault(a.subject.driver_number, []).append(a)
            else:
                kept.append(a)
        trimmed = 0
        for dn, versions in per_driver.items():
            head = self._scoped_assessments.pop((session_id, dn), versions[-1])
            self.closed_heads[(session_id, dn)] = {
                "version_count": head.assessment_version,
                "head_hash": hashlib.sha256(head.model_dump_json().encode("utf-8")).hexdigest(),
            }
            trimmed += max(0, len(versions) - self.K_VERSIONS)
            kept.extend(versions[-self.K_VERSIONS:])
        for key in [k for k in self._scoped_assessments if k[0] == session_id]:
            del self._scoped_assessments[key]
        for key in [k for k in self._chain_heads if k[0] == session_id]:
            del self._chain_heads[key]
        if per_driver:
            self._closed_head_sessions.pop(session_id, None)
            self._closed_head_sessions[session_id] = None
            keep_n = max(2, self._integrity_alerts.n_closed_sessions)
            while len(self._closed_head_sessions) > keep_n:
                evicted_sid, _ = self._closed_head_sessions.popitem(last=False)
                for key in [k for k in self.closed_heads if k[0] == evicted_sid]:
                    del self.closed_heads[key]
        self.assessment_history = deque(kept, maxlen=self.assessment_history.maxlen)
        return {"alerts_evicted": evicted, "buffered_findings_released": released, "versions_trimmed": trimmed}

    @staticmethod
    def _semantic_finding_fingerprint(finding: Finding) -> str:
        payload = {
            "session_id": finding.session_id,
            "driver_number": finding.subject.driver_number,
            "finding_type": finding.finding_type,
            "trigger_event_id": finding.trigger_event_id,
            "evidence_refs": sorted(set(finding.evidence_refs)),
            "result": finding.result,
            "uncertainty": finding.uncertainty,
            "assessment_status": getattr(finding.assessment_status, "value", finding.assessment_status),
        }
        encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"), default=str).encode("utf-8")
        return hashlib.sha256(encoded).hexdigest()

    @staticmethod
    def _finding_missing_telemetry(finding: Finding) -> bool:
        res = typed_result(finding)
        unc = finding.uncertainty or {}
        comp = str(res.completeness or unc.get("completeness") or "").upper()
        return res.missing_telemetry is True or comp in {"MISSING", "UNAVAILABLE"}

    def _detect_conflicts(self, session_id: str, driver_number: int, current_finding: Finding) -> list[str]:
        conflicts: list[str] = []
        recent = list(self._buf(session_id, driver_number))

        # SIA states only for the contracts and covering scopes this assessment depends on
        conflicts.extend(self._integrity_reasons(self._dependency_for(session_id, driver_number, current_finding)))

        res = typed_result(current_finding)
        if (
            current_finding.assessment_status == FindingStatus.REJECTED
            or res.contradicts is True
            or res.unit_validation_failed is True
        ):
            conflicts.append("CONTRADICTING_EVIDENCE_REJECTED")

        if res.conflicting_evidence is True:
            conflicts.append("CONFLICTING_DOMAIN_EVIDENCE")

        if self._finding_missing_telemetry(current_finding):
            conflicts.append("MISSING_TELEMETRY_COVERAGE")

        # Cross-agent strategic conflict: traffic/dirty-air risk vs open pit window recommendation
        if current_finding.finding_type == "PIT_WINDOW_OPPORTUNITY":
            recent_pace = [(p, typed_result(p)) for p in recent if p.finding_type == "PACE_DEVIATION"]
            for prev, prev_res in reversed(recent_pace[-6:]):
                if (
                    prev_res.clean_air is False
                    or prev_res.clean_air_status == CleanAirStatus.TRAFFIC_AFFECTED.value
                ):
                    conflicts.append("TRAFFIC_REENTRY_VS_PIT_WINDOW_CONFLICT")
                    break
            for prev, prev_res in recent_pace:
                if self._finding_missing_telemetry(prev):
                    conflicts.append("MISSING_TELEMETRY_COVERAGE")
                if prev_res.pace_delta_sec is None or prev_res.baseline_status == "INITIALIZING":
                    conflicts.append("PACE_BASELINE_INITIALIZING")

            lap_states: dict[Any, set[bool]] = {}
            for _, prev_res in recent_pace:
                if prev_res.lap_number is not None and isinstance(prev_res.clean_air, bool):
                    lap_states.setdefault(prev_res.lap_number, set()).add(prev_res.clean_air)
            if any(len(vals) > 1 for vals in lap_states.values()):
                conflicts.append("CONFLICTING_DOMAIN_EVIDENCE")

            deg = getattr(res, "degradation_estimate", None)
            sc = res.sample_count
            if isinstance(sc, int) and sc < 5:
                conflicts.append("INSUFFICIENT_SAMPLE_SIZE")
            elif isinstance(deg, dict) and isinstance(deg.get("sample_laps"), int):
                if deg["sample_laps"] < 5 and str(deg.get("calibration_status", "")) in {
                    "PRIOR_UNMEASURED",
                    "INSUFFICIENT_SAMPLES",
                }:
                    conflicts.append("INSUFFICIENT_SAMPLE_SIZE")

            cal = str(res.calibration_status or "PRIOR_UNMEASURED")
            if "PRIOR_UNMEASURED" in cal and "EMPIRICAL" not in cal:
                conflicts.append("UNCALIBRATED_PRIOR_BASELINE")
            if current_finding.assessment_status == FindingStatus.PROVISIONAL and "EMPIRICAL" not in cal:
                conflicts.append("UPSTREAM_PROVISIONAL_EVIDENCE")
        elif current_finding.finding_type in {"PACE_DEVIATION", "VEHICLE_ANOMALY"}:
            clean_air_status = res.clean_air_status
            clean_air_flag = res.clean_air
            if clean_air_status == CleanAirStatus.CLEAN_AIR_UNKNOWN.value or (
                clean_air_status is None and clean_air_flag is None and not res.neutralisation_active
            ):
                conflicts.append("CLEAN_AIR_UNKNOWN_MISSING_INTERVAL")
            bstatus = str(res.baseline_status or "")
            if res.pace_delta_sec is None or bstatus == "INITIALIZING":
                conflicts.append("PACE_BASELINE_INITIALIZING")
            sc = res.sample_count if res.sample_count is not None else res.baseline_sample_count
            if isinstance(sc, int) and sc < 5:
                conflicts.append("INSUFFICIENT_SAMPLE_SIZE")

        return list(dict.fromkeys(conflicts))

    @staticmethod
    def _lineage(finding: Finding) -> str:
        return str(typed_result(finding).model_lineage or finding.agent_id)

    def _has_positive_corroboration(self, session_id: str, driver_number: int, current_finding: Finding) -> tuple[bool, bool]:
        """Returns (sia_healthy_finalized, independent_corroboration). Missing SIA is never positive evidence."""
        dep = self._dependency_for(session_id, driver_number, current_finding)
        alerts = [e.latest for e in self._integrity_alerts.applicable(dep)]
        total, _, final = self._cells(dep)
        # Every dependency cell HEALTHY and finalized, and no other applicable alert (e.g. undeclared) non-HEALTHY.
        sia_healthy_finalized = total > 0 and final == total and all(str(a.get("verdict", "")).upper() == "HEALTHY" for a in alerts)

        if typed_result(current_finding).independently_corroborated is True:
            return sia_healthy_finalized, True

        # Independence is counted by model lineage, not by agent (CH-10): two agents reading the
        # same model are one source. Findings without a declared lineage fall back to their agent.
        own = self._lineage(current_finding)
        recent = [f for f in self._buf(session_id, driver_number) if self._lineage(f) != own]
        pace = [(f, typed_result(f)) for f in recent if f.finding_type == "PACE_DEVIATION"]
        has_calibrated_pace = any(
            not self._finding_missing_telemetry(f)
            and r.baseline_status == "STINT_ROLLING_CALIBRATED"
            and r.clean_air is not None
            and (r.baseline_sample_count or (f.uncertainty or {}).get("sample_count") or 0) >= 2
            for f, r in pace
        )
        distinct_calibrated_agents = len({
            self._lineage(f)
            for f in recent
            if f.assessment_status in {FindingStatus.CONFIRMED, FindingStatus.OBSERVED}
            and not self._finding_missing_telemetry(f)
        })
        return sia_healthy_finalized, (has_calibrated_pace or distinct_calibrated_agents >= 1)

    def _integrity_summary(self, session_id: str, driver_number: int, finding: Finding, conflicts: list[str]) -> dict[str, Any]:
        dep = self._dependency_for(session_id, driver_number, finding)
        total, healthy, final = self._cells(dep)
        return {
            "integrity_reasons": [c for c in conflicts if c.startswith(_SIA_BLOCKING_PREFIXES)],
            "evidence_coverage": self._evidence_coverage(dep),
            "sia_cells": {"total": total, "healthy": healthy, "healthy_finalized": final},
            # No calibrated confidence model exists for assessments: report that, never a number.
            "confidence_basis": "unavailable",
            "dependency": {"contracts": sorted(dep.contracts), "laps": sorted(dep.laps, key=int) if dep.laps else None},
        }

    def _classify_v2_status(
        self,
        session_id: str,
        driver_number: int,
        strat_finding: Finding,
        conflicts: list[str],
    ) -> tuple[FindingStatus, str, str]:
        """Strict epistemic status policy: missing SIA alert never grants confirmation."""
        if any(c.startswith("SIA_INTEGRITY_DEGRADED") or c == "CONTRADICTING_EVIDENCE_REJECTED" for c in conflicts):
            reason = next(
                (c for c in conflicts if c.startswith("SIA_INTEGRITY_") or c == "CONTRADICTING_EVIDENCE_REJECTED"),
                "INTEGRITY_OR_CONTRADICTION",
            )
            return FindingStatus.REJECTED, "REJECTED_INTEGRITY_BREACH", f"Blocked/rejected due to {reason}"

        blocking_integrity = any(c.startswith(_SIA_BLOCKING_PREFIXES) for c in conflicts)
        cal_status = str(typed_result(strat_finding).calibration_status or "PRIOR_UNMEASURED")
        cal_empirical = "EMPIRICAL" in cal_status and "PRIOR_UNMEASURED" not in cal_status
        sia_healthy_finalized, indep_corrob = self._has_positive_corroboration(session_id, driver_number, strat_finding)

        if not conflicts and cal_empirical and sia_healthy_finalized:
            basis = "FINALIZED_SIA_AND_EMPIRICAL" + ("_CORROBORATED" if indep_corrob else "")
            return FindingStatus.CONFIRMED, "PIT_WINDOW_FAVOURABLE", basis

        if blocking_integrity:
            return FindingStatus.PROVISIONAL, "HOLD_VERIFY_INTEGRITY", "AWAITING_HEALTHY_FINALIZED_SIA"
        if any(c in {"TRAFFIC_REENTRY_VS_PIT_WINDOW_CONFLICT", "CONFLICTING_DOMAIN_EVIDENCE"} for c in conflicts):
            return FindingStatus.PROVISIONAL, "EVALUATE_WITH_TRAFFIC_RISK", "CONFLICTING_DOMAIN_SIGNALS"
        if not cal_empirical:
            return FindingStatus.PROVISIONAL, "ADVISORY_PRIOR_UNMEASURED", "UNCALIBRATED_PRIOR_BASELINE"
        if not sia_healthy_finalized:
            return FindingStatus.PROVISIONAL, "HOLD_VERIFY_INTEGRITY", "SIA_INTEGRITY_UNKNOWN:insufficient_evidence:dependency_not_fully_covered"
        return FindingStatus.PROVISIONAL, "AWAITING_CORROBORATION", "MISSING_SIA_AND_TELEMETRY_CORROBORATION"

    async def on_event(self, topic: str, key: str, event: Any) -> None:
        pass

    async def on_finding(self, topic: str, key: str, finding_data: dict[str, Any] | Finding) -> None:
        t0 = time.perf_counter()
        try:
            finding = finding_data if isinstance(finding_data, Finding) else Finding.model_validate(finding_data)
            typed_result(finding)  # CH-20: a known field with the wrong type is a contract violation
        except Exception as e:
            raw_id = finding_data.get("finding_id") if isinstance(finding_data, dict) else None
            self.record_disposition(str(raw_id or "invalid-finding"), EventDisposition.REJECTED, "INVALID_PAYLOAD")
            logger.warning("Fusion rejected invalid finding payload: %s", e)
            return

        if not self._remember_input_once(f"finding:{finding.finding_id}"):
            self.record_disposition(finding.finding_id, EventDisposition.DUPLICATE, "DUPLICATE_INPUT", run_id=finding.run_id)
            return
        if finding.finding_type == "PIT_WINDOW_OPPORTUNITY":
            fingerprint = self._semantic_finding_fingerprint(finding)
            if not self._remember_input_once(f"strategy:{fingerprint}"):
                self.record_disposition(finding.finding_id, EventDisposition.DUPLICATE, "DUPLICATE_EVIDENCE", run_id=finding.run_id)
                return

        self.record_input(finding.finding_id, eligible=True, run_id=finding.run_id)
        self._note_domain(finding)
        session_id = finding.session_id
        driver_num = finding.subject.driver_number

        # Handle SIA / Integrity Agent alerts (track both session-level and driver-level)
        if (
            finding.finding_type in {"INTEGRITY_ASSESSMENT", "INTEGRITY_VERDICT", "INTEGRITY_ALERT", "SIA_VERDICT"}
            or finding.agent_id == "agent-06-integrity"
        ):
            raw_verdict = (
                finding.result.get("integrity_state")
                or finding.result.get("verdict")
                or finding.result.get("status")
                or "UNKNOWN"
            )
            verdict = str(raw_verdict).upper()
            finalized_flag = finding.result.get("finalized")
            finality_status = finding.result.get("finality_status")
            if finalized_flag is not None:
                is_finalized = bool(finalized_flag)
            elif finality_status is not None:
                is_finalized = str(finality_status).upper() in {"FINAL", "FINALIZED", "CLOSED"}
            else:
                is_finalized = verdict == "HEALTHY"
            contract_id, alert_scope = self._integrity_alert_identity(finding)
            upserted = self._integrity_alerts.upsert(session_id, contract_id, alert_scope, finding.finding_version, {
                "verdict": verdict,
                "finalized": is_finalized,
                "reason": str(
                    finding.result.get("reason")
                    or finding.result.get("diagnosis")
                    or finding.result.get("primary_witness")
                    or verdict
                ),
                "finding_id": finding.finding_id,
                "contract_id": contract_id,
                "scope": alert_scope,
                "witness_codes": list(finding.reason_codes or []),
            })
            if not upserted:
                latency = (time.perf_counter() - t0) * 1000.0
                self.record_outcome("DUPLICATE", latency_ms=latency, reason="STALE_REVISION")
                return
            if await self._reevaluate_after_alert(session_id, alert_scope, finding):
                (self._buf(session_id, driver_num) if driver_num else self._session_findings).append(finding)
                self.record_outcome("FINDING_EMITTED", latency_ms=(time.perf_counter() - t0) * 1000.0)
                return

        if not driver_num:
            self._session_findings.append(finding)
            latency = (time.perf_counter() - t0) * 1000.0
            self.record_outcome("NO_FINDING", latency_ms=latency, reason="SESSION_LEVEL_CONTEXT")
            return

        self._buf(session_id, driver_num).append(finding)

        try:
            if finding.finding_type in ("PACE_DEVIATION", "VEHICLE_ANOMALY"):
                await self._publish_pace_consequence_assessment(driver_num, finding)
                latency = (time.perf_counter() - t0) * 1000.0
                self.record_outcome("FINDING_EMITTED", latency_ms=latency)
                return

            if finding.finding_type == "DRIVER_EVENT_EXPOSURE":
                current = self._chain_heads.get((session_id, driver_num, "STRATEGY"))
                if current is None:
                    await self._publish_provisional_v1(driver_num, finding)
                else:
                    # Exposure after a strategy revision: a new revision with the extra evidence, same content.
                    version = current.assessment_version + 1
                    revision = current.model_copy(update={
                        "assessment_id": self._revision_id(session_id, driver_num, "STRATEGY", version),
                        "assessment_version": version,
                        "supersedes_assessment_id": current.assessment_id,
                        "supporting_finding_refs": list(dict.fromkeys([*current.supporting_finding_refs, finding.finding_id])),
                        "evidence_refs": _bounded_refs([*current.evidence_refs, *finding.evidence_refs, current.assessment_id]),
                    })
                    await self._emit_assessment(revision, f"{session_id}:{driver_num}", chain="STRATEGY")

                latency = (time.perf_counter() - t0) * 1000.0
                self.record_outcome("FINDING_EMITTED", latency_ms=latency)
                return

            if finding.finding_type == "PIT_WINDOW_OPPORTUNITY":
                await self._publish_superseding_strategy_assessment(driver_num, finding)

                latency = (time.perf_counter() - t0) * 1000.0
                self.record_outcome("FINDING_EMITTED", latency_ms=latency)
                return

            latency = (time.perf_counter() - t0) * 1000.0
            self.record_outcome("NO_FINDING", latency_ms=latency)

        except Exception as e:
            latency = (time.perf_counter() - t0) * 1000.0
            self.record_outcome("FAILED", latency_ms=latency)
            logger.error("ConsequenceFusionEngine error fusing finding: %s", e, exc_info=True)
            raise

    @staticmethod
    def _chain_of(finding_type: str | None) -> str:
        return "PACE" if finding_type in {"PACE_DEVIATION", "VEHICLE_ANOMALY"} else "STRATEGY"

    @staticmethod
    def _revision_id(session_id: str, driver_number: int, chain: str, version: int) -> str:
        return f"impact-{session_id}-{driver_number}-{chain.lower()}-v{version}"

    def _build_provisional_v1(self, driver_number: int, finding: Finding) -> Assessment:
        assessment_id = self._revision_id(finding.session_id, driver_number, "STRATEGY", 1)
        return Assessment(
            assessment_id=assessment_id,
            assessment_version=1,
            session_id=finding.session_id,
            run_id=finding.run_id,
            as_of_event_time=finding.as_of_event_time,
            trigger={"type": finding.finding_type, "event_id": finding.trigger_event_id},
            subject=Subject(driver_number=driver_number),
            impact=Impact(
                summary=f"Neutralisation deployed; car #{driver_number} exposed to pit-window delta opportunity.",
                observed_changes=["Neutralisation delta active across track segments"],
                inferred_effects=["Relative pit lane transit cost compressed"],
                forecast=Forecast(
                    horizon_laps=2,
                    position_delta_range=(0, 1),
                    status=FindingStatus.PROVISIONAL,
                ),
                alternatives=["Awaiting specialist tyre degradation & integrity convergence"],
            ),
            supporting_finding_refs=[finding.finding_id],
            data_coverage=self._coverage(finding.session_id, driver_number),
            uncertainty={
                "calibration_status": "PROVISIONAL_SINGLE_SOURCE",
                "strategy_pending": True,
                "confidence_basis": "unavailable",
                "evidence_coverage": None,
                "integrity_reasons": [],
                "conflicts": self._detect_conflicts(finding.session_id, driver_number, finding),
            },
            status=FindingStatus.PROVISIONAL,
            supersedes_assessment_id=None,
            evidence_refs=list(finding.evidence_refs),
        )

    async def _emit_assessment(self, assessment: Assessment, routing_key: str, chain: str | None = None) -> None:
        self.emitted_findings += 1
        if assessment.supersedes_assessment_id:
            mark_superseded(self.assessment_history, assessment.supersedes_assessment_id)
        self._record_output_finding_id(assessment.assessment_id)
        dn = assessment.subject.driver_number
        if dn is not None:
            self.latest_assessments[dn] = assessment
            self._scoped_assessments[(assessment.session_id, dn)] = assessment
            self._chain_heads[(assessment.session_id, dn, chain or self._chain_of(assessment.trigger.get("type")))] = assessment
        if not any(a.assessment_id == assessment.assessment_id for a in self.assessment_history):
            self.assessment_history.append(assessment)
        await self.bus.publish(self.output_topic, routing_key, assessment)
        try:
            from pulse.state.store import get_state_store
            get_state_store().record_assessment(assessment)
        except Exception as e:
            logger.warning("Failed to record assessment %s in state store: %s", assessment.assessment_id, e)

    async def _reevaluate_after_alert(self, session_id: str, scope: Mapping[str, Any], alert: Finding) -> int:
        """Rebuild each current card in the alert's scope from its source finding; emit a superseding version only
        when the status changes. Cards are built before their laps' SIA decisions seal, so without this a late
        DEGRADED would never reject the card it invalidates."""
        drv = scope.get("driver_id")
        emitted = 0
        for (sid, dn, _chain), src in list(self._assessment_source.items()):
            if sid != session_id or (drv is not None and str(dn) != str(drv)):
                continue
            if src.finding_type == "PIT_WINDOW_OPPORTUNITY":
                emitted += await self._publish_superseding_strategy_assessment(dn, src, reeval=alert)
            else:
                emitted += await self._publish_pace_consequence_assessment(dn, src, reeval=alert)
        return emitted

    async def _emit_or_skip(self, assessment: Assessment, previous: Assessment | None, source: Finding, reeval: Finding | None) -> int:
        if reeval is not None:
            if previous is None or assessment.status == previous.status:
                return 0
            as_of = assessment.as_of_event_time
            try:
                as_of = max(as_of, reeval.as_of_event_time)
            except TypeError:
                as_of = reeval.as_of_event_time
            assessment = assessment.model_copy(update={
                "trigger": {"type": "SIA_REEVALUATION", "finding_id": reeval.finding_id, "source_finding_id": source.finding_id},
                "as_of_event_time": as_of,
            })
        dn = assessment.subject.driver_number
        chain = self._chain_of(source.finding_type)
        if dn is not None:
            self._assessment_source[(source.session_id, dn, chain)] = source
        await self._emit_assessment(assessment, f"{source.session_id}:{dn}", chain=chain)
        return 1

    async def _publish_provisional_v1(self, driver_number: int, finding: Finding) -> None:
        self._assessment_source.pop((finding.session_id, driver_number, "STRATEGY"), None)
        assessment = self._build_provisional_v1(driver_number, finding)
        await self._emit_assessment(assessment, f"{finding.session_id}:{driver_number}", chain="STRATEGY")

    async def _publish_superseding_strategy_assessment(self, driver_number: int, strat_finding: Finding, reeval: Finding | None = None) -> int:
        previous = self._chain_heads.get((strat_finding.session_id, driver_number, "STRATEGY"))
        version = previous.assessment_version + 1 if previous else 1
        supersedes_id = previous.assessment_id if previous else None
        assessment_id = self._revision_id(strat_finding.session_id, driver_number, "STRATEGY", version)

        r = typed_result(strat_finding)
        saving = r.net_time_saving_sec
        unc = r.uncertainty_sec
        stint_age = r.stint_age_current
        compound = r.target_compound or "UNKNOWN"
        reentry = r.reentry_window or "UNMEASURED"
        cal_status = r.calibration_status or "PRIOR_UNMEASURED"
        mode = r.neutralisation_mode or "NEUTRALISATION"
        driver_label = self._driver_label(strat_finding.session_id, driver_number)

        conflicts = self._detect_conflicts(strat_finding.session_id, driver_number, strat_finding)
        if saving is None or unc is None:
            conflicts.append("UNCERTAINTY_UNKNOWN")
        resolved_status, recommendation, confirmation_basis = self._classify_v2_status(
            strat_finding.session_id, driver_number, strat_finding, conflicts
        )

        age_phrase = f"{stint_age} laps on {compound} target" if stint_age is not None else f"stint age unmeasured, target compound {compound}"
        headline = f"{driver_label} pit window opens under {mode} neutralisation"
        if saving is None:
            delta_phrase = "an unmeasured"
        elif unc is None:
            delta_phrase = f"{saving:.1f}s (uncertainty unknown)"
        else:
            delta_phrase = f"{saving:.1f}s (+/- {unc:.1f}s)"
        narrative = (
            f"{mode} neutralisation yields {delta_phrase} pit-stop delta ({cal_status}). "
            f"Current state: {age_phrase}; projected re-entry: {reentry}. Status: {resolved_status.value}."
        )

        all_evidence = list(strat_finding.evidence_refs)
        if previous:
            all_evidence.append(previous.assessment_id)

        gap_range = (round(saving - unc, 2), round(saving + unc, 2)) if saving is not None and unc is not None else None

        assessment = Assessment(
            assessment_id=assessment_id,
            assessment_version=version,
            session_id=strat_finding.session_id,
            run_id=strat_finding.run_id,
            as_of_event_time=strat_finding.as_of_event_time,
            trigger={"type": "PIT_WINDOW_STRATEGY_CONVERGENCE", "finding_id": strat_finding.finding_id},
            subject=Subject(driver_number=driver_number),
            impact=Impact(
                summary=headline,
                observed_changes=[
                    f"{mode} neutralisation active",
                    f"{delta_phrase} pit-stop delta evaluated ({cal_status})",
                ],
                inferred_effects=[
                    narrative,
                    f"Projected re-entry: {reentry}",
                ],
                forecast=Forecast(
                    horizon_laps=2,
                    position_delta_range=(0, 0),
                    gap_delta_seconds_range=gap_range,
                    status=resolved_status,
                ),
                alternatives=[
                    "Hold track position if neutralisation ends prior to pit entry",
                    *([f"Resolve conflict: {conflicts[0]}"] if conflicts else []),
                ],
            ),
            supporting_finding_refs=[f.finding_id for f in self._buf(strat_finding.session_id, driver_number)],
            data_coverage={
                **self._coverage(strat_finding.session_id, driver_number),
                "strategy": Completeness.COMPLETE if "EMPIRICAL" in cal_status else Completeness.PARTIAL,
            },
            uncertainty={
                "calibration_status": cal_status,
                "confirmation_basis": confirmation_basis,
                "uncertainty_sec": unc,
                "tactical_recommendation": recommendation,
                "conflicts": conflicts,
                **self._integrity_summary(strat_finding.session_id, driver_number, strat_finding, conflicts),
            },
            status=resolved_status,
            supersedes_assessment_id=supersedes_id,
            evidence_refs=_bounded_refs(all_evidence),
        )
        return await self._emit_or_skip(assessment, previous, strat_finding, reeval)

    async def _publish_pace_consequence_assessment(self, driver_number: int, finding: Finding, reeval: Finding | None = None) -> int:
        existing = self._chain_heads.get((finding.session_id, driver_number, "PACE"))
        version = 1 if not existing else existing.assessment_version + 1
        assessment_id = self._revision_id(finding.session_id, driver_number, "PACE", version)

        r = typed_result(finding)
        pace_delta = r.pace_delta_sec
        unc = r.baseline_uncertainty_sec
        clean_air = r.clean_air
        in_traffic = clean_air is False
        driver_label = self._driver_label(finding.session_id, driver_number)
        bstatus = r.baseline_status or "UNKNOWN"
        classification = r.classification or "PACE_DEVIATION"
        conflicts = self._detect_conflicts(finding.session_id, driver_number, finding)
        clean_air_status = r.clean_air_status or (
            CleanAirStatus.CLEAN_AIR_CONFIRMED.value
            if clean_air is True
            else (CleanAirStatus.TRAFFIC_AFFECTED.value if clean_air is False else CleanAirStatus.CLEAN_AIR_UNKNOWN.value)
        )

        if any(c.startswith("SIA_INTEGRITY_DEGRADED") or c == "CONTRADICTING_EVIDENCE_REJECTED" for c in conflicts):
            pace_status = FindingStatus.REJECTED
            rec = "REJECTED_INTEGRITY_BREACH"
        elif (
            finding.interpretation == Interpretation.OBSERVED
            and not conflicts
            and clean_air_status != CleanAirStatus.CLEAN_AIR_UNKNOWN.value
        ):
            pace_status = FindingStatus.OBSERVED
            rec = "OBSERVED_MONITOR_GAP"
        elif (
            not conflicts
            and bstatus == "STINT_ROLLING_CALIBRATED"
            and self._has_positive_corroboration(finding.session_id, driver_number, finding)[0]
        ):
            pace_status = FindingStatus.CONFIRMED
            rec = "CONFIRMED_MONITOR_GAP"
        else:
            pace_status = FindingStatus.PROVISIONAL
            rec = "HOLD_VERIFY_INTEGRITY" if any(c.startswith(_SIA_BLOCKING_PREFIXES) for c in conflicts) else "MONITOR_GAP"

        if isinstance(pace_delta, (int, float)):
            delta_str = f"{pace_delta:+.2f}s/lap vs causal baseline"
            # Signed (P-4): a slower lap (delta > 0) loses time, a faster one gains it.
            gain = -float(pace_delta)
            gap_range = (round(gain - unc, 2), round(gain + unc, 2)) if unc is not None else None
        else:
            delta_str = f"baseline {bstatus} (cold start)"
            gap_range = None

        narrative = (
            f"{driver_label} impeded in traffic ({delta_str}); pitting prematurely risks traffic release."
            if in_traffic
            else f"{driver_label} recorded {classification} ({delta_str})."
        )
        summary = (
            f"{driver_label} exposed to dirty air traffic congestion"
            if in_traffic
            else f"{driver_label} pace deviation ({classification})"
        )

        evidence = list(finding.evidence_refs)
        if existing:
            evidence.append(existing.assessment_id)

        assessment = Assessment(
            assessment_id=assessment_id,
            assessment_version=version,
            session_id=finding.session_id,
            run_id=finding.run_id,
            as_of_event_time=finding.as_of_event_time,
            trigger={"type": finding.finding_type, "finding_id": finding.finding_id},
            subject=Subject(driver_number=driver_number),
            impact=Impact(
                summary=summary,
                observed_changes=[
                    f"Pace residual: {delta_str}",
                    f"Clean air status: {clean_air_status}",
                ],
                inferred_effects=[
                    narrative,
                    f"Baseline calibration: {bstatus}",
                ],
                forecast=Forecast(
                    horizon_laps=2,
                    position_delta_range=(-1, 0) if in_traffic else (0, 0),
                    gap_delta_seconds_range=gap_range,
                    status=pace_status,
                ),
                alternatives=["Hold track position until gap ahead opens" if in_traffic else "Monitor clean-air lap trend"],
            ),
            supporting_finding_refs=[f.finding_id for f in self._buf(finding.session_id, driver_number)],
            data_coverage={
                **self._coverage(finding.session_id, driver_number),
                "vehicle_response": (
                    Completeness.MISSING
                    if self._finding_missing_telemetry(finding)
                    else (Completeness.COMPLETE if isinstance(pace_delta, (int, float)) and clean_air_status != CleanAirStatus.CLEAN_AIR_UNKNOWN.value else Completeness.PARTIAL)
                ),
            },
            uncertainty={
                "calibration_status": bstatus,
                "clean_air_status": clean_air_status,
                "uncertainty_sec": unc,
                # The observation stands; only the forecast interval is unknown without an uncertainty.
                "forecast_interval": "KNOWN" if gap_range is not None else "UNKNOWN",
                "tactical_recommendation": rec,
                "conflicts": conflicts,
                **self._integrity_summary(finding.session_id, driver_number, finding, conflicts),
            },
            status=pace_status,
            supersedes_assessment_id=existing.assessment_id if existing else None,
            evidence_refs=_bounded_refs(evidence),
        )
        return await self._emit_or_skip(assessment, existing, finding, reeval)
