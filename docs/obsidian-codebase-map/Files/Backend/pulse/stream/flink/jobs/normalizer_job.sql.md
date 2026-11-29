---
file_id: F0062
path: main/backend/pulse/stream/flink/jobs/normalizer_job.sql
pre_move_path: backend/pulse/stream/flink/jobs/normalizer_job.sql
classification: MAIN
subsystem: Kafka & Flink Streaming
category: Source
sha256: 2e52b5a382f8d588dd44448fcee41f075bb77545e91bd70f4874649a5a617041
git_status: tracked
size_bytes: 13008
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/backend/pulse/stream/flink/jobs/normalizer_job.sql`

> **Summary:** Active backend application, package config, tests, or contract ledger

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0062` | VERIFIED |
| **Current Path** | `main/backend/pulse/stream/flink/jobs/normalizer_job.sql` | VERIFIED |
| **Pre-Move Path** | `backend/pulse/stream/flink/jobs/normalizer_job.sql` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Kafka Pipeline]] (Kafka & Flink Streaming) | VERIFIED |
| **Size** | 13,008 bytes | VERIFIED |
| **SHA-256** | `2e52b5a382f8d588dd44448fcee41f075bb77545e91bd70f4874649a5a617041` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active backend application, package config, tests, or contract ledger

## Outgoing Dependencies

- None recorded by static/runtime verification.

## Incoming Dependents & Callers

- **LOADS_SQL** <- [[Files/Root/CHANGELOG.md|CHANGELOG.md]] (`VERIFIED` — Path reference matching normalizer_job\.sql)
- **LOADS_SQL** <- [[Files/Documentation/architecture/ARCHITECTURE_HISTORY.md|docs/architecture/ARCHITECTURE_HISTORY.md]] (`VERIFIED` — Path reference matching normalizer_job\.sql)
- **LOADS_SQL** <- [[Files/Documentation/architecture/KAFKA_ARCHITECTURE.md|docs/architecture/KAFKA_ARCHITECTURE.md]] (`VERIFIED` — Path reference matching normalizer_job\.sql)
- **LOADS_SQL** <- [[Files/Backend/pulse/stream/flink/manager.py|main/backend/pulse/stream/flink/manager.py]] (`VERIFIED` — Path reference matching normalizer_job\.sql)
- **SUPERSEDED_BY** <- [[Files/Legacy/archived_scripts/flink_test.sql|legacy/archived_scripts/flink_test.sql]] (`VERIFIED` — Ad-hoc datagen->blackhole test snippet)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
