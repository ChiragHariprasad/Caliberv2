---
file_id: F0065
path: main/backend/pulse/stream/kafka_client.py
pre_move_path: backend/pulse/stream/kafka_client.py
classification: MAIN
subsystem: Kafka & Flink Streaming
category: Source
sha256: ba4eae41485edb44d617183bd9a52e87786d9a30622e3a039478bc7898afc1d5
git_status: tracked
size_bytes: 11043
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/backend/pulse/stream/kafka_client.py`

> **Summary:** Unified async Kafka transport backed by calibre kafka_io (`RF=3`, `MIN_ISR=2`, `DriverSlots`).

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0065` | VERIFIED |
| **Current Path** | `main/backend/pulse/stream/kafka_client.py` | VERIFIED |
| **Pre-Move Path** | `backend/pulse/stream/kafka_client.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Kafka Pipeline]] (Kafka & Flink Streaming) | VERIFIED |
| **Size** | 11,043 bytes | VERIFIED |
| **SHA-256** | `ba4eae41485edb44d617183bd9a52e87786d9a30622e3a039478bc7898afc1d5` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active backend application, package config, tests, or contract ledger

## Architectural Role & Verified Behaviour

`kafka_client.py` implements `KafkaBroker` (`get_kafka_broker`), wrapping `aiokafka` and `confluent_kafka` admin/producer/consumer clients behind PULSE's partition-key routing (`_infer_driver_id` across `DriverSlots`, `20` partitions on driver-keyed high-frequency streams) and topic provisioning (`RF=3`, `min.insync.replicas=2`).

- **Links:** [[Subsystems/Kafka Pipeline]], [[Files/Backend/pulse/stream/kafka_io.py]], [[Files/Backend/pulse/stream/bus.py]], [[Files/Backend/pulse/topics.py]]

## Code Surface & Environment

- **Classes / Types:** `KafkaBroker`
- **Top-Level Functions / Exports:** `json_serializer`, `_infer_driver_id`, `get_kafka_broker`
- **External / Stdlib Packages:** `__future__`, `aiokafka`, `asyncio`, `confluent_kafka`, `datetime`, `json`, `logging`, `pydantic`, `threading`, `time`, `typing`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/config.py|main/backend/pulse/config.py]] (`VERIFIED` — from pulse.config import ...)
- **IMPORTS** -> [[Files/Backend/pulse/stream/kafka_io.py|main/backend/pulse/stream/kafka_io.py]] (`VERIFIED` — from pulse.stream.kafka_io import ...)
- **IMPORTS** -> [[Files/Backend/pulse/topics.py|main/backend/pulse/topics.py]] (`VERIFIED` — from pulse.topics import ...)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_fault_injection.py|main/backend/tests/test_fault_injection.py]] (`VERIFIED` — Test module main/backend/tests/test_fault_injection.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_phase4_reliability.py|main/backend/tests/test_phase4_reliability.py]] (`VERIFIED` — Test module main/backend/tests/test_phase4_reliability.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_phase_h_verification.py|main/backend/tests/test_phase_h_verification.py]] (`VERIFIED` — Test module main/backend/tests/test_phase_h_verification.py imports module)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/Backend/pulse/main.py|main/backend/pulse/main.py]] (`VERIFIED` — from pulse.stream.kafka_client import ...)
- **IMPORTS** <- [[Files/Backend/pulse/state/store.py|main/backend/pulse/state/store.py]] (`VERIFIED` — from pulse.stream.kafka_client import ...)
- **IMPORTS** <- [[Files/Backend/pulse/stream/__init__.py|main/backend/pulse/stream/__init__.py]] (`VERIFIED` — from pulse.stream.kafka_client import ...)
- **IMPORTS** <- [[Files/Backend/pulse/stream/bus.py|main/backend/pulse/stream/bus.py]] (`VERIFIED` — from pulse.stream.kafka_client import ...)
- **IMPORTS** <- [[Files/Backend/pulse/testing/orchestrator.py|main/backend/pulse/testing/orchestrator.py]] (`VERIFIED` — from pulse.stream.kafka_client import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_fault_injection.py|main/backend/tests/test_fault_injection.py]] (`VERIFIED` — from pulse.stream.kafka_client import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_phase4_reliability.py|main/backend/tests/test_phase4_reliability.py]] (`VERIFIED` — from pulse.stream.kafka_client import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_phase_h_verification.py|main/backend/tests/test_phase_h_verification.py]] (`VERIFIED` — from pulse.stream.kafka_client import ...)
- **IMPORTS** <- [[Files/Scripts/benchmark_pipeline_latency.py|main/scripts/benchmark_pipeline_latency.py]] (`VERIFIED` — from pulse.stream.kafka_client import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
