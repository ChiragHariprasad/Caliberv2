"""Explicit allowlist of analyst tools and per-intent toolsets (≤10 tools each). Nothing else is callable."""
from __future__ import annotations

from types import MappingProxyType
from typing import Any

from pulse.analyst.snapshot import EvidenceSnapshot
from pulse.analyst.tools import driver, fusion, integrity, session, tyre, vehicle
from pulse.analyst.tools.spec import ToolResult, ToolSpec, run_tool

TOOLS: MappingProxyType[str, ToolSpec] = MappingProxyType(
    {t.id: t for mod in (session, driver, tyre, vehicle, fusion, integrity) for t in mod.TOOLS}
)

NOT_SUPPORTED = {
    "compare_driver_laps": "no per-lap sector/telemetry history is stored by PULSE; would need a lap-trace store fed by A3",
}

TOOLSETS: MappingProxyType[str, tuple[str, ...]] = MappingProxyType({
    "SESSION_OVERVIEW": ("get_session_summary", "get_session_metadata", "get_race_status", "get_integrity_findings", "get_race_control_timeline"),
    "DRIVER_PACE": ("get_driver_state", "get_driver_lap_history", "compare_driver_pace", "get_vehicle_response", "get_clean_air_pace",
                    "get_traffic_impact", "get_pace_anomaly", "get_uncertainty_details", "get_sia_verdict"),
    "STINT_COMPARE": ("get_driver_stints", "get_stint_performance", "compare_stint_performance", "get_tyre_compound_history", "get_tyre_degradation"),
    "DEGRADATION": ("get_tyre_degradation", "get_driver_stints", "get_stint_performance", "get_uncertainty_details", "get_driver_lap_history"),
    "PIT_WINDOW": ("get_pit_window_assessment", "get_driver_assessment", "explain_assessment_status", "get_tyre_degradation", "get_neutralisation_impact",
                   "get_uncertainty_details", "get_race_status"),
    "NEUTRALISATION_IMPACT": ("get_neutralisation_impact", "get_race_control_timeline", "get_session_event_window", "get_pit_window_assessment", "get_race_status"),
    "RACE_CONTROL": ("get_race_control_timeline", "get_session_event_window", "get_race_status"),
    "ASSESSMENT_EXPLAIN": ("get_driver_assessment", "explain_assessment_status", "get_assessment_history", "get_fusion_findings", "get_sia_verdict",
                           "get_integrity_findings"),
    "INTEGRITY_EXPLAIN": ("get_integrity_findings", "get_sia_verdict", "explain_integrity_decision", "get_provenance_chain", "get_session_metadata"),
    "EVIDENCE_LOOKUP": ("get_evidence_references", "get_provenance_chain", "get_sia_verdict", "get_fusion_findings"),
})

if not all(len(v) <= 10 and set(v) <= set(TOOLS) for v in TOOLSETS.values()):  # not an assert: must hold under python -O
    raise RuntimeError("toolset references an unknown tool or exceeds 10")


async def call(tool_id: str, snapshot: EvidenceSnapshot, args: dict[str, Any]) -> ToolResult:
    spec = TOOLS.get(tool_id)
    if spec is None and tool_id in NOT_SUPPORTED:
        return ToolResult(tool_id=tool_id, ok=False, error_code="NOT_SUPPORTED_BY_EXISTING_CODE", message=NOT_SUPPORTED[tool_id])
    if spec is None:
        return ToolResult(tool_id=tool_id, ok=False, error_code="UNKNOWN_TOOL", message=f"{tool_id} is not an allowed tool")
    return await run_tool(spec, snapshot, args)
