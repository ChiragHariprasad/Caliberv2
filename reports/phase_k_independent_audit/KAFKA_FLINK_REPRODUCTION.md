# Phase K Independent Audit — Workstream A: Kafka KRaft, Apache Flink & Sustained Throughput Reproduction

**Audit Mode:** Independent Read-Only Reproduction (`AUDIT-ONLY`, zero tracked files modified)  
**Repository Baseline:** `E:\Caliberv2` (`branch: pulse-phase-j-rc`, `commit: fbc05d3`)  
**Python Environment:** Python `3.13.12`, `PYTHONPATH=E:\Caliberv2;E:\Caliberv2\backend;E:\Caliberv2\sia_core_v3`  
**Audit Date:** `2026-11-28` (`UTC 05:15–05:27`)  

---

## 1. Executive Summary & Claim Verdicts

Workstream A independently audited the live 3-broker Apache Kafka KRaft cluster (`confluentinc/cp-kafka:7.7.0`), Apache Flink `1.18.1` SQL streaming normalizer (`pulse-canonical-normalizer-v3`), end-to-end delivery semantics, `T1–T10` live chaos integration suite, and Tier 1 / Tier 2 sustained throughput benchmarks.

### Claim Register Summary (`KFK-001..KFK-008`, `RPL-005`, `GEN-002`, `GEN-004`)

