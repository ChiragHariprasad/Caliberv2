---
file_id: F0705
path: data/pulse_verdicts.sqlite
pre_move_path: null
classification: MAIN
subsystem: Databases & Ledgers
category: Database
sha256: 8fb443c206e1c0f272677e5a189a5e1a0dc87be544d28d396ea5bf17002f2a2a
git_status: tracked
size_bytes: 2580480
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/database
---

# `data/pulse_verdicts.sqlite`

> **Summary:** SQLite WAL idempotency sink storing processed Kafka consumer coordinates `(topic, partition, offset)` (`IdempotentVerdictSink`).

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0705` | VERIFIED |
| **Current Path** | `data/pulse_verdicts.sqlite` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`, committed in `d418732`) | VERIFIED |
| **Subsystem** | [[Subsystems/PULSE Backend]] · [[Subsystems/Kafka Pipeline]] | VERIFIED |
| **Size** | 2,580,480 bytes *(plus `-wal` `4,144,752 B` and `-shm` `32,768 B` sidecars)* | VERIFIED |
| **SHA-256** | `8fb443c206e1c0f272677e5a189a5e1a0dc87be544d28d396ea5bf17002f2a2a` | VERIFIED |

## Schema & Inspected State

- **Table:** `verdicts (topic TEXT, partition INTEGER, offset INTEGER, key TEXT, value TEXT, created_at_utc TEXT, PRIMARY KEY (topic, partition, offset))`
- **Observed Row Count:** **`13,368` rows** (inspected read-only post-`d418732`).

## Dependencies & Runtime Role

- **WRITTEN_BY** -> `IdempotentVerdictSink` in [[Files/Backend/pulse/stream/kafka_io.py|main/backend/pulse/stream/kafka_io.py]], instantiated inside [[Files/Backend/pulse/main.py|main/backend/pulse/main.py]] during `KAFKA` mode consumer startup (`IdempotentVerdictSink("data/pulse_verdicts.sqlite")`).
- Ensures duplicate Kafka deliveries during consumer rebalances or crashes are skipped via `(topic, partition, offset)` uniqueness.
- **Architectural Boundary:** Hardcoded path (`"data/pulse_verdicts.sqlite"`) is uncoordinated via 2PC with `PULSE_SIA_WAL_PATH` (`data/sia_ledger.sqlite`) and Kafka offset commits, meaning guarantees are at-least-once broker delivery + single-table idempotency rather than atomic distributed transactions across both SQLite databases.

## Related Diagrams

- [[Canvas/Database and WAL Topology.canvas]] · [[Canvas/Kafka and Flink Streaming Graph.canvas]] · [[Canvas/Master Architecture.canvas]]

## Importance

Critical persistence guardrail preventing duplicate verdict processing when Kafka consumers replay uncommitted normalized offsets.

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
