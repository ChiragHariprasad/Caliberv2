---
file_id: F0643
path: main/scripts/benchmark_kafka_production.py
pre_move_path: scripts/benchmark_kafka_production.py
classification: MAIN
subsystem: Operational Scripts
category: Script
sha256: fff76eeeac764a1a75c00496928445ed297773560202bd3481ea6823f1bb2f2a
git_status: tracked
size_bytes: 10449
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/script
---

# `main/scripts/benchmark_kafka_production.py`

> **Summary:** Production Kafka Benchmark Suite for CALIBRE / PULSE.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0643` | VERIFIED |
| **Current Path** | `main/scripts/benchmark_kafka_production.py` | VERIFIED |
| **Pre-Move Path** | `scripts/benchmark_kafka_production.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Verification & Testing]] (Operational Scripts) | VERIFIED |
| **Size** | 10,449 bytes | VERIFIED |
| **SHA-256** | `fff76eeeac764a1a75c00496928445ed297773560202bd3481ea6823f1bb2f2a` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active benchmark, acquisition, documentation guard, or validation script

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `load_envelopes`, `run_producer_batch`, `ensure_bench_topic`, `main`
- **External / Stdlib Packages:** `__future__`, `asyncio`, `confluent_kafka`, `datetime`, `json`, `logging`, `math`, `pathlib`, `statistics`, `time`, `typing`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/config.py|main/backend/pulse/config.py]] (`VERIFIED` — from pulse.config import ...)
- **IMPORTS** -> [[Files/Backend/pulse/stream/kafka_io.py|main/backend/pulse/stream/kafka_io.py]] (`VERIFIED` — from pulse.stream.kafka_io import ...)
- **IMPORTS** -> [[Files/Backend/pulse/testing/orchestrator.py|main/backend/pulse/testing/orchestrator.py]] (`VERIFIED` — from pulse.testing.orchestrator import ...)
- **READS_CAPTURE** -> [[Files/Captures/f1-2023-silverstone-race/envelopes.jsonl|captures/f1-2023-silverstone-race/envelopes.jsonl]] (`VERIFIED` — Path reference matching captures/f1-2023-silverstone-race)

## Incoming Dependents & Callers

- None recorded within indexed project-owned files.

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
