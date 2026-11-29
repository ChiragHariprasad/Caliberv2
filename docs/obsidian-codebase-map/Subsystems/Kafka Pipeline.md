---
subsystem: Kafka Pipeline
package: main/backend/pulse/stream/kafka_io.py
file_count: 11
tags:
  - subsystem
---

# Kafka Pipeline

> 3-broker Kafka KRaft 70-topic cluster topology, driver-affine partitioner, idempotent SQLite sink.

- **Canonical Location:** `main/backend/pulse/stream/kafka_io.py`
- **Total Mapped Artifacts:** 11 ({'MAIN': 10, 'LEGACY': 1})
- **Navigation:** [[00 - Start Here]] · [[02 - System Architecture]] · [[Canvas/Master Architecture.canvas]]

## Component Inventory

| File Note | Classification | Category | Size |
|---|---|---|---|
| [[Files/Backend/pulse/stream/__init__.py|main/backend/pulse/stream/__init__.py]] | `MAIN` | Source | 386 B |
| [[Files/Backend/pulse/stream/bus.py|main/backend/pulse/stream/bus.py]] | `MAIN` | Source | 3,640 B |
| [[Files/Backend/pulse/stream/flink/client.py|main/backend/pulse/stream/flink/client.py]] | `MAIN` | Source | 7,151 B |
| [[Files/Backend/pulse/stream/flink/jobs/normalizer_job.sql|main/backend/pulse/stream/flink/jobs/normalizer_job.sql]] | `MAIN` | Source | 13,008 B |
| [[Files/Legacy/archived_scripts/flink_test.sql|legacy/archived_scripts/flink_test.sql]] | `LEGACY` | Legacy SQL | 462 B |
| [[Files/Backend/pulse/stream/flink/manager.py|main/backend/pulse/stream/flink/manager.py]] | `MAIN` | Source | 5,585 B |
| [[Files/Backend/pulse/stream/kafka_client.py|main/backend/pulse/stream/kafka_client.py]] | `MAIN` | Source | 11,043 B |
| [[Files/Backend/pulse/stream/kafka_io.py|main/backend/pulse/stream/kafka_io.py]] | `MAIN` | Source | 36,791 B |
| [[Files/Backend/pulse/stream/normalizer.py|main/backend/pulse/stream/normalizer.py]] | `MAIN` | Source | 2,968 B |
| [[Files/Backend/pulse/stream/projections.py|main/backend/pulse/stream/projections.py]] | `MAIN` | Source | 44,782 B |
| [[Files/Docker/flink/lib/flink-sql-connector-kafka-3.1.0-1.18.jar|main/docker/flink/lib/flink-sql-connector-kafka-3.1.0-1.18.jar]] | `MAIN` | Binary Dependency | 5,596,853 B |
