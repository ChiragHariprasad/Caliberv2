---
file_id: F0102
path: main/backend/tests/test_phase4_reliability.py
pre_move_path: backend/tests/test_phase4_reliability.py
classification: MAIN
subsystem: Verification & Testing
category: Test
sha256: 710da80f730a650af981da2a7cb670164202b9c95211c53fcb4e1a04df9439af
git_status: tracked
size_bytes: 13506
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/test
---

# `main/backend/tests/test_phase4_reliability.py`

> **Summary:** Active backend application, package config, tests, or contract ledger

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0102` | VERIFIED |
| **Current Path** | `main/backend/tests/test_phase4_reliability.py` | VERIFIED |
| **Pre-Move Path** | `backend/tests/test_phase4_reliability.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Verification & Testing]] (Verification & Testing) | VERIFIED |
| **Size** | 13,506 bytes | VERIFIED |
| **SHA-256** | `710da80f730a650af981da2a7cb670164202b9c95211c53fcb4e1a04df9439af` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active backend application, package config, tests, or contract ledger

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `make_envelope`, `test_01_normal_complete_historical_replay`, `test_02_duplicate_event_injection_idempotency`, `test_03_out_of_order_event_replay_temporal_monotonicity`, `test_04_missing_telemetry_explicit_insufficient_data`, `test_05_agent_restart_recovery`, `is_kafka_broker_online`, `test_06_kafka_consumer_restart_recovery`, `test_07_flink_checkpoint_recovery`, `test_08_concurrent_run_isolation`
- **External / Stdlib Packages:** `__future__`, `aiokafka`, `asyncio`, `pytest`, `socket`, `uuid`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/agents/event_control.py|main/backend/pulse/agents/event_control.py]] (`VERIFIED` — from pulse.agents.event_control import ...)
- **IMPORTS** -> [[Files/Backend/pulse/agents/fusion.py|main/backend/pulse/agents/fusion.py]] (`VERIFIED` — from pulse.agents.fusion import ...)
- **IMPORTS** -> [[Files/Backend/pulse/agents/vehicle_response.py|main/backend/pulse/agents/vehicle_response.py]] (`VERIFIED` — from pulse.agents.vehicle_response import ...)
- **IMPORTS** -> [[Files/Backend/pulse/config.py|main/backend/pulse/config.py]] (`VERIFIED` — from pulse.config import ...)
- **IMPORTS** -> [[Files/Backend/pulse/contracts.py|main/backend/pulse/contracts.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** -> [[Files/Backend/pulse/state/store.py|main/backend/pulse/state/store.py]] (`VERIFIED` — from pulse.state.store import ...)
- **IMPORTS** -> [[Files/Backend/pulse/stream/bus.py|main/backend/pulse/stream/bus.py]] (`VERIFIED` — from pulse.stream.bus import ...)
- **IMPORTS** -> [[Files/Backend/pulse/stream/flink/manager.py|main/backend/pulse/stream/flink/manager.py]] (`VERIFIED` — from pulse.stream.flink.manager import ...)
- **IMPORTS** -> [[Files/Backend/pulse/stream/kafka_client.py|main/backend/pulse/stream/kafka_client.py]] (`VERIFIED` — from pulse.stream.kafka_client import ...)
- **IMPORTS** -> [[Files/Backend/pulse/testing/orchestrator.py|main/backend/pulse/testing/orchestrator.py]] (`VERIFIED` — from pulse.testing.orchestrator import ...)
- **IMPORTS** -> [[Files/Backend/pulse/topics.py|main/backend/pulse/topics.py]] (`VERIFIED` — from pulse.topics import ...)

## Incoming Dependents & Callers

- **VERIFIED_BY** <- [[Files/Backend/pulse/agents/event_control.py|main/backend/pulse/agents/event_control.py]] (`VERIFIED` — Test module main/backend/tests/test_phase4_reliability.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/agents/fusion.py|main/backend/pulse/agents/fusion.py]] (`VERIFIED` — Test module main/backend/tests/test_phase4_reliability.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/agents/vehicle_response.py|main/backend/pulse/agents/vehicle_response.py]] (`VERIFIED` — Test module main/backend/tests/test_phase4_reliability.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/config.py|main/backend/pulse/config.py]] (`VERIFIED` — Test module main/backend/tests/test_phase4_reliability.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/contracts.py|main/backend/pulse/contracts.py]] (`VERIFIED` — Test module main/backend/tests/test_phase4_reliability.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/state/store.py|main/backend/pulse/state/store.py]] (`VERIFIED` — Test module main/backend/tests/test_phase4_reliability.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/stream/bus.py|main/backend/pulse/stream/bus.py]] (`VERIFIED` — Test module main/backend/tests/test_phase4_reliability.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/stream/flink/manager.py|main/backend/pulse/stream/flink/manager.py]] (`VERIFIED` — Test module main/backend/tests/test_phase4_reliability.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/stream/kafka_client.py|main/backend/pulse/stream/kafka_client.py]] (`VERIFIED` — Test module main/backend/tests/test_phase4_reliability.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/testing/orchestrator.py|main/backend/pulse/testing/orchestrator.py]] (`VERIFIED` — Test module main/backend/tests/test_phase4_reliability.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/topics.py|main/backend/pulse/topics.py]] (`VERIFIED` — Test module main/backend/tests/test_phase4_reliability.py imports module)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
