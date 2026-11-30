---
file_id: F0644
path: main/scripts/benchmark_kafka_sustained.py
pre_move_path: scripts/benchmark_kafka_sustained.py
classification: MAIN
subsystem: Operational Scripts
category: Script
sha256: 28984b28117018a67af4eda0298b7885367db258356923307fa574868314fd41
git_status: tracked
size_bytes: 12314
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/script
---

# `main/scripts/benchmark_kafka_sustained.py`

> **Summary:** Priority E Sustained Kafka+Flink Load, Concurrent Sessions, Skew, Lag, and Memory Benchmark.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0644` | VERIFIED |
| **Current Path** | `main/scripts/benchmark_kafka_sustained.py` | VERIFIED |
| **Pre-Move Path** | `scripts/benchmark_kafka_sustained.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Verification & Testing]] (Operational Scripts) | VERIFIED |
| **Size** | 12,314 bytes | VERIFIED |
| **SHA-256** | `28984b28117018a67af4eda0298b7885367db258356923307fa574868314fd41` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active benchmark, acquisition, documentation guard, or validation script

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `_get_rss_mb`, `_inspect_cluster`, `_inspect_flink`, `_produce_session_stream`, `_run_consumer_lag_and_dedup_recovery`, `main`
- **External / Stdlib Packages:** `__future__`, `concurrent`, `confluent_kafka`, `datetime`, `json`, `pathlib`, `psutil`, `statistics`, `tempfile`, `time`, `typing`, `urllib`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/config.py|main/backend/pulse/config.py]] (`VERIFIED` — from pulse.config import ...)
- **IMPORTS** -> [[Files/Backend/pulse/stream/kafka_io.py|main/backend/pulse/stream/kafka_io.py]] (`VERIFIED` — from pulse.stream.kafka_io import ...)
- **READS_CAPTURE** -> [[Files/Captures/f1-2023-silverstone-race/envelopes.jsonl|captures/f1-2023-silverstone-race/envelopes.jsonl]] (`VERIFIED` — Path reference matching captures/f1-2023-silverstone-race)
- **WRITES_REPORT** -> [[Files/Reports/benchmarks/phase_i_kafka_sustained.json|reports/benchmarks/phase_i_kafka_sustained.json]] (`VERIFIED` — Path reference matching phase_i_kafka_sustained\.json)

## Incoming Dependents & Callers

- None recorded within indexed project-owned files.

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
