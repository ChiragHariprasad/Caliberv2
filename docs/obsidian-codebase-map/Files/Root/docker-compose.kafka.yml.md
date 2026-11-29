---
file_id: F0263
path: docker-compose.kafka.yml
pre_move_path: docker-compose.kafka.yml
classification: MAIN
subsystem: Configuration & Infra
category: Root Config
sha256: 6b9cb7ea9554d145cfdd2544686a20c0292a5f4bab8a7d7f583f92ca7054eb81
git_status: tracked
size_bytes: 3744
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/root-config
---

# `docker-compose.kafka.yml`

> **Summary:** Repository-root toolchain, Docker Compose, test runner, or environment config

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0263` | VERIFIED |
| **Current Path** | `docker-compose.kafka.yml` | VERIFIED |
| **Pre-Move Path** | `docker-compose.kafka.yml` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Configuration & Infra]] (Configuration & Infra) | VERIFIED |
| **Size** | 3,744 bytes | VERIFIED |
| **SHA-256** | `6b9cb7ea9554d145cfdd2544686a20c0292a5f4bab8a7d7f583f92ca7054eb81` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Repository-root toolchain, Docker Compose, test runner, or environment config

## Architectural Role & Verified Behaviour

Defines the 6-service Kafka KRaft + Apache Flink Docker Compose stack at repository root:

- `kafka-1`, `kafka-2`, `kafka-3` (`cp-kafka:7.7.0`, host ports `19092..19094`, internal `29092..29094`, `RF=3`, `min.insync.replicas=2`, `unclean.leader.election.enable=false`).
- `kafka-ui` (`v0.7.2`, port `8080`).
- `flink-jobmanager` (port `8081`) and `flink-taskmanager` (`4` task slots, `parallelism.default: 2`), mounting `main/docker/flink/lib/flink-sql-connector-kafka-3.1.0-1.18.jar`.
- **Verified Note:** Does NOT include a `flink-sql-runner` container; `FlinkStreamManager` submits `normalizer_job.sql` dynamically at backend startup.
- **Links:** [[Subsystems/Configuration & Infra]], [[Subsystems/Kafka Pipeline]], [[Subsystems/Flink Processing]], [[Files/Backend/pulse/stream/flink/manager.py]]

## Outgoing Dependencies

- **MOUNTS_JAR** -> [[Files/Docker/flink/lib/flink-sql-connector-kafka-3.1.0-1.18.jar|main/docker/flink/lib/flink-sql-connector-kafka-3.1.0-1.18.jar]] (`VERIFIED` — Path reference matching flink-sql-connector-kafka-3\.1\.0-1\.18\.jar)

## Incoming Dependents & Callers

- None recorded within indexed project-owned files.

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
