# Agent Responsibility Matrix (Phase 4)

Source: `main/backend/pulse/main.py` lifespan wiring (lines ~97–226), agent modules under `pulse/agents/` and `pulse/integrity/`. All paths relative to `main/backend/`.

| Logical group | Agent | Class / file | Inputs (normalised topics, via `main.py` handlers) | Output topic | Owned state | Shared state | Contracts (SIA) | Tests |
|---|---|---|---|---|---|---|---|---|
| 1 Race & Track Intelligence | A1 EventControl | `EventControlAgent` `pulse/agents/event_control.py` | `norm.race_events` | `agent.event_context.findings.v1` | `active_lifecycle`, `active_event_type`, `active_session_id`, `outcomes_count` | none | none (feeds A6 only via the same envelopes) | `test_agents.py`, `test_fault_injection.py`, `test_multi_agent_pipeline.py`, `test_event_accounting.py` |
| 1 | A2 TrackState | `TrackStateAgent` `pulse/agents/track_state.py` | `norm.race_events`, `norm.track_segments` | `agent.track_state.findings.v1` | `sector_states`, `current_weather`, `last_transition` | none | none | `test_agents.py`, `test_multi_agent_pipeline.py` |
| 2 Vehicle & Tyre Intelligence | A3 VehicleResponse | `VehicleResponseAgent` `pulse/agents/vehicle_response.py` | `norm.race_events`, `norm.driver_laps`, `norm.driver_state` | `agent.vehicle_response.findings.v1` | `RollingCleanAirPaceEstimator`, `FuelCompensatedDegradationModel` (owner, `_owns_estimators=True`), per-driver classification/event counts | estimators read by A4 | none | `test_phase3_f1_scientific.py`, `test_phase_i_scientific_semantics.py`, `test_runtime_agent_dispatch.py` |
| 2 | A4 TyreStrategy | `TyreStrategyAgent` `pulse/agents/tyre_strategy.py` | `norm.race_events`, `norm.driver_laps`, `norm.driver_state`, `norm.tyre_stints` | `agent.tyre_strategy.findings.v1` | `PitWindowStrategySimulator`, `_last_deg_emit_count` | reads A3's estimators (`owns_estimators=False`, wired in `main.py`) | none | `test_agents.py`, `test_fusion.py`, `test_phase3_f1_scientific.py` |
| 3 Consequence Fusion | A5 Fusion | `ConsequenceFusionEngine` `pulse/agents/fusion.py` (+ `fusion_state.py`) | all `agent.*.findings.v1` topics (via `agent_finding_handler`) | `intelligence.driver_impact.v1` | `AlertIndex` (scope-keyed SIA alerts), correlation buffers, `_scoped_assessments`, version history (K_VERSIONS=8 after close) | none | consumes SIA decisions (`lap_time`, `driver_position`) by scope | `test_fusion.py`, `test_fusion_state.py`, `test_phase3_integrity_semantics.py`, `test_baseline_comparison.py` |
| 4 Integrity & Evidence | A6 Integrity | `IntegrityAgent` `pulse/integrity/agent.py` (+ `bridge.py`, `contracts.py`) + SIA Core v3 kernel `main/sia_core_v3/sia_core/` | every normalised topic | `agent.integrity.findings.v1` | `IntegrityEngine` (ledger, decision index, hash chains), WAL, admission caches | none | `lap_time`, `sector_time`, `driver_position`, `weather_observation`, `pit_speed`, … (`load_contracts_for_session`) | `test_integrity.py`, `test_phase3_integrity_semantics.py`, `test_phase_h_verification.py`, `main/sia_core_v3/tests/` |
| 5 Race Analyst (new) | — | `pulse/analyst/` | read-only via `AnalystDataAccess` | none (never publishes) | execution/thread stores | none | reads only | `test_analyst_*.py` |

All six deterministic agents also share `BaseAgent` accounting (`EventDisposition`, `assert_accounting`) from `pulse/agents/base.py` (Phase 1).

## Consolidation evaluation (Phase 4 step 2)

| Candidate | Measured duplication | Decision |
|---|---|---|
| A1/A2 shared state | none: disjoint owned state, no shared objects | keep separate |
| A3/A4 estimators | already shared (single instance owned by A3) | keep; no change |
| `_parse_lap_seconds` in A3 and A4 | identical ~10 lines | not consolidated: a 10-line pure helper; moving it buys nothing measurable and couples two independently tested modules |
| A5 vs A6 | different responsibilities; A5 consumes A6 output only through the bus | stay architecturally independent (mandated) |

Result: no class merges, no behaviour change, so no golden diff is required for Phase 4.
