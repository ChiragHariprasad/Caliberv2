---
file_id: F0016
path: main/backend/pulse/agents/vehicle_response.py
pre_move_path: backend/pulse/agents/vehicle_response.py
classification: MAIN
subsystem: Specialist Agents
category: Source
sha256: 7b9d7644d7948f2c001cde18bb8fe8d81da82a37a9a13fdca1611378051671e5
git_status: tracked
size_bytes: 14631
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/backend/pulse/agents/vehicle_response.py`

> **Summary:** Active backend application, package config, tests, or contract ledger

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0016` | VERIFIED |
| **Current Path** | `main/backend/pulse/agents/vehicle_response.py` | VERIFIED |
| **Pre-Move Path** | `backend/pulse/agents/vehicle_response.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Multi Agent System]] (Specialist Agents) | VERIFIED |
| **Size** | 14,631 bytes | VERIFIED |
| **SHA-256** | `7b9d7644d7948f2c001cde18bb8fe8d81da82a37a9a13fdca1611378051671e5` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active Agent 03 clean-air pace baseline & vehicle telemetry monitor

## Purpose, Algorithm & Runtime Role

- Updates per-car telemetry channels and history buffers; enforces causal `predict_baseline()` prior to `observe_lap()` via [[Files/Backend/pulse/analytics/pace_and_tyre.py|RollingCleanAirPaceEstimator]] (`1.8s` clean-air threshold, `CLEAN_AIR_UNKNOWN` blocks `CONFIRMED`); emits `PACE_DEVIATION` findings to `Agent 05`.
- **Related Diagrams:** [[Canvas/Multi-Agent Architecture.canvas]] · [[Canvas/Verification and Research Evidence.canvas]]

## Code Surface & Environment

- **Classes / Types:** `VehicleResponseAgent`
- **Top-Level Functions / Exports:** None
- **External / Stdlib Packages:** `__future__`, `logging`, `time`, `typing`, `uuid`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/agents/base.py|main/backend/pulse/agents/base.py]] (`VERIFIED` — from pulse.agents.base import ...)
- **IMPORTS** -> [[Files/Backend/pulse/analytics/pace_and_tyre.py|main/backend/pulse/analytics/pace_and_tyre.py]] (`VERIFIED` — from pulse.analytics.pace_and_tyre import ...)
- **IMPORTS** -> [[Files/Backend/pulse/contracts.py|main/backend/pulse/contracts.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** -> [[Files/Backend/pulse/topics.py|main/backend/pulse/topics.py]] (`VERIFIED` — from pulse.topics import ...)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_multi_agent_pipeline.py|main/backend/tests/test_multi_agent_pipeline.py]] (`VERIFIED` — Test module main/backend/tests/test_multi_agent_pipeline.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_phase3_f1_scientific.py|main/backend/tests/test_phase3_f1_scientific.py]] (`VERIFIED` — Test module main/backend/tests/test_phase3_f1_scientific.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_phase4_reliability.py|main/backend/tests/test_phase4_reliability.py]] (`VERIFIED` — Test module main/backend/tests/test_phase4_reliability.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_phase_i_scientific_semantics.py|main/backend/tests/test_phase_i_scientific_semantics.py]] (`VERIFIED` — Test module main/backend/tests/test_phase_i_scientific_semantics.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_replay_processing.py|main/backend/tests/test_replay_processing.py]] (`VERIFIED` — Test module main/backend/tests/test_replay_processing.py imports module)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/Backend/pulse/agents/__init__.py|main/backend/pulse/agents/__init__.py]] (`VERIFIED` — from pulse.agents.vehicle_response import ...)
- **IMPORTS** <- [[Files/Backend/pulse/main.py|main/backend/pulse/main.py]] (`VERIFIED` — from pulse.agents.vehicle_response import ...)
- **IMPORTS** <- [[Files/Backend/pulse/testing/orchestrator.py|main/backend/pulse/testing/orchestrator.py]] (`VERIFIED` — from pulse.agents.vehicle_response import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_multi_agent_pipeline.py|main/backend/tests/test_multi_agent_pipeline.py]] (`VERIFIED` — from pulse.agents.vehicle_response import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_phase3_f1_scientific.py|main/backend/tests/test_phase3_f1_scientific.py]] (`VERIFIED` — from pulse.agents.vehicle_response import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_phase4_reliability.py|main/backend/tests/test_phase4_reliability.py]] (`VERIFIED` — from pulse.agents.vehicle_response import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_phase_i_scientific_semantics.py|main/backend/tests/test_phase_i_scientific_semantics.py]] (`VERIFIED` — from pulse.agents.vehicle_response import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_replay_processing.py|main/backend/tests/test_replay_processing.py]] (`VERIFIED` — from pulse.agents.vehicle_response import ...)
- **IMPORTS** <- [[Files/Scripts/benchmark_phase_j_kafka_sustained.py|main/scripts/benchmark_phase_j_kafka_sustained.py]] (`VERIFIED` — from pulse.agents.vehicle_response import ...)
- **IMPORTS** <- [[Files/Scripts/benchmark_pipeline_latency.py|main/scripts/benchmark_pipeline_latency.py]] (`VERIFIED` — from pulse.agents.vehicle_response import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
