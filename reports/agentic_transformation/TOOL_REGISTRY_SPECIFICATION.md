# Tool registry specification (Phase 5)

Generated from `pulse/analyst/tools/registry.py` (the live registry) by introspection; regenerate rather than hand-edit.

## Contract

- Each tool is a `ToolSpec(id, description, input_model, handler, evidence_class_ceiling, timeout_s, max_output_bytes, permissions={'read'})`.
- Inputs are strict Pydantic models (`extra=forbid`) of ids, enums and bounded ints only. Driver numbers are checked against the snapshot's driver list (`UNKNOWN_DRIVER`), and laps against `as_of.lap` (`FUTURE_LAP`). No free-form query string reaches data access.
- Every call returns `ToolResult{ok, data, evidence_refs[], integrity_status, evidence_class, warnings, truncated, cursor, artifacts[], error_code, message}`. Errors never raise into the engine.
- `asyncio.wait_for` enforces the timeout, and the handler runs in `asyncio.to_thread`.
- Output is capped at 4 KB, measured as sent: JSON without null fields.
- Pagination, rewritten after the phase 4–6 review:
  - a page always holds at least one item, and the next `cursor` always advances (`None` on the last page);
  - refs tied to items (their id appears in an item) are returned only for the items on the page;
  - context refs are trimmed, then artifacts are dropped, else the result is `OUTPUT_TOO_LARGE`.
  - The earlier version halved items to an empty page and returned a cursor that never moved.
