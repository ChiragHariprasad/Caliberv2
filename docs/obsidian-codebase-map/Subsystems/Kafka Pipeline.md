---
subsystem: Kafka Pipeline
package: main/backend/pulse/stream/
file_count: 16
tags:
  - subsystem
---

# Kafka Pipeline & Live SignalR Ingestion

> 3-broker Kafka KRaft 70-spec cluster (`localhost:19092..19094` / `:29092`), live SignalR (`livetiming.formula1.com`), `DriverSlots` partitioner & `IdempotentVerdictSink` (`data/pulse_verdicts.sqlite`).

- **Canonical Location:** `main/backend/pulse/stream/` (+ root `f1_live.py`, `main/scripts/f1_live_cli.py`)
- **Total Mapped Artifacts:** 16 ({'MAIN': 15, 'LEGACY': 1})
- **Navigation:** [[00 - Start Here]] · [[02 - System Architecture]] · [[Canvas/Kafka and Flink Streaming Graph.canvas]] · [[Canvas/Complete Data Lifecycle.canvas]]

## Key Semantics & Discrepancies

- **Topic Inventory Gap:** `build_topic_catalogue()` lists `70` specs (`41 calibre.* + 29 pulse.*` incl. `pulse.dlq`) while `topics.py` (`ALL_TOPICS`) has `29` topics incl. **`pulse.agent.integrity.findings.v1`**, which is absent from `build_topic_catalogue()` (risks `RF=1 < min.isr=2` auto-creation unless explicitly provisioned).
- **Non-2PC E2E Semantics:** `main.py` runs consumer group `"pulse-backend-normalised-consumer-v2"` (`enable.auto.commit=False`) paired with SQLite `IdempotentVerdictSink` (`data/pulse_verdicts.sqlite`), **without** using `TransactionalProcessor` across SQLite DBs.
- **Live SignalR Integration (`d418732`):** `live_timing.py` + `live_service.py` stream `12` free `PUBLIC_STREAMS` (+ opt-in `.z`) from `livetiming.formula1.com` and emit `RunMode.LIVE` envelopes into `process_replay_event(env, publish=True)`.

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
| [[Files/Backend/pulse/stream/live_service.py|main/backend/pulse/stream/live_service.py]] | `MAIN` | Source | 8,646 B |
| [[Files/Backend/pulse/stream/live_timing.py|main/backend/pulse/stream/live_timing.py]] | `MAIN` | Source | 47,811 B |
| [[Files/Backend/pulse/stream/normalizer.py|main/backend/pulse/stream/normalizer.py]] | `MAIN` | Source | 2,968 B |
| [[Files/Backend/pulse/stream/projections.py|main/backend/pulse/stream/projections.py]] | `MAIN` | Source | 44,782 B |
| [[Files/Datasets/pulse_verdicts.sqlite|data/pulse_verdicts.sqlite]] | `MAIN` | Database | 2,580,480 B |
| [[Files/Root/f1_live.py|f1_live.py]] | `MAIN` | Root Tool | 9,808 B |
| [[Files/Scripts/f1_live_cli.py|main/scripts/f1_live_cli.py]] | `MAIN` | Script | 2,817 B |
| [[Files/Docker/flink/lib/flink-sql-connector-kafka-3.1.0-1.18.jar|main/docker/flink/lib/flink-sql-connector-kafka-3.1.0-1.18.jar]] | `MAIN` | Binary Dependency | 5,596,853 B |
