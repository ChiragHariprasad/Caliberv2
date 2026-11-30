---
file_id: F0064
path: main/backend/pulse/stream/flink/manager.py
pre_move_path: backend/pulse/stream/flink/manager.py
classification: MAIN
subsystem: Kafka & Flink Streaming
category: Source
sha256: f9e7c6a52a98b29b86b864935d8095618d536ff32342ac892f0c4a4bbe468cff
git_status: tracked
size_bytes: 5585
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/backend/pulse/stream/flink/manager.py`

> **Summary:** Active backend application, package config, tests, or contract ledger

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0064` | VERIFIED |
| **Current Path** | `main/backend/pulse/stream/flink/manager.py` | VERIFIED |
| **Pre-Move Path** | `backend/pulse/stream/flink/manager.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Kafka Pipeline]] (Kafka & Flink Streaming) | VERIFIED |
| **Size** | 5,585 bytes | VERIFIED |
| **SHA-256** | `f9e7c6a52a98b29b86b864935d8095618d536ff32342ac892f0c4a4bbe468cff` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active backend application, package config, tests, or contract ledger

## Purpose, Responsibilities & Runtime Role

- **Purpose:** Manages Flink JobManager lifecycle at `PULSE_FLINK_REST_URL` (`http://127.0.0.1:8081`) in `KAFKA` mode, inspecting running jobs, checkpoints, and vertices via `client.py`, and ensuring `normalizer_job.sql` (`pulse-canonical-normalizer-v3`) is active cleanly on startup.
- **Importance:** Prevents silent streaming hangs when Docker Flink JobManager starts empty before backend initialization.
- **Related Diagrams:** [[Canvas/Kafka and Flink Streaming Graph.canvas]] · [[Canvas/Infrastructure and Execution.canvas]]

## Code Surface & Environment

- **Classes / Types:** `FlinkStreamManager`
- **Top-Level Functions / Exports:** `get_flink_manager`
- **External / Stdlib Packages:** `__future__`, `logging`, `pathlib`, `time`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/stream/flink/client.py|main/backend/pulse/stream/flink/client.py]] (`VERIFIED` — from pulse.stream.flink.client import ...)
- **LOADS_SQL** -> [[Files/Backend/pulse/stream/flink/jobs/normalizer_job.sql|main/backend/pulse/stream/flink/jobs/normalizer_job.sql]] (`VERIFIED` — Path reference matching normalizer_job\.sql)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_fault_injection.py|main/backend/tests/test_fault_injection.py]] (`VERIFIED` — Test module main/backend/tests/test_fault_injection.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_phase3_contracts_and_integration.py|main/backend/tests/test_phase3_contracts_and_integration.py]] (`VERIFIED` — Test module main/backend/tests/test_phase3_contracts_and_integration.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_phase4_reliability.py|main/backend/tests/test_phase4_reliability.py]] (`VERIFIED` — Test module main/backend/tests/test_phase4_reliability.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_phase_h_verification.py|main/backend/tests/test_phase_h_verification.py]] (`VERIFIED` — Test module main/backend/tests/test_phase_h_verification.py imports module)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/Backend/pulse/api/router.py|main/backend/pulse/api/router.py]] (`VERIFIED` — from pulse.stream.flink.manager import ...)
- **IMPORTS** <- [[Files/Backend/pulse/main.py|main/backend/pulse/main.py]] (`VERIFIED` — from pulse.stream.flink.manager import ...)
- **IMPORTS** <- [[Files/Backend/pulse/testing/orchestrator.py|main/backend/pulse/testing/orchestrator.py]] (`VERIFIED` — from pulse.stream.flink.manager import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_fault_injection.py|main/backend/tests/test_fault_injection.py]] (`VERIFIED` — from pulse.stream.flink.manager import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_phase3_contracts_and_integration.py|main/backend/tests/test_phase3_contracts_and_integration.py]] (`VERIFIED` — from pulse.stream.flink.manager import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_phase4_reliability.py|main/backend/tests/test_phase4_reliability.py]] (`VERIFIED` — from pulse.stream.flink.manager import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_phase_h_verification.py|main/backend/tests/test_phase_h_verification.py]] (`VERIFIED` — from pulse.stream.flink.manager import ...)
- **IMPORTS** <- [[Files/Scripts/benchmark_pipeline_latency.py|main/scripts/benchmark_pipeline_latency.py]] (`VERIFIED` — from pulse.stream.flink.manager import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
