"""Deterministic tools over the shared PaceTyreModel, the pit simulator, SIA and the evidence store.

Every number an agent may state comes from one of these. They are pure reads of runtime state and
return compact JSON-able dicts (the LLM sees these, never raw event streams).

Groq does not allow tool calling together with strict structured output, so the graph calls the
tools itself (deterministic nodes) and hands their results to the LLM node; the LLM cannot invent
a call or a figure that is not in those results (enforced by pulse.llm.grounding).
"""
from __future__ import annotations

from typing import Any


def _r(x: Any, nd: int = 2) -> Any:
    return round(x, nd) if isinstance(x, float) else x


class RaceTools:
    def __init__(self, *, store: Any, tyre_agent: Any, integrity_agent: Any, session_id: str) -> None:
        self.store = store
        self.tyre = tyre_agent
        self.integrity = integrity_agent
        self.session_id = session_id

    # ------------------------------------------------------------------ tools
    def get_gaps(self, driver: int) -> dict[str, Any]:
        field = self.tyre.pit_sim.field_state(self.session_id)
        me = field.get(driver, {})
        pos = me.get("position")
        behind = next((v for v in field.values() if pos is not None and v.get("position") == pos + 1), {})
        return {"driver": driver, "position": pos, "gap_to_leader_sec": _r(me.get("gap_to_leader_sec")),
                "gap_ahead_sec": _r(me.get("interval_sec")), "gap_behind_sec": _r(behind.get("interval_sec"))}

    def get_tyre_state(self, driver: int) -> dict[str, Any]:
        st = self.tyre.deg_model.get_active_stint(self.session_id, driver)
        deg = self.tyre.deg_model.estimate_degradation(self.session_id, driver)
        return {
            "driver": driver, "compound": st["compound"], "stint_age_laps": st["stint_age"],
            "compounds_used": sorted(set(self.tyre.deg_model.compounds_used(self.session_id, driver) or [])),
            "deg_slope_sec_per_lap": _r(getattr(deg, "slope_sec_per_lap", None), 3),
            "deg_calibration": getattr(deg, "calibration_status", None),
            "laps_remaining": self.tyre.remaining_laps(self.session_id),
        }

    def pit_loss(self, condition: str) -> dict[str, Any]:
        green, active, unc, cal = self.tyre.pit_sim.get_pit_loss_calibration(self.session_id, condition)
        return {"condition": condition, "green_loss_sec": _r(green), "loss_now_sec": _r(active),
                "uncertainty_sec": _r(unc), "calibration": cal}

    def simulate_pit(self, driver: int, condition: str) -> dict[str, Any]:
        s = self.tyre.simulate_pit(self.session_id, driver, condition)
        net, unc = s.get("net_time_saving_sec"), s.get("uncertainty_sec")
        both = isinstance(net, (int, float)) and isinstance(unc, (int, float))
        return {
            "driver": driver, "condition": condition,
            "net_saving_sec": _r(net), "uncertainty_sec": _r(unc),
            # the interval is computed here, so an agent copies it instead of doing arithmetic
            "net_saving_low_sec": round(net - unc, 2) if both else None,
            "net_saving_high_sec": round(net + unc, 2) if both else None,
            "rejoin": s.get("reentry_window"), "rejoin_position": s.get("projected_reentry_pos"),
            "positions_lost_if_pit": s.get("positions_lost_if_pit"),
            "mandatory_stop_pending": (s.get("stint_plan") or {}).get("mandatory_stop_pending"),
            "target_compound": s.get("target_compound"), "calibration": s.get("calibration_status"),
        }

    def get_integrity_verdict(self, driver: int, lap: int | None = None) -> dict[str, Any]:
        """Latest SIA verdict per contract for this driver (and lap, if given)."""
        latest: dict[str, dict[str, Any]] = {}
        for v in self.integrity.get_all_verdicts():
            sc = v.get("scope") or {}
            if sc.get("driver_id") != str(driver) or sc.get("session_id") != self.session_id:
                continue
            lap_n = int(sc["lap_number"]) if str(sc.get("lap_number", "")).isdigit() else -1
            if lap is not None and lap_n > lap:
                continue
            cid = (v.get("contract") or {}).get("id") or "?"
            if cid not in latest or lap_n >= latest[cid]["lap"]:
                latest[cid] = {"lap": lap_n, "state": v.get("integrity_state"), "id": v.get("decision_instance_id"),
                               "finality": v.get("finality_status")}
        states = [x["state"] for x in latest.values()]
        worst = next((s for s in ("VOID", "QUARANTINED", "DEGRADED", "SUSPECT", "UNKNOWN") if s in states), "HEALTHY" if states else "UNKNOWN")
        return {"driver": driver, "worst_state": worst, "by_contract": latest}

    def get_evidence(self, ids: list[str]) -> list[dict[str, Any]]:
        by_id = {f.finding_id: f for f in self.store.findings}
        out = []
        for i in ids:
            f = by_id.get(i)
            if f is not None:
                out.append({"id": i, "type": f.finding_type, "driver": f.subject.driver_number,
                            "status": str(f.assessment_status), "trigger_event": f.trigger_event_id})
        return out
