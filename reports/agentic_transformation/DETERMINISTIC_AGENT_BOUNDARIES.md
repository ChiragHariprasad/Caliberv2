# Deterministic Agent Boundaries (Phase 4)

## Rules
1. A1–A6 stay deterministic. Nothing under `pulse/analyst/` or `pulse/llm/` is called by an agent, the bus, Fusion or SIA.
2. The Race Analyst reads deterministic state through one class only: `pulse.analyst.access.AnalystDataAccess`. It exposes getters that return deep copies. It never exposes a mutator, raw ledger, DB handle, WAL, filesystem path or network client.
3. Tools read an immutable `EvidenceSnapshot` built from `AnalystDataAccess` at request time (`pulse/analyst/snapshot.py`). They never call the access layer while answering.
4. The import boundary is enforced by `tests/test_analyst_boundary.py`:
   - `pydantic_ai`/`groq` may only be imported in `pulse/llm/` and `pulse/analyst/engine/llm.py`.
   - `pulse.analyst` may not import a mutating PULSE/SIA API.

## Authoritative source per analyst capability

| Capability (tool) | Authoritative code read through `AnalystDataAccess` | Status |
|---|---|---|
| session summary / metadata / race status | `StateStore.get_session()`, `pulse.sessions.registry.get_session_by_id`, `IntegrityAgent.get_summary()` | supported |
| race-control timeline / event window | `StateStore.get_timeline()`, `StateStore.get_official_notices()` | supported (text returned as `untrusted_text`) |
| driver state | `StateStore.get_drivers()` (projector `DriverState`) | supported |
| driver lap history / pace | A3 `PACE_DEVIATION` findings in `StateStore.findings` | supported (as recorded findings; no recomputation) |
| compare driver pace | two drivers' A3 findings at `as_of`; interval status from `baseline_status` | supported |
| stints / degradation | A4 `DEGRADATION_ANALYSIS` findings | supported |
| pit window | A4 `PIT_WINDOW_OPPORTUNITY` findings (assumptions, `calibration_status`) | supported |
| neutralisation impact | A1 `DRIVER_EVENT_EXPOSURE` / `RACE_EVENT_LIFECYCLE` findings | supported |
| driver assessment / history / explain status | `StateStore.get_assessments()`, `assessment_history`, Fusion `integrity_reasons` carried in assessment uncertainty | supported |
| SIA verdict / explain / history | `IntegrityAgent.get_all_verdicts()`, `get_verdict_history()`, `explain_verdict()` | supported |
| provenance / chain verification | `IntegrityAgent.verify_chains()`, verdict `witnesses`/`evidence` fields | supported |
| compare driver laps (per-sector) | no per-lap sector store in authoritative code | `NOT_SUPPORTED_BY_EXISTING_CODE` |
| telemetry traces (speed/throttle) | `StateStore.get_driver_telemetry()` holds only the latest sample, not a history | partial: latest only |
| traffic impact | A3 clean-air classification inside `PACE_DEVIATION` results | via pace findings; no separate calculation |

Gaps are recorded in `TOOL_REGISTRY_SPECIFICATION.md`. No gap is filled by new analyst modelling. The analyst does compute descriptive statistics over recorded values: `compare_driver_pace` takes the mean of recorded green-flag lap times over the laps both drivers completed (traffic-affected laps included, and stated in the output `method`). This was corrected after the phase 4–6 review, which found the earlier sentence untrue.
