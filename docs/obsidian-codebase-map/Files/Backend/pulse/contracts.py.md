---
file_id: F0040
path: main/backend/pulse/contracts.py
pre_move_path: backend/pulse/contracts.py
classification: MAIN
subsystem: Backend API & App
category: Source
sha256: 14b1abaa1b39ae99c349e523a4a9fb8c3ffe8ecffa8b9a2e0afbe4e6917a39fd
git_status: tracked
size_bytes: 6108
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/backend/pulse/contracts.py`

> **Summary:** Active backend application, package config, tests, or contract ledger

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0040` | VERIFIED |
| **Current Path** | `main/backend/pulse/contracts.py` | VERIFIED |
| **Pre-Move Path** | `backend/pulse/contracts.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/PULSE Backend]] (Backend API & App) | VERIFIED |
| **Size** | 6,108 bytes | VERIFIED |
| **SHA-256** | `14b1abaa1b39ae99c349e523a4a9fb8c3ffe8ecffa8b9a2e0afbe4e6917a39fd` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active backend application, package config, tests, or contract ledger

## Purpose, Data Contracts & Runtime Role

- **Purpose:** Defines canonical Pydantic v2 models (`PulseModel`) and epistemic enums shared across producers, Flink sinks, agents, replay, and REST responses.
- **Key Enums & Schemas:** `RunMode` (`SIMULATED|REPLAY|LIVE`), `FindingStatus` (`OBSERVED|PROVISIONAL|CONFIRMED|REJECTED|SUPERSEDED|UNRESOLVED|WITHDRAWN`), `CleanAirStatus` (`CLEAN_AIR_CONFIRMED|TRAFFIC_AFFECTED|CLEAN_AIR_UNKNOWN`), `Interpretation`, `Completeness`, `UnitValidation`, `EventEnvelope`, `Finding`, `Assessment`, `DriverState`, `RunRecord`, `PipelineHealth`.
- **Importance:** Enforces schema consistency and prevents silent promotion or fabricated telemetry across ingestion, replay, and fusion.
- **Related Diagrams:** [[Canvas/Master Architecture.canvas]] · [[Canvas/Complete Data Lifecycle.canvas]] · [[Canvas/Multi-Agent Architecture.canvas]]

## Code Surface & Environment

- **Classes / Types:** `RunMode`, `Interpretation`, `Completeness`, `UnitValidation`, `FindingStatus`, `CleanAirStatus`, `RunStatus`, `PulseModel`, `SourceRef`, `RunContext`, `SessionRef`, `EventTime`, `Subject`, `Quality`, `EventEnvelope`, `Finding`, `Forecast`, `Impact`, `Assessment`, `DriverState`
- **Top-Level Functions / Exports:** `utc_now`
- **External / Stdlib Packages:** `__future__`, `datetime`, `enum`, `pydantic`, `typing`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **VERIFIED_BY** -> [[Files/Backend/tests/test_baseline_comparison.py|main/backend/tests/test_baseline_comparison.py]] (`VERIFIED` — Test module main/backend/tests/test_baseline_comparison.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_circuits_and_operations.py|main/backend/tests/test_circuits_and_operations.py]] (`VERIFIED` — Test module main/backend/tests/test_circuits_and_operations.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_contracts.py|main/backend/tests/test_contracts.py]] (`VERIFIED` — Test module main/backend/tests/test_contracts.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_fault_injection.py|main/backend/tests/test_fault_injection.py]] (`VERIFIED` — Test module main/backend/tests/test_fault_injection.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_fusion.py|main/backend/tests/test_fusion.py]] (`VERIFIED` — Test module main/backend/tests/test_fusion.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_integrity.py|main/backend/tests/test_integrity.py]] (`VERIFIED` — Test module main/backend/tests/test_integrity.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_multi_agent_pipeline.py|main/backend/tests/test_multi_agent_pipeline.py]] (`VERIFIED` — Test module main/backend/tests/test_multi_agent_pipeline.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_phase10_audit_regressions.py|main/backend/tests/test_phase10_audit_regressions.py]] (`VERIFIED` — Test module main/backend/tests/test_phase10_audit_regressions.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_phase3_contracts_and_integration.py|main/backend/tests/test_phase3_contracts_and_integration.py]] (`VERIFIED` — Test module main/backend/tests/test_phase3_contracts_and_integration.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_phase3_f1_scientific.py|main/backend/tests/test_phase3_f1_scientific.py]] (`VERIFIED` — Test module main/backend/tests/test_phase3_f1_scientific.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_phase4_part_a_session_entry.py|main/backend/tests/test_phase4_part_a_session_entry.py]] (`VERIFIED` — Test module main/backend/tests/test_phase4_part_a_session_entry.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_phase4_reliability.py|main/backend/tests/test_phase4_reliability.py]] (`VERIFIED` — Test module main/backend/tests/test_phase4_reliability.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_phase_h_verification.py|main/backend/tests/test_phase_h_verification.py]] (`VERIFIED` — Test module main/backend/tests/test_phase_h_verification.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_phase_i_scientific_semantics.py|main/backend/tests/test_phase_i_scientific_semantics.py]] (`VERIFIED` — Test module main/backend/tests/test_phase_i_scientific_semantics.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_replay_processing.py|main/backend/tests/test_replay_processing.py]] (`VERIFIED` — Test module main/backend/tests/test_replay_processing.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_simulator.py|main/backend/tests/test_simulator.py]] (`VERIFIED` — Test module main/backend/tests/test_simulator.py imports module)
- **VERIFIED_BY** -> [[Files/SIA/tests/test_sia_durability_and_hardening.py|main/sia_core_v3/tests/test_sia_durability_and_hardening.py]] (`VERIFIED` — Test module main/sia_core_v3/tests/test_sia_durability_and_hardening.py imports module)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/Backend/pulse/agents/base.py|main/backend/pulse/agents/base.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** <- [[Files/Backend/pulse/agents/event_control.py|main/backend/pulse/agents/event_control.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** <- [[Files/Backend/pulse/agents/fusion.py|main/backend/pulse/agents/fusion.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** <- [[Files/Backend/pulse/agents/track_state.py|main/backend/pulse/agents/track_state.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** <- [[Files/Backend/pulse/agents/tyre_strategy.py|main/backend/pulse/agents/tyre_strategy.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** <- [[Files/Backend/pulse/agents/vehicle_response.py|main/backend/pulse/agents/vehicle_response.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** <- [[Files/Backend/pulse/analytics/baseline_comparison.py|main/backend/pulse/analytics/baseline_comparison.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** <- [[Files/Backend/pulse/analytics/pace_and_tyre.py|main/backend/pulse/analytics/pace_and_tyre.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** <- [[Files/Backend/pulse/integrity/agent.py|main/backend/pulse/integrity/agent.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** <- [[Files/Backend/pulse/integrity/bridge.py|main/backend/pulse/integrity/bridge.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** <- [[Files/Backend/pulse/main.py|main/backend/pulse/main.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** <- [[Files/Backend/pulse/replay/controller.py|main/backend/pulse/replay/controller.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** <- [[Files/Backend/pulse/replay/processor.py|main/backend/pulse/replay/processor.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** <- [[Files/Backend/pulse/simulator/runner.py|main/backend/pulse/simulator/runner.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** <- [[Files/Backend/pulse/simulator/scenarios.py|main/backend/pulse/simulator/scenarios.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** <- [[Files/Backend/pulse/state/store.py|main/backend/pulse/state/store.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** <- [[Files/Backend/pulse/stream/normalizer.py|main/backend/pulse/stream/normalizer.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** <- [[Files/Backend/pulse/stream/projections.py|main/backend/pulse/stream/projections.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** <- [[Files/Backend/pulse/testing/orchestrator.py|main/backend/pulse/testing/orchestrator.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_baseline_comparison.py|main/backend/tests/test_baseline_comparison.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_circuits_and_operations.py|main/backend/tests/test_circuits_and_operations.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_contracts.py|main/backend/tests/test_contracts.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_fault_injection.py|main/backend/tests/test_fault_injection.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_fusion.py|main/backend/tests/test_fusion.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_integrity.py|main/backend/tests/test_integrity.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_multi_agent_pipeline.py|main/backend/tests/test_multi_agent_pipeline.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_phase10_audit_regressions.py|main/backend/tests/test_phase10_audit_regressions.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_phase3_contracts_and_integration.py|main/backend/tests/test_phase3_contracts_and_integration.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_phase3_f1_scientific.py|main/backend/tests/test_phase3_f1_scientific.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_phase4_part_a_session_entry.py|main/backend/tests/test_phase4_part_a_session_entry.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_phase4_reliability.py|main/backend/tests/test_phase4_reliability.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_phase_h_verification.py|main/backend/tests/test_phase_h_verification.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_phase_i_scientific_semantics.py|main/backend/tests/test_phase_i_scientific_semantics.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_replay_processing.py|main/backend/tests/test_replay_processing.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_simulator.py|main/backend/tests/test_simulator.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** <- [[Files/Scripts/acquire_historical_race.py|main/scripts/acquire_historical_race.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** <- [[Files/Scripts/benchmark_phase_j_kafka_sustained.py|main/scripts/benchmark_phase_j_kafka_sustained.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** <- [[Files/Scripts/benchmark_pipeline_latency.py|main/scripts/benchmark_pipeline_latency.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** <- [[Files/SIA/tests/test_sia_durability_and_hardening.py|main/sia_core_v3/tests/test_sia_durability_and_hardening.py]] (`VERIFIED` — from pulse.contracts import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
