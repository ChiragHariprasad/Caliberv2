---
file_id: F0066
path: main/backend/pulse/stream/kafka_io.py
pre_move_path: backend/pulse/stream/kafka_io.py
classification: MAIN
subsystem: Kafka & Flink Streaming
category: Source
sha256: 74a6bdf1fbc1d68bfd4d4173e93c9f2ed60921a45a4a6ea01aa16be987d43eb6
git_status: tracked
size_bytes: 36791
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/backend/pulse/stream/kafka_io.py`

> **Summary:** Centralized Production Kafka IO Layer for CALIBRE / PULSE.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0066` | VERIFIED |
| **Current Path** | `main/backend/pulse/stream/kafka_io.py` | VERIFIED |
| **Pre-Move Path** | `backend/pulse/stream/kafka_io.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Kafka Pipeline]] (Kafka & Flink Streaming) | VERIFIED |
| **Size** | 36,791 bytes | VERIFIED |
| **SHA-256** | `74a6bdf1fbc1d68bfd4d4173e93c9f2ed60921a45a4a6ea01aa16be987d43eb6` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active streaming infrastructure, broker topic catalogue, partition router, and idempotent SQLite sink

## Purpose, Components & Verified Caveats

- **Components:** `build_topic_catalogue(driver_partitions=11)` (`70` `TopicSpec`: `41 calibre.*` + `29 pulse.*` incl. `pulse.dlq`), `DriverSlots` (`SHA-256 % 11` affinity), `CalibreProducer` (`acks="all"`, `gzip` runtime default), `CalibreConsumer` (`read_committed`, DLQ poison routing), `TransactionalProcessor` (present, unused by `main.py`), `IdempotentVerdictSink` (`data/pulse_verdicts.sqlite`), and CLI `--verify`/`--ensure`.
- **Caveats (`DEF-02` / `DEF-08`):** `build_topic_catalogue()` omits `pulse.agent.integrity.findings.v1` from `topics.py`, and `DriverSlots.seed()` is uncalled at runtime.
- **Related Diagrams:** [[Canvas/Kafka and Flink Streaming Graph.canvas]] · [[Canvas/Database and WAL Topology.canvas]] · [[Canvas/CALIBRE Core Relationship Graph.canvas]]

## Code Surface & Environment

- **Classes / Types:** `TopicSpec`, `DriverSlots`, `ProducerStats`, `_DLQMessageProtocol`, `CalibreProducer`, `PoisonRecord`, `RetryableError`, `CalibreConsumer`, `TransformOutput`, `TransactionalProcessor`, `IdempotentVerdictSink`, `UnifiedKafkaBroker`
- **Top-Level Functions / Exports:** `build_topic_catalogue`, `ensure_topics`, `verify_topics`, `_sort_key`, `driver_partition`, `get_driver_slots`, `get_unified_broker`
- **External / Stdlib Packages:** `__future__`, `argparse`, `asyncio`, `collections`, `confluent_kafka`, `dataclasses`, `datetime`, `json`, `logging`, `pathlib`, `pydantic`, `sqlite3`, `sys`, `threading`, `time`, `typing`, `uuid`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/config.py|main/backend/pulse/config.py]] (`VERIFIED` — from pulse.config import ...)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_kafka_integration_t1_t10.py|main/backend/tests/test_kafka_integration_t1_t10.py]] (`VERIFIED` — Test module main/backend/tests/test_kafka_integration_t1_t10.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_kafka_unit.py|main/backend/tests/test_kafka_unit.py]] (`VERIFIED` — Test module main/backend/tests/test_kafka_unit.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_phase_h_verification.py|main/backend/tests/test_phase_h_verification.py]] (`VERIFIED` — Test module main/backend/tests/test_phase_h_verification.py imports module)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/Backend/pulse/api/router.py|main/backend/pulse/api/router.py]] (`VERIFIED` — from pulse.stream.kafka_io import ...)
- **IMPORTS** <- [[Files/Backend/pulse/main.py|main/backend/pulse/main.py]] (`VERIFIED` — from pulse.stream.kafka_io import ...)
- **IMPORTS** <- [[Files/Backend/pulse/stream/kafka_client.py|main/backend/pulse/stream/kafka_client.py]] (`VERIFIED` — from pulse.stream.kafka_io import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_kafka_integration_t1_t10.py|main/backend/tests/test_kafka_integration_t1_t10.py]] (`VERIFIED` — from pulse.stream.kafka_io import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_kafka_unit.py|main/backend/tests/test_kafka_unit.py]] (`VERIFIED` — from pulse.stream.kafka_io import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_phase_h_verification.py|main/backend/tests/test_phase_h_verification.py]] (`VERIFIED` — from pulse.stream.kafka_io import ...)
- **IMPORTS** <- [[Files/CALIBRE/kafka_io.py|main/calibre_core/kafka_io.py]] (`VERIFIED` — from pulse.stream.kafka_io import ...)
- **IMPORTS** <- [[Files/Scripts/benchmark_kafka_production.py|main/scripts/benchmark_kafka_production.py]] (`VERIFIED` — from pulse.stream.kafka_io import ...)
- **IMPORTS** <- [[Files/Scripts/benchmark_kafka_sustained.py|main/scripts/benchmark_kafka_sustained.py]] (`VERIFIED` — from pulse.stream.kafka_io import ...)
- **IMPORTS** <- [[Files/Scripts/benchmark_phase_j_kafka_sustained.py|main/scripts/benchmark_phase_j_kafka_sustained.py]] (`VERIFIED` — from pulse.stream.kafka_io import ...)
- **IMPORTS** <- [[Files/Scripts/benchmark_pipeline_latency.py|main/scripts/benchmark_pipeline_latency.py]] (`VERIFIED` — from pulse.stream.kafka_io import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
