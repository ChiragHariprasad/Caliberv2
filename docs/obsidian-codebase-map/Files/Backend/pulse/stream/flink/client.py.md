---
file_id: F0061
path: main/backend/pulse/stream/flink/client.py
pre_move_path: backend/pulse/stream/flink/client.py
classification: MAIN
subsystem: Kafka & Flink Streaming
category: Source
sha256: 80fc48e55e55f7ba5d70f27cc2f82c1a766a19ad59efc0c1eeb30e4bd2de0e49
git_status: tracked
size_bytes: 7151
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/backend/pulse/stream/flink/client.py`

> **Summary:** Active backend application, package config, tests, or contract ledger

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0061` | VERIFIED |
| **Current Path** | `main/backend/pulse/stream/flink/client.py` | VERIFIED |
| **Pre-Move Path** | `backend/pulse/stream/flink/client.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Kafka Pipeline]] (Kafka & Flink Streaming) | VERIFIED |
| **Size** | 7,151 bytes | VERIFIED |
| **SHA-256** | `80fc48e55e55f7ba5d70f27cc2f82c1a766a19ad59efc0c1eeb30e4bd2de0e49` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active backend application, package config, tests, or contract ledger

## Architectural Role & Verified Behaviour

`flink/client.py` wraps Flink's REST API (`httpx`) to poll cluster/taskmanager/job metrics (`FlinkJobMetrics`) and inspect submitted SQL statement/job status for `FlinkStreamManager` (`http://localhost:8081` by default).

- **Links:** [[Subsystems/Flink Processing]], [[Files/Backend/pulse/stream/flink/manager.py]], [[Files/Backend/pulse/stream/flink/jobs/normalizer_job.sql]]

## Code Surface & Environment

- **Classes / Types:** `FlinkJobMetrics`, `FlinkClient`
- **Top-Level Functions / Exports:** `get_flink_client`
- **External / Stdlib Packages:** `__future__`, `httpx`, `logging`, `os`, `pydantic`, `subprocess`, `tempfile`, `time`, `typing`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/config.py|main/backend/pulse/config.py]] (`VERIFIED` — from pulse.config import ...)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/Backend/pulse/stream/flink/manager.py|main/backend/pulse/stream/flink/manager.py]] (`VERIFIED` — from pulse.stream.flink.client import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
