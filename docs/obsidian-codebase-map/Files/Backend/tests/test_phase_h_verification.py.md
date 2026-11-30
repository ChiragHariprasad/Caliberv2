---
file_id: F0104
path: main/backend/tests/test_phase_h_verification.py
pre_move_path: backend/tests/test_phase_h_verification.py
classification: MAIN
subsystem: Verification & Testing
category: Test
sha256: 6645ba41b8e1286f79fcb058ddd275d7f5a180769567736e30480244be6248c7
git_status: tracked
size_bytes: 12756
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/test
---

# `main/backend/tests/test_phase_h_verification.py`

> **Summary:** Phase H Targeted Verification & Hardening Tests.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0104` | VERIFIED |
| **Current Path** | `main/backend/tests/test_phase_h_verification.py` | VERIFIED |
| **Pre-Move Path** | `backend/tests/test_phase_h_verification.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Verification & Testing]] (Verification & Testing) | VERIFIED |
| **Size** | 12,756 bytes | VERIFIED |
| **SHA-256** | `6645ba41b8e1286f79fcb058ddd275d7f5a180769567736e30480244be6248c7` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active backend application, package config, tests, or contract ledger

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `_make_evt`, `test_cross_partition_out_of_order_session_t0_supersession_invariance`, `test_sia_wal_pause_sync_engine_and_crash_restart_recovery`, `test_idempotent_verdict_sink_precheck_and_atomicity`, `test_lifespan_wal_preserved_on_restart_and_cleared_on_reset`, `test_flink_v3_normalizes_telemetry_car_and_session_status`
- **External / Stdlib Packages:** `__future__`, `asyncio`, `confluent_kafka`, `datetime`, `fastapi`, `json`, `pathlib`, `pytest`, `uuid`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/config.py|main/backend/pulse/config.py]] (`VERIFIED` — from pulse.config import ...)
- **IMPORTS** -> [[Files/Backend/pulse/contracts.py|main/backend/pulse/contracts.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** -> [[Files/Backend/pulse/integrity/agent.py|main/backend/pulse/integrity/agent.py]] (`VERIFIED` — from pulse.integrity.agent import ...)
- **IMPORTS** -> [[Files/Backend/pulse/main.py|main/backend/pulse/main.py]] (`VERIFIED` — from pulse.main import ...)
- **IMPORTS** -> [[Files/Backend/pulse/replay/controller.py|main/backend/pulse/replay/controller.py]] (`VERIFIED` — from pulse.replay.controller import ...)
- **IMPORTS** -> [[Files/Backend/pulse/state/store.py|main/backend/pulse/state/store.py]] (`VERIFIED` — from pulse.state.store import ...)
- **IMPORTS** -> [[Files/Backend/pulse/stream/flink/manager.py|main/backend/pulse/stream/flink/manager.py]] (`VERIFIED` — from pulse.stream.flink.manager import ...)
- **IMPORTS** -> [[Files/Backend/pulse/stream/kafka_client.py|main/backend/pulse/stream/kafka_client.py]] (`VERIFIED` — from pulse.stream.kafka_client import ...)
- **IMPORTS** -> [[Files/Backend/pulse/stream/kafka_io.py|main/backend/pulse/stream/kafka_io.py]] (`VERIFIED` — from pulse.stream.kafka_io import ...)
- **IMPORTS** -> [[Files/Backend/pulse/topics.py|main/backend/pulse/topics.py]] (`VERIFIED` — from pulse.topics import ...)

## Incoming Dependents & Callers

- **VERIFIED_BY** <- [[Files/Backend/pulse/config.py|main/backend/pulse/config.py]] (`VERIFIED` — Test module main/backend/tests/test_phase_h_verification.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/contracts.py|main/backend/pulse/contracts.py]] (`VERIFIED` — Test module main/backend/tests/test_phase_h_verification.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/integrity/agent.py|main/backend/pulse/integrity/agent.py]] (`VERIFIED` — Test module main/backend/tests/test_phase_h_verification.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/main.py|main/backend/pulse/main.py]] (`VERIFIED` — Test module main/backend/tests/test_phase_h_verification.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/replay/controller.py|main/backend/pulse/replay/controller.py]] (`VERIFIED` — Test module main/backend/tests/test_phase_h_verification.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/state/store.py|main/backend/pulse/state/store.py]] (`VERIFIED` — Test module main/backend/tests/test_phase_h_verification.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/stream/flink/manager.py|main/backend/pulse/stream/flink/manager.py]] (`VERIFIED` — Test module main/backend/tests/test_phase_h_verification.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/stream/kafka_client.py|main/backend/pulse/stream/kafka_client.py]] (`VERIFIED` — Test module main/backend/tests/test_phase_h_verification.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/stream/kafka_io.py|main/backend/pulse/stream/kafka_io.py]] (`VERIFIED` — Test module main/backend/tests/test_phase_h_verification.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/topics.py|main/backend/pulse/topics.py]] (`VERIFIED` — Test module main/backend/tests/test_phase_h_verification.py imports module)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