| Claim ID | Original Claim | Expected | Reproduced Actual | Verdict | Confidence | Primary Evidence |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`KFK-001`** | Three-broker KRaft deployment | `3` KRaft broker+controller containers + Flink + UI | `kafka-1/2/3`, `kafka-ui`, `calibre-flink-jobmanager`, `calibre-flink-taskmanager` all `Up` / `healthy`; KRaft `CurrentVoters: [1,2,3]` | **REPRODUCED** | High | [docker-compose.kafka.yml](file:///E:/Caliberv2/docker-compose.kafka.yml), [kafka_flink_inspect.log](file:///E:/Caliberv2/reports/phase_k_independent_audit/logs/kafka_flink_inspect.log) |
| **`KFK-002`** | `RF=3`, `MIN_ISR=2` | Configured in compose + runtime across topics | Broker defaults & `77/78` non-internal topics have `RF=3, min.isr=2, unclean=false`; **1 uncatalogued live topic (`pulse.agent.integrity.findings.v1`) has `RF=1, ISR=1 < min.isr=2`** | **PARTIALLY_REPRODUCED** | High | [kafka_topics_describe.log](file:///E:/Caliberv2/reports/phase_k_independent_audit/logs/kafka_topics_describe.log#L250-L251), [kafka_topic_inventory.csv](file:///E:/Caliberv2/reports/phase_k_independent_audit/raw/kafka_topic_inventory.csv) |
| **`KFK-003`** | Tier 1 raw throughput `83,809 msg/s` `zstd` (`batch=8000`) | `83,809.0 msg/s` (`zstd`), `73,662.2 msg/s` (`gzip`), `0` failed | `16,339.1 msg/s` (`zstd`, `0.4896s`), `23,638.4 msg/s` (`gzip`, `0.3384s`), `0` failed (short sub-second burst sensitive to librdkafka PID init & Docker bridge) | **PARTIALLY_REPRODUCED** | High | [kafka_sustained_reproduced.json](file:///E:/Caliberv2/reports/phase_k_independent_audit/benchmarks/kafka_sustained_reproduced.json), [kafka_sustained_reproduced.log](file:///E:/Caliberv2/reports/phase_k_independent_audit/logs/kafka_sustained_reproduced.log) |
| **`KFK-004`** | Tier 1 3-session fan-in `30,568.9 msg/s` | `30,568.9 msg/s`, skew `1.10`, drain `18,470.6 msg/s` | Fan-in `23,009.0 msg/s` (`0.7823s`), **exact skew `1.10`**, drain **`19,137.8 msg/s`** (`0.9405s`, `18,000/18,000`, `0` dedup violations) | **PARTIALLY_REPRODUCED** | High | [kafka_sustained_reproduced.json](file:///E:/Caliberv2/reports/phase_k_independent_audit/benchmarks/kafka_sustained_reproduced.json) |
| **`KFK-005`** | Tier 2 E2E `9.67 ev/sec` | `9.67 ev/s` bounded by SIA WAL | **`11.04 ev/s`** (`1,416` processed over `128.296s`; **`9.59 ev/s`** startup-inclusive over `147.603s`). Proved `Agent 06` (`p50 ~129ms`) bounds pipeline while `Agents 01-05 < 1ms`. Caveat: script reports `final_consumer_lag=204` vs true committed lag `2,784` | **REPRODUCED** | High | [kafka_sustained_reproduced.json](file:///E:/Caliberv2/reports/phase_k_independent_audit/benchmarks/kafka_sustained_reproduced.json) |
| **`KFK-006`** | Tier 2 duration `110.861s` | `~110.861s` (`35s` prod + batch + `35s` drain) | **`128.296s`** internal (`147.603s` startup-inclusive) with `4,200` raw events published (`35s * 120 ev/s`) | **REPRODUCED** | High | [kafka_sustained_reproduced.json](file:///E:/Caliberv2/reports/phase_k_independent_audit/benchmarks/kafka_sustained_reproduced.json) |
| **`KFK-007`** | `24` Flink checkpoints `0` failed | `>= 24` checkpoints, `0` failed, `0` backpressure | **`29` checkpoints** (`10519 -> 10548`), **`0` failed**, `107ms` latest, `{}` non-OK backpressure | **REPRODUCED** | High | [kafka_sustained_reproduced.json](file:///E:/Caliberv2/reports/phase_k_independent_audit/benchmarks/kafka_sustained_reproduced.json) |
| **`KFK-008`** | RSS `66.74 MB` to `106.27 MB` | Bounded growth `~+39.5 MB` | **`65.36 MB` start -> `111.11 MB` peak/end** (`+45.75 MB`, stable) | **REPRODUCED** | High | [kafka_sustained_reproduced.json](file:///E:/Caliberv2/reports/phase_k_independent_audit/benchmarks/kafka_sustained_reproduced.json) |
| **`RPL-005`** | `978/978` SIA WAL hash preservation (Kafka crash/restart) | `100%` WAL reload match, `0` hash mismatches | **`1,187/1,187` SIA WAL decisions** (`0` mismatches live and `0` mismatches after `IntegrityAgent.restore_from_wal()`) across mid-run consumer restart (`816` pre-restart) | **REPRODUCED** | High | [kafka_sustained_reproduced.json](file:///E:/Caliberv2/reports/phase_k_independent_audit/benchmarks/kafka_sustained_reproduced.json) |
| **`GEN-002`** | `10` live Kafka `T1–T10` tests passed | `10 passed, 0 failed, 0 skipped` | Full run: **`9 passed, 1 failed`** (`test_t3` timed out on `35s` recovery deadline right after `T2`). Standalone retest: **`test_t3` passed in `33.36s`**. Also `T6` is local-only and `T7` uses `MockMsg` | **PARTIALLY_REPRODUCED** | High | [kafka_t1_t10.log](file:///E:/Caliberv2/reports/phase_k_independent_audit/logs/kafka_t1_t10.log), [kafka_t3_retest.log](file:///E:/Caliberv2/reports/phase_k_independent_audit/logs/kafka_t3_retest.log) |
| **`GEN-004`** | `70/70` catalogued Kafka topics verified | `70/70` verified, `0` drift | `python -m pulse.stream.kafka_io --verify` returns **`70/70` `0` drift**, **but live broker has `78` non-internal topics** (`8` uncatalogued, including `RF=1` `pulse.agent.integrity.findings.v1` and `7` `*.bench.*` artifacts) | **REPRODUCED** *(with catalogue coverage gap)* | High | [kafka_verify.log](file:///E:/Caliberv2/reports/phase_k_independent_audit/logs/kafka_verify.log), [kafka_topic_inventory.csv](file:///E:/Caliberv2/reports/phase_k_independent_audit/raw/kafka_topic_inventory.csv) |

---

## 2. A1 — Live Cluster, KRaft Quorum, Flink & Topic Inventory Verification

### 2.1 Observed Runtime Facts

1. **Docker Containers (`docker compose -f docker-compose.kafka.yml ps`):**
   - `kafka-1`, `kafka-2`, `kafka-3` (`confluentinc/cp-kafka:7.7.0`): all `Up` and `(healthy)` (`19092..19094 -> 9092` external, `29092` internal, `9093` KRaft controller).
   - `kafka-ui` (`provectuslabs/kafka-ui:v0.7.2`): `Up` (`8080:8080`).
   - `calibre-flink-jobmanager` & `calibre-flink-taskmanager` (`flink:1.18.1-scala_2.12-java11`): both `Up` (`8081:8081`).
   - **Mount observation:** `docker inspect calibre-flink-jobmanager --format '{{json .Mounts}}'` returned `[]`. Although [docker-compose.kafka.yml](file:///E:/Caliberv2/docker-compose.kafka.yml#L86-L102) declares a bind mount for `E:\Caliberv2\docker\flink\lib\flink-sql-connector-kafka-3.1.0-1.18.jar` (`5,596,853` bytes), the running container has that JAR copied directly inside `/opt/flink/lib/` (`-rwxr-xr-x 1 root root 5596853 Nov 25 16:29`).
2. **KRaft Quorum & Broker Configs:**
   - Initial status (`kafka-metadata-quorum --bootstrap-server localhost:29092 describe --status`): `ClusterId: MkU3OEVBNTcwNTJENDM2Qk`, `LeaderId: 1`, `CurrentVoters: [1,2,3]`, `CurrentObservers: []`, `MaxFollowerLag: 0` (brokers 2 & 3 caught up at `LogEndOffset 387124`; post-audit `HighWatermark: 392819`, `MaxFollowerLag: 0`).
   - Broker configs (`kafka-configs --describe` & container env): `default.replication.factor=3`, `min.insync.replicas=2`, `unclean.leader.election.enable=false`, `offsets.topic.replication.factor=3`, `transaction.state.log.replication.factor=3`, `transaction.state.log.min.isr=2`, `KAFKA_AUTO_CREATE_TOPICS_ENABLE=false`.
   - Under-replicated and unavailable partitions: **empty (`0`)** before and after all tests/benchmarks.
3. **Apache Flink `1.18.1` REST State ([kafka_flink_inspect.log](file:///E:/Caliberv2/reports/phase_k_independent_audit/logs/kafka_flink_inspect.log)):**
   - `/overview`: `taskmanagers=1`, `slots-total=4`, `slots-available=2`, `jobs-running=1`, `jobs-failed=0`, `jobs-cancelled=10`.
   - `/jobs/overview`: Job `7a8d209f2e3bbaa5faff6e9656654096` (`pulse-canonical-normalizer-v3`), `state=RUNNING`, **`18` vertices / `36/36` subtasks `RUNNING`** (`parallelism=2` per vertex).
   - `/checkpoints/config`: `mode=exactly_once`, `interval=5000ms`, `timeout=600000ms`, `state_backend=HashMapStateBackend`, `checkpoint_storage=JobManagerCheckpointStorage`, `externalization.enabled=false`.
   - `/checkpoints` (post-audit idle check): `completed=10553`, `failed=0`, `restored=72`, `latest_dur_ms=65`.
   - `/vertices/*/backpressure`: **`0` non-`ok` vertices** (all 18 report `ok`).
   - `/exceptions`: `all-exceptions-count=0` (carries a historical `root-exception` `NoResourceAvailableException` from earlier slot exhaustion prior to stabilization).
4. **Catalogue Verification (`python -m pulse.stream.kafka_io --verify`):**
   - Passed `70/70` with `0` drift ([kafka_verify.log](file:///E:/Caliberv2/reports/phase_k_independent_audit/logs/kafka_verify.log)).

### 2.2 Topic Count Reconciliation (`29` vs `70` vs `78`) & Critical `RF=1` Defect

Inspecting [kafka_topics_describe.log](file:///E:/Caliberv2/reports/phase_k_independent_audit/logs/kafka_topics_describe.log) and [kafka_topic_inventory.csv](file:///E:/Caliberv2/reports/phase_k_independent_audit/raw/kafka_topic_inventory.csv) reveals a **three-way topic count discrepancy** relative to [KAFKA_ARCHITECTURE.md](file:///E:/Caliberv2/docs/architecture/KAFKA_ARCHITECTURE.md#L47-L53) (which claims `29` / `70` / `71` live topics):

- **`29` topics** in [topics.py](file:///E:/Caliberv2/backend/pulse/topics.py#L89) (`ALL_TOPICS`): `9` raw, `5` norm, `3` feature, `6` agent (`pulse.agent.*.findings.v1`), `4` intelligence, `2` ops.
- **`70` topics** in [kafka_io.py](file:///E:/Caliberv2/backend/pulse/stream/kafka_io.py#L76-L171) (`build_topic_catalogue()`): `41` `calibre.*` topics + `29` `pulse.*` topics (`28` from `topics.py` + `pulse.dlq`, **omitting `pulse.agent.integrity.findings.v1`**).
- **`78` live non-internal topics** on the broker (plus `__consumer_offsets` and `__transaction_state` = `80` total):
  - `70` catalogued topics (`RF=3`, `ISR=3`, `min.insync.replicas=2`, `unclean.leader.election.enable=false`).
  - `1` uncatalogued runtime topic: **`pulse.agent.integrity.findings.v1`**.
  - `7` leftover benchmark topics outside the catalogue: `calibre.bench.p{1,3,6,11,22}` (`0` msgs) and `pulse.bench.phasej.{tier1,drain}` (`120,000` and `72,000` msgs).

> [!WARNING]
> **Critical Findings from Topic Inventory ([kafka_topic_inventory.csv](file:///E:/Caliberv2/reports/phase_k_independent_audit/raw/kafka_topic_inventory.csv)):**
> 1. **`pulse.agent.integrity.findings.v1` has `ReplicationFactor: 1` (`Replicas: 3`, `Isr: 3`) while inheriting `min.insync.replicas=2`!** Because `pulse.agent.integrity.findings.v1` is omitted from `build_topic_catalogue()`, `kafka_io.py --verify` (`70/70`) does not inspect it, and `ensure_topics()` never alters existing topics. Any `acks="all"` producer write (`KafkaBroker.publish` / `BaseAgent.emit_finding` in `KAFKA` mode) to a `RF=1, min.insync.replicas=2` topic cannot satisfy 2 in-sync replicas (`NOT_ENOUGH_REPLICAS`); the last recorded message on this topic was `ts_ms=1795761037589` (`2026-11-27`, `hi=7993`).
> 2. **Live utilization split across the 78 topics:** Only **`13`** are actively consumed end-to-end (`8` `pulse.raw.*` with live traffic + `5` `pulse.norm.*`), **`1`** (`pulse.raw.track_status.v1`) is wired in Flink v3 with `0` events observed, **`6`** (`pulse.agent.*` minus integrity + `pulse.intelligence.driver_impact.v1`) are produce-only to Kafka (consumed in-process via `PulseEventBus`), **`1`** (`pulse.agent.integrity.findings.v1`) is produce-only with broken `RF=1`, **`1`** (`calibre.dlq`) is active DLQ/test, **`10`** `calibre.*` are `T1–T10` test-only, **`7`** are `*.bench.*` test artifacts, and **`39`** (`pulse.features.*`, `pulse.intelligence.{track_alerts,strategy_alerts,race_timeline}.v1`, `pulse.ops.*`, `pulse.dlq`, and unused `calibre.*`) have `0` messages and no runtime producer or consumer.

---

## 3. A2 — End-to-End Representative Event Trace & Delivery Semantics Audit

### 3.1 Concrete Event Trace (`LAP_COMPLETED` -> `evt-silv-0002165`)

Tracing representative envelope `evt-silv-0002165` (`LAP_COMPLETED`, driver `1`, lap `2`, `110.0s`) from [envelopes.jsonl](file:///E:/Caliberv2/captures/f1-2023-silverstone-race/envelopes.jsonl#L2165):

1. **Replay Ingestion ([controller.py](file:///E:/Caliberv2/backend/pulse/replay/controller.py#L78-L92), [main.py](file:///E:/Caliberv2/backend/pulse/main.py#L220-L234)):**
   - `_load_session_envelopes` rewrites `"provider": "FIA_OFFICIAL_TIMING"` to `"LAB_COMPOSED_ARCHIVE"` (saving `_legacy_source_claim`).
   - `_for_current_run` mutates `event_id` to `evt-silv-0002165-{run_id}` and binds `run.run_id` & `run.session_instance_id`.
   - `raw_topic_for_event("LAP_COMPLETED")` ([topics.py](file:///E:/Caliberv2/backend/pulse/topics.py#L66-L67)) selects `pulse.raw.timing.laps.v1` (`11` partitions); `routing_key` sets key `f1-2023-silverstone-race:1`.
2. **Raw Kafka Produce & `DriverSlots` ([kafka_client.py](file:///E:/Caliberv2/backend/pulse/stream/kafka_client.py#L179-L221), [kafka_io.py](file:///E:/Caliberv2/backend/pulse/stream/kafka_io.py#L247-L291)):**
   - `_infer_driver_id` resolves `driver_number = 1`; `driver_partition(slots, 1, 11)` pins driver `1` to `slot(1) % 11` via `CalibreProducer` (`acks="all"`, `enable.idempotence=True`, `compression.type="gzip"`).
   - **Source Finding (`DriverSlots.seed`):** Code search across `backend/` confirms `DriverSlots.seed()` is **never called in runtime code** (only in `test_kafka_unit.py`). Thus `_GLOBAL_SLOTS` assigns slots dynamically by first-arrival order rather than deterministic seeded grid order.
3. **Apache Flink SQL v3 Normalizer ([normalizer_job.sql](file:///E:/Caliberv2/backend/pulse/stream/flink/jobs/normalizer_job.sql)):**
   - Reads `pulse.raw.timing.laps.v1` (`group.id = pulse-flink-timing-laps-v2`, `scan.startup.mode = earliest-offset`, `format = raw`).
   - Validates `JSON_VALUE(raw_payload, '$.event_id') IS NOT NULL AND JSON_VALUE(raw_payload, '$.event_type') IS NOT NULL` (no Pydantic/schema validation or field transformation; emits `raw_payload` verbatim).
   - Deduplicates with `ROW_NUMBER() OVER (PARTITION BY event_id ORDER BY proc_time ASC) = 1` under `table.exec.state.ttl = '300000 ms'` (`5` minutes).
   - **Sink Connector:** ALL `5` `pulse.norm.*` sink tables (`race_events`, `track_segments`, `driver_laps`, `driver_state`, `tyre_stints`) use **`'connector' = 'upsert-kafka'`** with `PRIMARY KEY (event_id) NOT ENFORCED` (`key.format = raw`, `value.format = raw`, `value.fields-include = EXCEPT_KEY`) — **contradicting** [KAFKA_ARCHITECTURE.md](file:///E:/Caliberv2/docs/architecture/KAFKA_ARCHITECTURE.md#L57), which implies `driver_laps` is not `upsert-kafka`, and [KAFKA_AND_FLINK_ARCHITECTURE.md](file:///E:/Caliberv2/reports/historical/KAFKA_AND_FLINK_ARCHITECTURE.md#L41), which says `7` raw topics instead of `9`.
   - **Watermark & Late-Event Handling:** All `9` source DDLs declare `WATERMARK FOR kafka_ts AS kafka_ts - INTERVAL '2' SECOND`, **but zero queries use `kafka_ts` or event-time windows** (`ORDER BY proc_time ASC` is processing-time only). Late events by `event_time_utc` or `kafka_ts` are **not** dropped by Flink; duplicate `event_id`s older than `5` minutes expire from Flink operator state and re-emit.
   - **Per-Driver Partition Affinity Loss:** Because `upsert-kafka` sets Kafka message key to `event_id` (e.g., live observed key `b'run-2feb32e1:evt-silv-0070626'`), Kafka's default partitioner hashes `event_id` across all `11` partitions of `pulse.norm.driver_laps.v1` / `driver_state.v1`. **Empirically verified on live broker messages:** Driver `1` appears across `pulse.norm.driver_laps.v1` partitions `[5, 6, 8, 9]` and Driver `10` across `[0, 2, 3, 4, 6, 8]`. Thus `DriverSlots` per-driver ordering is **not preserved** past Flink!
4. **Backend Consumer -> 6 Agents -> SIA WAL -> `IdempotentVerdictSink` ([main.py](file:///E:/Caliberv2/backend/pulse/main.py#L244-L342)):**
   - `AIOKafkaConsumer` (`group_id="pulse-backend-normalised-consumer-v2"`, `auto_offset_reset="latest"`, `isolation_level="read_committed"`, `enable_auto_commit=False`) polls up to `250` records per `100ms` batch.
   - Explicitly ignores `val is None` tombstones from `upsert-kafka` compaction (`main.py:290-293`), filters retired/bench/foreign-session runs, checks `verdict_sink.has_verdict(topic, partition, offset)`, handles `paused_replay_buffer` (`deque(maxlen=5000)`), dispatches `_route_normalized(...)` to Agents `01–04` & `06` -> in-process `PulseEventBus` -> `Agent 05 ConsequenceFusionEngine` -> `StateStore`, writes `(topic, partition, offset)` to `IdempotentVerdictSink` (`data/pulse_verdicts.sqlite`, `PRAGMA journal_mode=WAL`, `PRAGMA synchronous=NORMAL`), and calls `await consumer.commit(pending_offsets)` at batch end.
   - Unhandled/poison records route via `broker.publish_dlq(...)` to **`calibre.dlq`** (`pulse.dlq` is unused) and advance `pending_offsets`.
   - **Paused Buffer Nuance (`main.py:321-331`):** When `ReplayController.status == PAUSED`, matching events append to `paused_replay_buffer` (`maxlen=5000`) without advancing `pending_offsets`. However, if `>5,000` messages arrive while paused, `deque` silently drops the oldest entries while the consumer's in-memory fetch position has already advanced; furthermore, buffered items only drain inside `if batches:` when a *new* Kafka record arrives after resume.

### 3.2 Exact Delivery Semantics Verdict (Why It Is NOT End-to-End Exactly-Once)

- **Raw Stage (Producer -> `pulse.raw.*`):** Idempotent per-partition **at-least-once** (`acks="all"`, `enable.idempotence=True`; `TransactionalProcessor` in `kafka_io.py:624` is **not** wired into `main.py` or `ReplayController`).
- **Flink Stage (`pulse.raw.*` -> `pulse.norm.*`):** **At-least-once / key-idempotent upsert** (`upsert-kafka` does not configure transactional 2PC `'sink.delivery-guarantee' = 'exactly-once'`; relies on Flink `5s` checkpoints + `ROW_NUMBER() = 1` within `300s` state TTL).
- **Consumer & Sink Stage (`pulse.norm.*` -> Agents / SIA WAL / VerdictSink):** **At-least-once broker delivery + coordinate-keyed sink deduplication**, **NOT end-to-end exactly-once**:
  1. Three distinct state stores mutate sequentially without an atomic distributed/local transaction: (i) in-memory `StateStore` & Agents `01–05`, (ii) `SIAWALStore` (`data/sia_ledger.sqlite`), (iii) `IdempotentVerdictSink` (`data/pulse_verdicts.sqlite`), and (iv) Kafka offset commit (`consumer.commit(pending_offsets)`).
  2. Crashing after `_route_normalized()` and before `verdict_sink.insert_verdict()` causes Kafka redelivery on restart. SIA's content-addressed `atom_id` rejects duplicate atoms (`Admission("DUPLICATE", "DUPLICATE_ATOM")`, [ledger.py](file:///E:/Caliberv2/sia_core_v3/sia_core/ledger.py#L148-L150)), and `StateStore` checks `_seen_event_ids` (`maxlen=20000`, cleared on process restart), while Agents `01–04` re-process the redelivered message.
  3. `IdempotentVerdictSink` keys by Kafka coordinates `(topic, partition, offset)` — **not** by `event_id` — so duplicate `event_id` emissions from Flink at a *new* offset (e.g., after `5`-minute `state.ttl` expiration or Flink restart) bypass `IdempotentVerdictSink`.

---

## 4. A3 — Live Chaos Integration Suite (`T1–T10`) Audit

**Primary Command:** `python -m pytest backend/tests/test_kafka_integration_t1_t10.py -v --tb=short` ([kafka_t1_t10.log](file:///E:/Caliberv2/reports/phase_k_independent_audit/logs/kafka_t1_t10.log))  
**Observed Primary Result:** **`9 passed, 1 failed in 70.37s`** (`test_t3_two_broker_failure_not_enough_replicas_safety` FAILED at line 281).  
**Standalone Retest (`kafka_t3_retest.log`):** `python -m pytest backend/tests/test_kafka_integration_t1_t10.py -k test_t3 -v --tb=short` -> **`1 passed in 33.36s`**, followed immediately by `0` URPs and healthy 3-voter KRaft quorum (`LeaderId=1`, `MaxFollowerLag=0`).

### Per-Test Real Chaos vs Mocked Audit (`T1–T10`)

| Test | Status (Full Run) | Real Cluster vs Local / Mocked Assessment | Key Technical Finding / Limitation |
| :--- | :--- | :--- | :--- |
| **`T1`** | **PASSED** | **Real Kafka** (`calibre.raw.fastf1.car_data`, `11` partitions) | Publishes `100` messages across `10` drivers; proves `DriverSlots` maps each driver to 1 partition with monotonic sequences. |
| **`T2`** | **PASSED** | **Real Docker Chaos** (`docker stop kafka-2` / `start`) | Publishes `50` before + `50` during single-broker outage with `acks=all`, `min.isr=2`; `0` failures. Note `T2` only sleeps `5s` after `docker start kafka-2` without polling full 3/3 ISR convergence before `T3` starts. |
| **`T3`** | **FAILED** *(Passed standalone in `33.36s`)* | **Real Docker Chaos** (`docker stop kafka-2 kafka-3` / `start`) | **Safety assertions (`delivered == 0`, `len(errors) == 3`) PASSED** while `kafka-2,3` were down; failed at line 281 because hardcoded `35.0s` `recovery_deadline` expired before both restarted KRaft brokers finished rejoining ISR right after `T2`. Clusters recovered cleanly seconds later (`T4..T10` passed, post-run `0` URP). |
| **`T4`** | **PASSED** | **Real Kafka** (`calibre.evidence.vehicle`, `11` partitions) | Live `cooperative-sticky` rebalance when `c1` closes and `c2` absorbs `11/11` partitions. |
| **`T5`** | **PASSED** | **Real Kafka** (`calibre.core.verdict_history`) | Tests raw `Producer(transactional.id=...)` `abort_transaction()` vs `commit_transaction()` under `read_committed`. **Does not** exercise `TransactionalProcessor` or multi-producer zombie fencing despite docstring. |
| **`T6`** | **PASSED** | **LOCAL SQLITE ONLY (No Kafka)** | Tests `IdempotentVerdictSink` in `tmp_path` (`insert_verdict` twice on synthetic `(topic, 1, i)`). Zero broker interaction. |
| **`T7`** | **PASSED** | **HYBRID / MOCKED CONSUMER** | Produces `b"MALFORMED_NON_JSON"` to `calibre.evidence.incident` **but never consumes it**; instantiates `class MockMsg` (`offset=42`) in Python and calls `producer.publish_dlq(...)` -> `calibre.dlq` -> live DLQ consumer. Does not test `CalibreConsumer` or `main.py` poison-pill interception. |
| **`T8`** | **PASSED** | **Hybrid** (Real Kafka + Local SIA WAL) | Verifies monotonic `calibre.guard.clock` + `LIVE`/`REPLAY` tags on `calibre.raw.fastf1.race_control` + local SQLite `SIAWALStore` session isolation (`auto_open=False`). |
| **`T9`** | **PASSED** | **Real Kafka** (`calibre.evidence.vehicle`) | Live static membership (`group.instance.id`, `session.timeout.ms=45000`); `standby` gets `0` revokes/assigns on quick restart. |
| **`T10`** | **PASSED** | **Real Kafka** (`calibre.alerts` vs `calibre.evidence.timing`) | Proves per-driver JSON digest parity across `1`- vs `11`-partition Kafka topics (`>=3` partitions used). Does **not** test Flink `upsert-kafka` output or SIA `IntegrityEngine`. |

---

## 5. A4 & A5 — Tier 1 & Tier 2 Sustained Throughput Reproduction

To preserve `reports/benchmarks/phase_j_kafka_sustained.json` unmodified, an isolated scratch runner imported and executed `_tier1_broker_and_drain` and `_tier2_sustained_flink_e2e` from [benchmark_phase_j_kafka_sustained.py](file:///E:/Caliberv2/scripts/benchmark_phase_j_kafka_sustained.py) against a fresh `tempfile.TemporaryDirectory()`, writing exclusively to [kafka_sustained_reproduced.json](file:///E:/Caliberv2/reports/phase_k_independent_audit/benchmarks/kafka_sustained_reproduced.json) ([kafka_sustained_reproduced.log](file:///E:/Caliberv2/reports/phase_k_independent_audit/logs/kafka_sustained_reproduced.log)).

### 5.1 Tier 1 — Isolated Broker Ingestion, Fan-In & SQLite Drain

| Metric | Original Phase J | Phase K Reproduced | Delta / Interpretation |
|---|---:|---:|---|
| `zstd` `batch=2000` | `3,315.3 msg/s` (`0.6033s`) | `2,263.0 msg/s` (`0.8838s`) | Cold producer connection + `Broker: Coordinator load in progress` PID retry |
| `zstd` `batch=5000` | `40,624.2 msg/s` (`0.1231s`) | `14,456.5 msg/s` (`0.3459s`) | Sub-second burst latency dominated by Windows Docker loopback variance |
| `zstd` `batch=8000` (`KFK-003`) | `83,809.0 msg/s` (`0.0955s`) | **`16,339.1 msg/s`** (`0.4896s`, `0` failed) | `0` failures; confirms sub-second `8k` burst numbers are non-steady-state |
| `gzip` `batch=8000` | `73,662.2 msg/s` (`0.1086s`) | **`23,638.4 msg/s`** (`0.3384s`, `0` failed) | `gzip` outperformed `zstd` in this run due to lower startup jitter |
| `3`-Session Fan-In `18,000` (`KFK-004`) | `30,568.9 msg/s` (`0.5888s`) | **`23,009.0 msg/s`** (`0.7823s`) | `0` failures; `18,000` msgs across `11` partitions |
| Partition Skew (`max / mean`) | **`1.10`** | **`1.10`** | Exact reproduction (`9` partitions x `2` drivers, `2` x `1` driver) |
| SQLite Consumer Drain `18,000` | `18,470.6 msg/s` (`0.9745s`) | **`19,137.8 msg/s`** (`0.9405s`) | **`18,000 / 18,000`** unique verdicts, **`0` dedup violations**, RSS `+1.84 MB` |

### 5.2 Tier 2 — Sustained Flink v3 + 6 Agents + SIA WAL E2E + Phase Breakdown

| Metric | Original Phase J | Phase K Reproduced | Observation |
|---|---:|---:|---|
| Internal `sustained_duration_sec` (`KFK-006`) | `110.861s` | **`128.296s`** | `35s` producer + in-flight batch (`~60s`) + `35s` Phase B drain cap |
| Startup-Inclusive Wall Clock | *Not reported* | **`147.603s`** | Includes 3-session 6-agent pipeline init + final WAL sync & reload check |
| Raw Events Published (`120 ev/s` x `35s`) | `4,200` | **`4,200`** | `conc-j-silverstone`, `conc-j-monaco`, `conc-j-suzuka` |
| E2E Processed & SQLite Verdicts | `1,072` (`348 / 372 / 352`) | **`1,416`** (`480 / 464 / 472`) | `sqlite_verdict_rows == flink_normalized_e2e_processed` (`100%` match) |
| Internal E2E Throughput (`KFK-005`) | `9.67 ev/s` | **`11.04 ev/s`** | Startup-inclusive rate: **`9.59 ev/s`** (`1,416 / 147.603s`) |
| Warmup / Measurement / Drain Phases | *Not reported* | `0–10s`: `31.30 ev/s` (`313`)<br>`10–35s`: `11.13 ev/s` (`266`)<br>`>35s` drain: `8.89 ev/s` (`837` / `94.19s`) | Throughput tapers from `31.3` to `8.9 ev/s` as SIA open decision count grows during `engine.tick(K)` |
| Mid-Stream Consumer Crash/Restart | `772` before restart (`True`) | **`816` before restart (`True`)** | Consumer closed/reassigned mid-stream with `0` duplicate verdicts |
| SIA WAL Sync & Reload (`RPL-005`) | `978 / 978` (`0` mismatches) | **`1,187 / 1,187` (`0` mismatches)** | `wal.sync_engine`: `61.45–101.90ms`; `restore_from_wal`: `48.45–51.17ms` |
| Flink Checkpoints & Backpressure (`KFK-007`) | `24` (`6279->6303`), `0` failed, `50ms` | **`29` (`10519->10548`), `0` failed, `107ms`**, `{}` non-OK BP | Flink sustained `4,200` events with zero backpressure or checkpoint failures |
| Memory RSS (`KFK-008`) | `66.74 -> 106.27 MB` (`+39.53 MB`) | **`65.36 -> 111.11 MB` (`+45.75 MB`)** | Stable post-GC (`111.11 MB`) |
| Reported vs Actual Consumer Lag | Reported `243` | Reported `204` / **Actual committed lag `2,784`** | **`1,416 + 2,784 = 4,200`** — zero Flink drops! |

#### Per-Agent Latency Attribution (Observed Across All 3 Concurrent Session Pipelines)

- **`agent-01-event-control`**: `2–4` inputs, `p50 = 0.08–0.09 ms`, `p95 = 0.10–0.11 ms`, `0` failures.
- **`agent-02-track-state`**: `5–8` inputs, `p50 = 0.08–0.09 ms`, `p95 = 0.12–0.38 ms`, `0` failures.
- **`agent-03-vehicle-response`**: `459–472` inputs, `170–187` findings, `p50 = 0.33–0.36 ms`, `p95 = 0.84–0.91 ms`, `0` failures.
- **`agent-04-tyre-strategy`**: `2–5` inputs (`0` findings on first `1,200` early-race envelopes), `0` failures.
- **`agent-05-fusion`**: `954–959` inputs, `170–187` findings, `p50 = 0.01 ms`, `p95 = 0.36 ms`, `0` failures.
- **`agent-06-integrity` (SIA Core v3 + SQLite WAL)**: `464–480` inputs, `766–781` findings, **`p50 = 126.91–130.75 ms`, `p95 = 199.86–207.10 ms`**, `0` failures.

> [!IMPORTANT]
> **Two Measurement Findings in Tier 2 (`benchmark_phase_j_kafka_sustained.py`):**
> 1. **Confirmed Bottleneck:** Agents `01–05` consume `< 1 ms` combined per event, whereas `IntegrityAgent` (`Agent 06`) averages `~129 ms` (`p95 ~203 ms`) due to per-event `SIAWALStore` synchronous SQLite commits and `engine.tick(K)` re-evaluation. Kafka and Flink are completely unpressured (`0` Flink backpressure vertices, `19,137.8 msg/s` batched consumer drain).
> 2. **Lag Measurement Bug in Benchmark Script:** `_tier2_sustained_flink_e2e` ([benchmark_phase_j_kafka_sustained.py:458,505](file:///E:/Caliberv2/scripts/benchmark_phase_j_kafka_sustained.py#L504-L508)) sums lag using `cons.position([tp])` (librdkafka's in-memory fetch position, which returns `-1001` `OFFSET_INVALID` on partitions not yet fetched since the mid-run `cons.assign()`) rather than `cons.committed(tps)`. Directly querying `committed()` on `pulse-phasej-sustained-e2e-1795843461` after the run showed **`total_lag = 2,784`** (`1,416 + 2,784 = 4,200` total Flink-normalized records).

---

## 6. Post-Audit Cluster & Repository State

- **Live Cluster Verified Healthy & Idle:**
  - `kafka-1`, `kafka-2`, `kafka-3`, `kafka-ui`, `calibre-flink-jobmanager`, `calibre-flink-taskmanager`: all `Up` / `(healthy)`.
  - KRaft quorum: `LeaderId: 1`, `CurrentVoters: [1,2,3]`, `HighWatermark: 392819`, `MaxFollowerLag: 0`, `0` under-replicated partitions.
  - Flink `pulse-canonical-normalizer-v3`: `RUNNING` (`36/36` subtasks), `10,553` completed checkpoints, `0` failed, `65ms` latest duration.
- **Audit-Only Isolation Check:**
  - `reports/benchmarks/phase_j_kafka_sustained.json`: untouched (`27-11-2026 10:02:21 AM`).
  - `data/sia_ledger.sqlite`: untouched by Workstream A (`471,040` bytes from pre-workstream `replay_tests.log` at `10:47:34`).
  - Zero repo source, test, or documentation files modified by Workstream A.

---

## 7. Produced Workstream A Artifacts

- [KAFKA_FLINK_REPRODUCTION.md](file:///E:/Caliberv2/reports/phase_k_independent_audit/KAFKA_FLINK_REPRODUCTION.md)
- [kafka_sustained_reproduced.json](file:///E:/Caliberv2/reports/phase_k_independent_audit/benchmarks/kafka_sustained_reproduced.json)
- [kafka_topic_inventory.csv](file:///E:/Caliberv2/reports/phase_k_independent_audit/raw/kafka_topic_inventory.csv)
- [kafka_verify.log](file:///E:/Caliberv2/reports/phase_k_independent_audit/logs/kafka_verify.log)
- [kafka_flink_inspect.log](file:///E:/Caliberv2/reports/phase_k_independent_audit/logs/kafka_flink_inspect.log)
- [kafka_consumer_groups.log](file:///E:/Caliberv2/reports/phase_k_independent_audit/logs/kafka_consumer_groups.log)
- [kafka_topics_describe.log](file:///E:/Caliberv2/reports/phase_k_independent_audit/logs/kafka_topics_describe.log)
- [kafka_t1_t10.log](file:///E:/Caliberv2/reports/phase_k_independent_audit/logs/kafka_t1_t10.log)
- [kafka_t3_retest.log](file:///E:/Caliberv2/reports/phase_k_independent_audit/logs/kafka_t3_retest.log)
- [kafka_sustained_reproduced.log](file:///E:/Caliberv2/reports/phase_k_independent_audit/logs/kafka_sustained_reproduced.log)
