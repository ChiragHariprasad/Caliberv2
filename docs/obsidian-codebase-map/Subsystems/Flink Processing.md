---
subsystem: Flink Processing
package: main/backend/pulse/stream/flink/ & main/docker/flink/
file_count: 5
tags:
  - subsystem
---

# Flink Processing

> Apache Flink 1.18.1 SQL canonical normalizer job (`pulse-canonical-normalizer-v3`), REST lifecycle manager & connector JAR.

- **Canonical Location:** `main/backend/pulse/stream/flink/` & `main/docker/flink/`
- **Total Mapped Artifacts:** 5 ({'MAIN': 4, 'LEGACY': 1})
- **Navigation:** [[00 - Start Here]] · [[02 - System Architecture]] · [[Canvas/Master Architecture.canvas]] · [[Canvas/Kafka and Flink Streaming Graph.canvas]]

## Architecture & Runtime Behavior

- `docker-compose.kafka.yml` runs `flink-jobmanager` (`:8081`) and `flink-taskmanager` (`4` slots, `parallelism.default: 2`) mounting `./main/docker/flink/lib/flink-sql-connector-kafka-3.1.0-1.18.jar`.
- [[Files/Backend/pulse/stream/flink/manager.py|manager.py]] queries Flink REST (`:8081`) via [[Files/Backend/pulse/stream/flink/client.py|client.py]] at backend startup in `KAFKA` mode and ensures `pulse-canonical-normalizer-v3` (`normalizer_job.sql`) is running.
- `normalizer_job.sql` reads the `9` raw `pulse.raw.*` topics (`latest-offset`), deduplicates per `event_id` via `proc_time` (`5`-minute state TTL), and writes `5` canonical `pulse.norm.*` **`upsert-kafka` sinks keyed by `event_id`** (scattering per-driver partitions downstream of Flink).

```mermaid
flowchart LR
    RAW["9 pulse.raw.* Topics"] --> FLINK["Flink 1.18.1 SQL\nnormalizer_job.sql (4 Task Slots)"]
    FLINK -->|"proc_time ROW_NUMBER=1\nkey=event_id"| NORM["5 pulse.norm.* Upsert Topics"]
```

## Component Inventory

| File Note | Classification | Category | Size |
|---|---|---|---|
| [[Files/Backend/pulse/stream/flink/jobs/normalizer_job.sql|main/backend/pulse/stream/flink/jobs/normalizer_job.sql]] | `MAIN` | Source | 13,008 B |
| [[Files/Backend/pulse/stream/flink/manager.py|main/backend/pulse/stream/flink/manager.py]] | `MAIN` | Source | 5,585 B |
| [[Files/Backend/pulse/stream/flink/client.py|main/backend/pulse/stream/flink/client.py]] | `MAIN` | Source | 7,151 B |
| [[Files/Docker/flink/lib/flink-sql-connector-kafka-3.1.0-1.18.jar|main/docker/flink/lib/flink-sql-connector-kafka-3.1.0-1.18.jar]] | `MAIN` | Binary Dependency | 5,596,853 B |
| [[Files/Legacy/archived_scripts/flink_test.sql|legacy/archived_scripts/flink_test.sql]] | `LEGACY` | Legacy SQL | 462 B |