- The evidence class is clamped to the tool's ceiling. `INTEGRITY_VERIFIED` is downgraded unless the cited SIA evidence is HEALTHY.
- Unregistered ids return `UNKNOWN_TOOL`. There is no reflection or dynamic dispatch.
- Untrusted text (race-control messages, decisions, reasons, titles) appears only in `untrusted_text`: control characters and `<>`` are stripped, and it is capped at 240 characters.
- Tools read through `AnalystDataAccess` (read-only methods of StateStore and IntegrityAgent) over an immutable `EvidenceSnapshot`. `tests/test_analyst_boundary.py` checks this statically.

## Implemented tools

| Tool | Inputs (besides `cursor`) | Ceiling | Timeout s | Max bytes | Authoritative source module | Toolsets (intents) |
|---|---|---|---|---|---|---|
| `compare_driver_pace` | `driver_a`, `driver_b`, `last_n_laps`, `lap_from`, `lap_to` | DETERMINISTIC_CALCULATION | 2.0 | 4096 | `pulse.analyst.tools.driver` | DRIVER_PACE |
| `compare_stint_performance` | `driver`, `stint_a`, `stint_b` | DETERMINISTIC_CALCULATION | 2.0 | 4096 | `pulse.analyst.tools.tyre` | STINT_COMPARE |
| `explain_assessment_status` | `driver` | DETERMINISTIC_CALCULATION | 2.0 | 4096 | `pulse.analyst.tools.fusion` | PIT_WINDOW, ASSESSMENT_EXPLAIN |
| `explain_integrity_decision` | `decision_id` | INTEGRITY_VERIFIED | 2.0 | 4096 | `pulse.analyst.tools.integrity` | INTEGRITY_EXPLAIN |
| `get_assessment_history` | `driver` | DETERMINISTIC_CALCULATION | 2.0 | 4096 | `pulse.analyst.tools.fusion` | ASSESSMENT_EXPLAIN |
| `get_clean_air_pace` | `driver` | DIRECT_OBSERVATION | 2.0 | 4096 | `pulse.analyst.tools.vehicle` | DRIVER_PACE |
| `get_driver_assessment` | `driver` | DETERMINISTIC_CALCULATION | 2.0 | 4096 | `pulse.analyst.tools.fusion` | PIT_WINDOW, ASSESSMENT_EXPLAIN |
| `get_driver_lap_history` | `driver`, `lap_from`, `lap_to` | DIRECT_OBSERVATION | 2.0 | 4096 | `pulse.analyst.tools.driver` | DRIVER_PACE, DEGRADATION |
| `get_driver_state` | `driver` | DIRECT_OBSERVATION | 2.0 | 4096 | `pulse.analyst.tools.driver` | DRIVER_PACE |
| `get_driver_stints` | `driver` | DIRECT_OBSERVATION | 2.0 | 4096 | `pulse.analyst.tools.driver` | STINT_COMPARE, DEGRADATION |
| `get_driver_telemetry` | `driver` | DIRECT_OBSERVATION | 2.0 | 4096 | `pulse.analyst.tools.driver` | — |
| `get_evidence_references` | `driver` | DIRECT_OBSERVATION | 2.0 | 4096 | `pulse.analyst.tools.integrity` | EVIDENCE_LOOKUP |
| `get_fusion_findings` | `driver` | DETERMINISTIC_CALCULATION | 2.0 | 4096 | `pulse.analyst.tools.fusion` | ASSESSMENT_EXPLAIN, EVIDENCE_LOOKUP |
| `get_integrity_findings` | `driver` | INTEGRITY_VERIFIED | 2.0 | 4096 | `pulse.analyst.tools.integrity` | SESSION_OVERVIEW, ASSESSMENT_EXPLAIN, INTEGRITY_EXPLAIN |
| `get_neutralisation_impact` | `driver` | DIRECT_OBSERVATION | 2.0 | 4096 | `pulse.analyst.tools.tyre` | PIT_WINDOW, NEUTRALISATION_IMPACT |
| `get_pace_anomaly` | `driver` | DETERMINISTIC_CALCULATION | 2.0 | 4096 | `pulse.analyst.tools.vehicle` | DRIVER_PACE |
| `get_pit_window_assessment` | `driver` | DETERMINISTIC_CALCULATION | 2.0 | 4096 | `pulse.analyst.tools.tyre` | PIT_WINDOW, NEUTRALISATION_IMPACT |
| `get_provenance_chain` | `decision_id` | INTEGRITY_VERIFIED | 2.0 | 4096 | `pulse.analyst.tools.integrity` | INTEGRITY_EXPLAIN, EVIDENCE_LOOKUP |
| `get_race_control_timeline` | — | DIRECT_OBSERVATION | 2.0 | 4096 | `pulse.analyst.tools.session` | SESSION_OVERVIEW, NEUTRALISATION_IMPACT, RACE_CONTROL |
| `get_race_status` | — | DIRECT_OBSERVATION | 2.0 | 4096 | `pulse.analyst.tools.session` | SESSION_OVERVIEW, PIT_WINDOW, NEUTRALISATION_IMPACT, RACE_CONTROL |
| `get_session_event_window` | `lap_from`, `lap_to` | DIRECT_OBSERVATION | 2.0 | 4096 | `pulse.analyst.tools.session` | NEUTRALISATION_IMPACT, RACE_CONTROL |
| `get_session_metadata` | — | DIRECT_OBSERVATION | 2.0 | 4096 | `pulse.analyst.tools.session` | SESSION_OVERVIEW, INTEGRITY_EXPLAIN |
| `get_session_summary` | — | DIRECT_OBSERVATION | 2.0 | 4096 | `pulse.analyst.tools.session` | SESSION_OVERVIEW |
| `get_sia_verdict` | `contract_id`, `driver`, `lap` | INTEGRITY_VERIFIED | 2.0 | 4096 | `pulse.analyst.tools.integrity` | DRIVER_PACE, ASSESSMENT_EXPLAIN, INTEGRITY_EXPLAIN, EVIDENCE_LOOKUP |
| `get_stint_performance` | `driver`, `stint_seq` | DETERMINISTIC_CALCULATION | 2.0 | 4096 | `pulse.analyst.tools.tyre` | STINT_COMPARE, DEGRADATION |
| `get_traffic_impact` | `driver` | DIRECT_OBSERVATION | 2.0 | 4096 | `pulse.analyst.tools.vehicle` | DRIVER_PACE |
| `get_tyre_compound_history` | `driver` | DIRECT_OBSERVATION | 2.0 | 4096 | `pulse.analyst.tools.tyre` | STINT_COMPARE |
| `get_tyre_degradation` | `driver` | DETERMINISTIC_CALCULATION | 2.0 | 4096 | `pulse.analyst.tools.tyre` | STINT_COMPARE, DEGRADATION, PIT_WINDOW |
| `get_uncertainty_details` | `driver` | DETERMINISTIC_CALCULATION | 2.0 | 4096 | `pulse.analyst.tools.integrity` | DRIVER_PACE, DEGRADATION, PIT_WINDOW |
| `get_vehicle_response` | `driver` | DETERMINISTIC_CALCULATION | 2.0 | 4096 | `pulse.analyst.tools.vehicle` | DRIVER_PACE |

Descriptions:

- `compare_driver_pace`: Mean green-flag lap time of two drivers over the same laps (the last N both completed, or every common lap in `lap_from..lap_to`)
- `compare_stint_performance`: Two stints of one driver side by side
- `explain_assessment_status`: Why an assessment is CONFIRMED/PROVISIONAL/REJECTED
- `explain_integrity_decision`: Why an SIA decision has its state
- `get_assessment_history`: All versions of a driver's assessment
- `get_clean_air_pace`: Recorded clean-air laps and their deltas
- `get_driver_assessment`: Latest fused assessment card for a driver
- `get_driver_lap_history`: Recorded lap times, baseline and pace delta per lap
- `get_driver_state`: Position, lap, tyre and status of one driver
- `get_driver_stints`: Stints and compounds observed for one driver
- `get_driver_telemetry`: Latest telemetry sample (no history available)
- `get_evidence_references`: Recent evidence ids for a driver
- `get_fusion_findings`: Agent findings that support the current assessment
- `get_integrity_findings`: Integrity state counts and non-healthy SIA decisions
- `get_neutralisation_impact`: Safety-car/VSC exposure findings for a driver
- `get_pace_anomaly`: Laps A3 classified as non-nominal
- `get_pit_window_assessment`: Latest pit-window evaluation with assumptions and calibration flags
- `get_provenance_chain`: Witnesses, source origins and hash-chain status of one SIA decision
- `get_race_control_timeline`: Race-control events with lap (text is untrusted data)
- `get_race_status`: Current lap, status and last race-control lifecycle event
- `get_session_event_window`: Race-control events within a lap window
- `get_session_metadata`: Registry metadata: event, provenance, declared source origins
- `get_session_summary`: Session, lap, status, leader and integrity overview
- `get_sia_verdict`: SIA verdicts for a contract, optionally one driver/lap
- `get_stint_performance`: Degradation summary of one observed stint
- `get_traffic_impact`: Clean-air vs traffic lap counts and traffic-lap deltas
- `get_tyre_compound_history`: Order of compounds observed for a driver
- `get_tyre_degradation`: Latest fuel-compensated degradation estimate for a driver
- `get_uncertainty_details`: Interval/calibration status behind a driver's pace and pit numbers
- `get_vehicle_response`: Latest lap: time, baseline, delta, clean-air and interval status

## NOT_SUPPORTED_BY_EXISTING_CODE

| Intended tool | Why | What would be needed |
|---|---|---|
| `compare_driver_laps` | no per-lap sector/telemetry history is stored by PULSE | would need a lap-trace store fed by A3 |

No calculation was synthesized for these; `registry.call` returns `error_code=NOT_SUPPORTED_BY_EXISTING_CODE` with the reason.

## Toolsets (each ≤ 10 tools, asserted at import)

| Intent | Tools |
|---|---|
| SESSION_OVERVIEW | `get_session_summary`, `get_session_metadata`, `get_race_status`, `get_integrity_findings`, `get_race_control_timeline` |
| DRIVER_PACE | `get_driver_state`, `get_driver_lap_history`, `compare_driver_pace`, `get_vehicle_response`, `get_clean_air_pace`, `get_traffic_impact`, `get_pace_anomaly`, `get_uncertainty_details`, `get_sia_verdict` |
| STINT_COMPARE | `get_driver_stints`, `get_stint_performance`, `compare_stint_performance`, `get_tyre_compound_history`, `get_tyre_degradation` |
| DEGRADATION | `get_tyre_degradation`, `get_driver_stints`, `get_stint_performance`, `get_uncertainty_details`, `get_driver_lap_history` |
| PIT_WINDOW | `get_pit_window_assessment`, `get_driver_assessment`, `explain_assessment_status`, `get_tyre_degradation`, `get_neutralisation_impact`, `get_uncertainty_details`, `get_race_status` |
| NEUTRALISATION_IMPACT | `get_neutralisation_impact`, `get_race_control_timeline`, `get_session_event_window`, `get_pit_window_assessment`, `get_race_status` |
| RACE_CONTROL | `get_race_control_timeline`, `get_session_event_window`, `get_race_status` |
| ASSESSMENT_EXPLAIN | `get_driver_assessment`, `explain_assessment_status`, `get_assessment_history`, `get_fusion_findings`, `get_sia_verdict`, `get_integrity_findings` |
| INTEGRITY_EXPLAIN | `get_integrity_findings`, `get_sia_verdict`, `explain_integrity_decision`, `get_provenance_chain`, `get_session_metadata` |
| EVIDENCE_LOOKUP | `get_evidence_references`, `get_provenance_chain`, `get_sia_verdict`, `get_fusion_findings` |

## Tests

- `tests/test_analyst_tools.py` covers:
  - every tool against a real Las Vegas replay prefix, with golden values compared to authoritative stores;
  - entity validation, pagination, timeout, the size cap and unknown tools;
  - as-of pinning. The original claim of "no future leakage" was untrue (the phase 4–6 review found later-lap events in pinned views); fixed and covered by `tests/test_analyst_review_fixes.py`;
  - SIA state unchanged by any tool call (`sia_fingerprint`);
  - hostile race-control strings reaching only `untrusted_text`.
- `tests/test_analyst_boundary.py` covers the import and call allowlists and confirms the app imports without an LLM SDK.
- `tests/test_analyst_entities.py` covers intent and entity resolution.
