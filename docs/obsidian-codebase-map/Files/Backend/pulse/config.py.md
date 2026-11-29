---
file_id: F0039
path: main/backend/pulse/config.py
pre_move_path: backend/pulse/config.py
classification: MAIN
subsystem: Backend API & App
category: Source
sha256: 4ef4e3d7a8b1a0522aa2f250e0de7c3acd708528fc480bfaba83a5ebcbe7d6c1
git_status: tracked
size_bytes: 6654
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/backend/pulse/config.py`

> **Summary:** Active backend application, package config, tests, or contract ledger

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0039` | VERIFIED |
| **Current Path** | `main/backend/pulse/config.py` | VERIFIED |
| **Pre-Move Path** | `backend/pulse/config.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/PULSE Backend]] (Backend API & App) | VERIFIED |
| **Size** | 6,654 bytes | VERIFIED |
| **SHA-256** | `4ef4e3d7a8b1a0522aa2f250e0de7c3acd708528fc480bfaba83a5ebcbe7d6c1` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active backend application, package config, tests, or contract ledger

## Purpose, Configuration & Security Posture

- **Purpose:** Central `Pydantic` `BaseSettings` (`env_prefix="PULSE_"`, loading `.env`, `../.env`, `../../.env`) via cached `get_settings()`.
- **Verified Code Defaults:** `host="127.0.0.1"`, `port=8000`, `transport_mode="KAFKA"`, `kafka_bootstrap_servers="localhost:19092,localhost:19093,localhost:19094"`, `kafka_group_id="pulse-api-v1"`, `driver_partitions=11`, `flink_rest_url="http://127.0.0.1:8081"`, `sia_wal_path="data/sia_ledger.sqlite"`, `max_sse_listeners=64`, `require_control_auth=True`, `groq_enabled=True`, `groq_model="openai/gpt-oss-120b"`.
- **Security Gate:** `validate_security_posture()` fails closed on startup if non-dev `env`, `require_control_auth`, or non-loopback `host` runs with blank/`<16`-char `api_key`, wildcard `*` CORS, or default local CORS externally.
- **Related Diagrams:** [[Canvas/PULSE Backend Dependency Graph.canvas]] · [[Canvas/Infrastructure and Execution.canvas]] · [[Canvas/Database and WAL Topology.canvas]]

## Code Surface & Environment

- **Classes / Types:** `Settings`
- **Top-Level Functions / Exports:** `get_settings`
- **External / Stdlib Packages:** `functools`, `pydantic`, `pydantic_settings`
- **Environment Variable Keys:** `PULSE_*`

## Outgoing Dependencies

- **PERSISTS_TO** -> [[Files/Datasets/sia_ledger.sqlite|data/sia_ledger.sqlite]] (`VERIFIED` — Path reference matching data/sia_ledger\.sqlite)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_api.py|main/backend/tests/test_api.py]] (`VERIFIED` — Test module main/backend/tests/test_api.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_fault_injection.py|main/backend/tests/test_fault_injection.py]] (`VERIFIED` — Test module main/backend/tests/test_fault_injection.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_kafka_integration_t1_t10.py|main/backend/tests/test_kafka_integration_t1_t10.py]] (`VERIFIED` — Test module main/backend/tests/test_kafka_integration_t1_t10.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_phase4_reliability.py|main/backend/tests/test_phase4_reliability.py]] (`VERIFIED` — Test module main/backend/tests/test_phase4_reliability.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_phase_h_verification.py|main/backend/tests/test_phase_h_verification.py]] (`VERIFIED` — Test module main/backend/tests/test_phase_h_verification.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_phase_j_security.py|main/backend/tests/test_phase_j_security.py]] (`VERIFIED` — Test module main/backend/tests/test_phase_j_security.py imports module)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/Backend/pulse/api/router.py|main/backend/pulse/api/router.py]] (`VERIFIED` — from pulse.config import ...)
- **IMPORTS** <- [[Files/Backend/pulse/api/security.py|main/backend/pulse/api/security.py]] (`VERIFIED` — from pulse.config import ...)
- **IMPORTS** <- [[Files/Backend/pulse/intelligence/groq_client.py|main/backend/pulse/intelligence/groq_client.py]] (`VERIFIED` — from pulse.config import ...)
- **IMPORTS** <- [[Files/Backend/pulse/main.py|main/backend/pulse/main.py]] (`VERIFIED` — from pulse.config import ...)
- **IMPORTS** <- [[Files/Backend/pulse/state/store.py|main/backend/pulse/state/store.py]] (`VERIFIED` — from pulse.config import ...)
- **IMPORTS** <- [[Files/Backend/pulse/stream/flink/client.py|main/backend/pulse/stream/flink/client.py]] (`VERIFIED` — from pulse.config import ...)
- **IMPORTS** <- [[Files/Backend/pulse/stream/kafka_client.py|main/backend/pulse/stream/kafka_client.py]] (`VERIFIED` — from pulse.config import ...)
- **IMPORTS** <- [[Files/Backend/pulse/stream/kafka_io.py|main/backend/pulse/stream/kafka_io.py]] (`VERIFIED` — from pulse.config import ...)
- **IMPORTS** <- [[Files/Backend/pulse/testing/orchestrator.py|main/backend/pulse/testing/orchestrator.py]] (`VERIFIED` — from pulse.config import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_api.py|main/backend/tests/test_api.py]] (`VERIFIED` — import pulse.config)
- **IMPORTS** <- [[Files/Backend/tests/test_fault_injection.py|main/backend/tests/test_fault_injection.py]] (`VERIFIED` — from pulse.config import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_kafka_integration_t1_t10.py|main/backend/tests/test_kafka_integration_t1_t10.py]] (`VERIFIED` — from pulse.config import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_phase4_reliability.py|main/backend/tests/test_phase4_reliability.py]] (`VERIFIED` — from pulse.config import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_phase_h_verification.py|main/backend/tests/test_phase_h_verification.py]] (`VERIFIED` — from pulse.config import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_phase_j_security.py|main/backend/tests/test_phase_j_security.py]] (`VERIFIED` — from pulse.config import ...)
- **IMPORTS** <- [[Files/Scripts/benchmark_kafka_production.py|main/scripts/benchmark_kafka_production.py]] (`VERIFIED` — from pulse.config import ...)
- **IMPORTS** <- [[Files/Scripts/benchmark_kafka_sustained.py|main/scripts/benchmark_kafka_sustained.py]] (`VERIFIED` — from pulse.config import ...)
- **IMPORTS** <- [[Files/Scripts/benchmark_pipeline_latency.py|main/scripts/benchmark_pipeline_latency.py]] (`VERIFIED` — from pulse.config import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
