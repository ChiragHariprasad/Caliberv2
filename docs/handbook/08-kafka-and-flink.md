# Kafka and Flink: Streaming Contract and Operational Boundary

PULSE can run with an in-process bus or with Kafka/Flink infrastructure. The repository implements both modes. Documentation must not turn an optional configured cluster into a statement that every execution is distributed, nor turn a locally testable path into a claim that the broker path has no operational semantics. [A-PULSE-01, A-KAFKA-01]

## Topic contract

`build_topic_catalogue()` declares both CALIBRE-named topics and PULSE backward-compatibility topics. PULSE's relevant families are:

| Family | Direction/purpose | Partition shape |
|---|---|---|
| `pulse.raw.*.v1` | Source envelope transport by semantic class: race control, track, laps, positions, telemetry, weather, tyres, pit, session status | driver-affine for driver streams; single/ops tiers otherwise |
| `pulse.norm.*.v1` | Five canonical families consumed by PULSE handlers | race events, driver laps/state, track segments, tyre stints |
| `pulse.agent.*.findings.v1` | Specialist output | per-domain |
| `pulse.intelligence.*.v1` | Fused impact/alerts/timeline | per-domain |
| `pulse.ops.*.v1` | Operational metrics/health | operations tier |
| `pulse.dlq` | Poison/failed records | retained diagnostic stream |

Topic specs configure retention/compaction, replication factor 3, minimum in-sync replicas 2, disabled unclean leader election, and partition counts. `ensure_topics()` creates missing topics but deliberately does not mutate existing topics; `verify_topics()` detects drift. Those settings are code intent and validation targets. They are not proof that a locally available single-node Docker composition actually has three replicas. [A-KAFKA-01]

## Producer/consumer mechanics

`CalibreProducer` uses `acks=all`, idempotence, gzip compression, delivery tracking, and deterministic driver-affine partition routing when it has a driver identifier. It queues bytes/JSON/Pydantic values, associates correlation headers, and can send errors plus original coordinate details to DLQ. `CalibreConsumer` uses cooperative-sticky assignment, `read_committed`, configurable static membership, manual offset storage, and a retry/DLQ pattern. [A-KAFKA-02]

PULSE's `KafkaBroker` and `UnifiedKafkaBroker` expose the async-facing bridge, while the backend's `main.py` consumer loop is responsible for final normalised-event handling. That loop validates each record, drops tombstones/retired or off-scope runs, checks the coordinate SQLite sink, routes to the same handler used locally, inserts the coordinate, and only then collects offset commits. A malformed/failed record produces DLQ data and an advanced source offset to avoid an infinite poison loop. [A-PULSE-01, A-KAFKA-02]

## What delivery guarantee is actually documented?

There are several mechanisms, each with a distinct scope:

- Producer idempotence avoids some duplicate production outcomes at the Kafka producer/broker layer.
- The Flink SQL job uses `ROW_NUMBER()` by `event_id` before writes to normalised upsert topics.
- The normaliser has an in-memory event-ID set for in-process work.
- The PULSE consumer uses `(topic, partition, offset)` as the idempotent coordinate key before committing an offset.
- `TransactionalProcessor` exists for a Kafka-to-Kafka consume-transform-produce use case.

It would be misleading to compress those facts into “exactly-once PULSE.” Their actual combined guarantee depends on which transport branch, job configuration, broker behaviour, failure window, and sink are active. The safe operational statement is: **the code contains layered duplicate-control and manual-consumption mechanisms; verify the selected branch in an environment-specific test before naming a guarantee.** [A-KAFKA-02, B-KAFKA-01]

## Flink's role

`FlinkStreamManager.ensure_normalizer_job_running()` checks cluster availability, reuses/reconciles a v3 normaliser job, cancels superseded normalisers, submits `normalizer_job.sql`, and waits for a running state. The SQL declares raw Kafka tables, normalised upsert-Kafka tables keyed by `event_id`, checkpointing interval, state TTL, and a unified statement set that routes the input categories. [A-KAFKA-03]

Flink is a normalisation/transport stage in this repository. It does not run PULSE specialist agents or SIA evaluation; the backend consumer receives normalised messages and calls Python handlers. When `flink_required` is false, PULSE can fall back to its `StreamNormalizer`; when it is true, deployment/health failure aborts startup. [A-PULSE-01, A-KAFKA-03]

## Failure modes and diagnostics

| Condition | Code path | What an operator should inspect |
|---|---|---|
| Kafka unavailable in required KAFKA mode | startup raises | broker address/config/logs; do not expect hidden local fallback for a required broker. |
| Flink unavailable but optional | warning + Python normaliser fallback | active transport and expected throughput/semantics. |
| Flink job stalled/terminal | manager cancels/redeploys or raises | job status, task slots, SQL/config compatibility. |
| Topic drift | `verify_topics()` returns problems | partitions, replicas, ISR, configs, leader availability. |
| Poison normalised record | DLQ then offset advance | original topic/partition/offset/error headers and source payload. |
| Duplicate/replayed normalized record | coordinate sink skips it | run/session retirement, offset table, consumer group state. |

## Worked path: telemetry via broker

A live translator emits a telemetry envelope. In KAFKA mode PULSE publishes it to a raw telemetry topic keyed by session/driver/segment. Flink's driver-state branch writes the event's first row into the normalised driver-state topic. The backend consumer validates it, rejects it if the run is retired/out of active session/already recorded, calls the driver-state handler, persists the consumed coordinate, then commits. VehicleResponse, TyreStrategy, and Integrity are the targeted recipients; TrackState and EventControl are not called merely because it is high-frequency telemetry. [A-PULSE-01, A-KAFKA-03]

## Developer checklist

Before changing a Kafka path, identify the raw topic, normalised topic, key/partition expectation, schema/message encoding, deduplication responsibility, retry/DLQ treatment, offset-commit point, local fallback parity, and test/reproduction evidence. A topic name is part of a distributed interface; change it with the same care as a public API route.
