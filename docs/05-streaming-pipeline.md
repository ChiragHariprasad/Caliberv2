# 05 — Streaming Pipeline: Ingestion, Kafka, Flink, Replay and Live Timing

> **Terms.** *Apache Kafka* is a distributed, append-only log: producers write *records* to named *topics*; each topic is split into *partitions* (ordered sub-logs); *consumers* in a *consumer group* share partitions and remember their position with *offsets*. *Replication factor* is how many brokers hold a copy; *in-sync replicas (ISR)* are copies that are up to date. *Apache Flink* is a stream-processing engine that runs continuous jobs with *checkpoints* (periodic snapshots for recovery). *SignalR* is a Microsoft real-time messaging protocol used by the official F1 live-timing website. A *DLQ* (dead-letter queue) is a topic where unprocessable records are parked.

---

## 1. What it is and why it exists

The streaming pipeline moves every event from its source to the agents exactly along one canonical path, regardless of whether the source is a capture replay, the simulator, or the live feed. It exists to give agents a uniform, de-duplicated, provenance-carrying event stream and to make runs replayable and recoverable [Code: `main/backend/pulse/main.py`, `stream/`].

---

## 2. The canonical event: `EventEnvelope`

| Field | Type / values | Meaning |
|---|---|---|
| `event_id` | string | Unique per event; replay appends `-{run_id}` so each replay run is distinct |
| `event_type` | string, e.g. `LAP_COMPLETED`, `VSC_DEPLOYED` | Determines routing |
| `schema_version` | int ≥ 1 | Contract versioning |
| `source` | `provider`, `adapter`, `source_record_id`, `capture_id`, `licence_reference` | Provenance |
| `run` | `run_id`, `session_instance_id`, `mode` ∈ {SIMULATED, REPLAY, LIVE} | Which execution produced it |
| `session` | `season`, `meeting_id`, `session_id`, `session_type` | Which race session |
| `time` | `event_time_utc` (tz-aware, required), `session_elapsed_ms`, `ingest_time_utc`, `replay_clock_ms`, `time_domain` | Event time vs ingest time vs replay clock |
| `subject` | `driver_number` (1–99), `segment_id` | Who/where |
| `payload` | free dictionary | Event content (lap time, position, compound, …) |
| `quality` | `interpretation` ∈ {OBSERVED, DERIVED, INFERRED, PREDICTED}, `completeness`, `missing_fields`, `unit_validation` | Epistemic status of the event itself |

[Code: `main/backend/pulse/contracts.py`]

---

## 3. Topics

### 3.1 Runtime topic families

| Family | Topics | Partitions | Producer | Consumer |
|---|---|---|---|---|
| Raw (9) | `pulse.raw.race_control.v1`, `.track_status.v1`, `.timing.laps.v1`, `.timing.positions.v1`, `.telemetry.car.v1`, `.weather.v1`, `.tyres.stints.v1`, `.pit.events.v1`, `.session_status.v1` | 1 or 11 (driver-scoped) | `process_replay_event` (KAFKA mode) | Flink job, or Python normaliser |
| Normalised (5) | `pulse.norm.race_events.v1`, `.driver_laps.v1`, `.driver_state.v1`, `.track_segments.v1`, `.tyre_stints.v1` | 1 or 11 | Flink (upsert-kafka) or Python normaliser | Backend consumer loop |
| Agent findings (6) | `pulse.agent.{event_context,track_state,vehicle_response,tyre_strategy,race_impact,integrity}.findings.v1` | 1 or 11 | Agents | Fusion (in-process), Kafka (archival) |
| Intelligence (4) | `pulse.intelligence.driver_impact.v1` (+ `track_alerts`, `strategy_alerts`, `race_timeline` declared, unused) | 11 / 1 | Fusion | Store (in-process) |
| Features (3), Ops (2) | `pulse.features.*`, `pulse.ops.*` | — | **none** | none |
| DLQ | `calibre.dlq` (used), `pulse.dlq` (declared) | 3 | consumer loop on poison records | none |

[Code: `topics.py`, `kafka_io.py::build_topic_catalogue`, `main.py`]

The **topic catalogue** (`build_topic_catalogue`) declares **70** topic specifications: 41 `calibre.*` topics for a broader planned architecture (raw SignalR/FastF1/OpenF1 feeds, evidence, guards, verdict history, outputs, side topics) and 29 `pulse.*` topics. Only a subset is used at runtime. `pulse.agent.integrity.findings.v1` is **not** in the catalogue; the broker client adds it with one partition at start-up, which led to a replication-factor mismatch observed by the Phase K audit (DEF-02) [Code: `kafka_client.py::ensure_topics`; Doc: Phase K summary].

### 3.2 Topic settings

Every catalogue topic gets replication factor 3, `min.insync.replicas=2`, `unclean.leader.election.enable=false`, 128 MB segments and 7-day retention (30 days for DLQ/verdict history; `calibre.config.contracts` is compacted) [Code: `kafka_io.py::TopicSpec`]. Topics are created idempotently and never altered; `python -m pulse.stream.kafka_io --verify` reports drift between the broker and the catalogue [Code].

### 3.3 Routing raw events

`raw_topic_for_event(event_type)` maps types to raw topics (e.g. `LAP_COMPLETED`→`timing.laps`, `CAR_TELEMETRY`→`telemetry.car`, `PIT_ENTRY`→`pit.events`; unknown types → `race_control`). The routing key is `"{session}:{driver}"`, `"{session}:{segment}"` or `"{session}"` [Code: `topics.py`].

### 3.4 Partitioning

For multi-partition topics the producer computes the partition as `slot(driver) mod partitions`, where `slot` is a dense number assigned to each driver in first-seen order (`DriverSlots`) [Code: `kafka_io.py`]. The design intent (11 partitions, 2 drivers each) is recorded in `badc07f:docs/kafka/DECISIONS.md` [Doc]. Two caveats: slots are never pre-seeded from the entry list at runtime, so the mapping depends on arrival order; and Flink re-keys normalised topics by `event_id`, so per-driver ordering is not guaranteed downstream of Flink [Code; Doc: Phase K DEF-08].

---

## 4. Producers and consumers

### 4.1 Producer (`KafkaBroker.publish`)

- Library: `confluent-kafka`, idempotent (`enable.idempotence=true`, `acks=all`), gzip, `linger.ms=5`, background poll thread [Code: `kafka_client.py`].
- Serialises Pydantic models / dicts to JSON; adds `content-type` and `correlation_id` headers; awaits the delivery callback, so a publish failure raises to the caller [Code].
- The event bus does **not** dispatch locally after a failed publish — "doing so would make the in-memory projection claim progress for an event that is absent from the durable pipeline" [Code: `stream/bus.py` comment].

### 4.2 Consumer loop (KAFKA mode)

```mermaid
flowchart TB
    A["getmany 100 ms, up to 250 records"] --> B{"Tombstone, retired run, benchmark run, or other session?"}
    B -- yes --> SKIP["advance offset only"]
    B -- no --> C{"Offset already in pulse_verdicts.sqlite?"}
    C -- yes --> SKIP
    C -- no --> D{"Replay paused and same run?"}
    D -- yes --> BUF["buffer up to 5000 records"]
    D -- no --> E["drain buffer, then route to topic handler"]
    E --> F["insert topic, partition, offset into SQLite"]
    F --> G["commit offsets for the batch"]
    E -- exception --> DLQ["publish to calibre.dlq with source coordinates"]
    DLQ --> G
    SKIP --> G
```

*Figure 1 — Consumer loop.* **How to read it:** each batch is filtered, de-duplicated against the offset table, optionally buffered while replay is paused, handled, recorded, and only then committed. Poison records go to the DLQ with headers `x-error`, `x-src-topic`, `x-src-partition`, `x-src-offset`, `x-failed-at-ms`. If more than 5,000 records arrive while paused, the oldest are silently dropped (bounded `deque`) [Code: `main.py::kafka_consumer_loop`; Doc: Phase K DEF-08].

**Delivery semantics.** The combination is *at-least-once delivery with idempotent consumption keyed by Kafka coordinates*. It is not end-to-end exactly-once: a crash between handling and recording would re-run handlers (agents are mostly idempotent through ID de-duplication in the store) [Code + Inferred].

### 4.3 Unused but present

`CalibreConsumer` (cooperative-sticky, static membership, retries) and `TransactionalProcessor` (consume–transform–produce in a Kafka transaction) are implemented but not used by the runtime; `UnifiedKafkaBroker` is an alternative broker wrapper, also unused [Code: grep of usages].

---

## 5. Normalisation

### 5.1 Python normaliser (MEMORY mode and Flink-offline fallback)

`StreamNormalizer.process` validates the envelope, discards duplicate `event_id`s (unbounded set, cleared on reset), and routes by type: race-control and lifecycle types → `race_events`; lap/sector → `driver_laps`; positions/telemetry/intervals/speed traps → `driver_state`; tyres and pit events → `tyre_stints`; track status and weather → `track_segments`; anything else → `race_events` [Code: `stream/normalizer.py`].

### 5.2 Flink job `pulse-canonical-normalizer-v3`

```mermaid
flowchart LR
    R1["raw race_control"] --> J["Flink statement set"]
    R2["raw session_status"] --> J
    R3["raw track_status"] --> J
    R4["raw weather"] --> J
    R5["raw timing.laps"] --> J
    R6["raw timing.positions"] --> J
    R7["raw telemetry.car"] --> J
    R8["raw tyres.stints"] --> J
    R9["raw pit.events"] --> J
    J --> N1["norm race_events"]
    J --> N2["norm track_segments"]
    J --> N3["norm driver_laps"]
    J --> N4["norm driver_state"]
    J --> N5["norm tyre_stints"]
```

*Figure 2 — Flink routing.* **How to read it:** nine raw topics feed one Flink "statement set" (a single job with nine INSERT statements); the job writes five normalised topics. The mapping is: race_control and session_status → race_events; track_status and weather → track_segments; timing.laps → driver_laps; timing.positions and telemetry.car → driver_state; tyres.stints and pit.events → tyre_stints.

What each INSERT does [Code: `stream/flink/jobs/normalizer_job.sql`]:

1. Reads the raw record as an opaque string (`format = raw`), with Kafka timestamp metadata and a 2-second watermark declaration.
2. Extracts `event_id` and `event_type` with `JSON_VALUE`; drops records where either is missing.
3. Keeps the first record per `event_id` using `ROW_NUMBER() OVER (PARTITION BY event_id ORDER BY proc_time)` (*processing-time* order), with state retained for 5 minutes (`table.exec.state.ttl`).
4. Writes `(event_id, raw_payload)` to an `upsert-kafka` sink keyed by `event_id`.

Checkpointing runs every 5 seconds. The payload is passed through unchanged: no unit conversion, no enrichment, no event-time windowing and no feature computation. The job is deployed by the backend by copying the SQL file into the job-manager container and running `sql-client.sh` via `docker exec`; the manager reuses a running `v3` job, cancels stalled or legacy versions, and waits up to 25 s for `RUNNING` [Code: `stream/flink/client.py`, `manager.py`].

**Comparison with intent.** The original decision ADR-004 assigned Flink "event-time normalisation, state reconstruction, and features" [Doc: 8404aee]; the realised job is a schema gate plus de-duplicator. Feature topics are never produced.

---

## 6. Replay of captured sessions

### 6.1 Loading

`ReplayController._load_session_envelopes(session_id)` looks up the session in the registry; for capture-backed sessions it reads `captures/<capture_id>/envelopes.jsonl` entirely into memory, and **rewrites legacy provenance claims**: if a record claims `FIA_OFFICIAL_TIMING`, `FIA_OFFICIAL_TIMING_AND_TELEMETRY`, `JOLPICA_F1_AND_FIA_OFFICIAL` or licence `FIA-F1-DATA-ACQUISITION-V1`, the provider becomes `PULSE_SYNTHETIC_SIM` or `LAB_COMPOSED_ARCHIVE` and the original claim is kept as `payload._legacy_source_claim` [Code: `replay/controller.py`]. Simulation sessions without a file fall back to the scripted VSC scenario.

### 6.2 Lifecycle

```mermaid
stateDiagram-v2
    [*] --> READY
    READY --> RUNNING: start
    RUNNING --> PAUSED: pause
    PAUSED --> RUNNING: resume or start
    RUNNING --> COMPLETED: last event processed
    COMPLETED --> READY: start triggers reset
    RUNNING --> FAILED: processing error
    READY --> RESETTING: reset or switch session
    RUNNING --> RESETTING: reset or switch session
    RESETTING --> READY
    READY --> PAUSED: seek
    PAUSED --> PAUSED: seek
    RUNNING --> RUNNING: seek
```

*Figure 3 — Replay states.* **How to read it:** states are `ReplayStatus` values; arrows are API actions. A processing failure is terminal for the run ("advancing the cursor would silently skip evidence") [Code: `_replay_loop`]. `LIVE` sessions reuse the same states but start/stop the live service instead of a loop.

### 6.3 Pacing

Each event is processed through `process_replay_event(..., publish=True)`. The delay to the next event is the difference in `session_elapsed_ms`, capped at 2.5 s and divided by the speed; sleeps are chunked into ≤25 ms slices so pause/seek react immediately; events with identical timestamps are spaced ≥2 ms apart. Speeds: menu values 0.25/0.5/1/2/5×, but any value 0.1–20 is accepted [Code].

### 6.4 Seek

```mermaid
sequenceDiagram
    participant U as API caller
    participant R as ReplayController
    participant S as StateStore and agents
    participant I as IntegrityAgent WAL
    U->>R: POST /api/replay/seek target
    R->>R: cancel loop, new run_id, retire old run
    R->>S: restore nearest checkpoint at or before target, else switch_session from 0
    R->>I: pause WAL writes
    loop each event from start to target
        R->>S: process event locally, publish false
        R->>R: every 2000 events save checkpoint, max 35
    end
    R->>I: resume WAL and sync full snapshot once
    R-->>U: status, RUNNING if it was running else PAUSED
```

*Figure 4 — Seek.* **How to read it:** a seek never sends events to Kafka; agents rebuild their state locally inside `bus.local_only()`. Corrupt checkpoints are discarded and the seek falls back to an earlier one or a cold start. The SIA WAL is paused during the bulk rebuild and synchronised once at the end [Code: `replay/controller.py::seek`, `integrity/agent.py::set_wal_paused`]. Measured performance: [12](12-testing-validation-benchmarks.md) §6.

### 6.5 Run isolation

Every start-from-reset, reset, seek and session switch creates a new `run_id`; the previous one is *retired* in the store (last 500 remembered). The Kafka consumer discards records from retired runs, from benchmark/diagnostic run prefixes (`bench-`, `diag-`), from test session prefixes (`e2e-session-`, `sess-ph-`) and from sessions other than the active one [Code: `state/store.py`, `main.py`].

---

## 7. Live F1 timing

### 7.1 Connection

`stream_signalr_forever` negotiates either **SignalR Core** (`/signalrcore/negotiate`, JSON protocol, record separator `0x1E`) or **legacy SignalR 1.5** (`/signalr/negotiate`), sends the User-Agent `BestHTTP` that the server expects, subscribes to the stream list, keeps the connection alive, and reconnects with exponential back-off (3 s → 30 s), alternating protocols in `auto` mode [Code: `stream/live_timing.py`].

| Streams | Notes |
|---|---|
| 12 public streams: Heartbeat, SessionInfo, SessionStatus, TrackStatus, LapCount, ExtrapolatedClock, WeatherData, DriverList, TimingData, TimingAppData, TopThree, RaceControlMessages | Default; unauthenticated |
| `CarData.z`, `Position.z` | Opt-in (`include_telemetry`); zlib-compressed; comment says gated by F1 TV Pro authentication; merged into raw state but **not translated** into envelopes |

### 7.2 Translation

`F1LiveStateHub` merges snapshots and delta patches into a full state tree; `F1LiveEnvelopeTranslator` emits envelopes with provider `F1_LIVE_TIMING`, adapter `SIGNALR_PUBLIC_STREAM`, licence reference `F1-LIVETIMING-PUBLIC-SIGNALR`, mode `LIVE`, session `f1-live-current` [Code].

| Live stream | Envelope types |
|---|---|
| SessionInfo | `SESSION_STARTED` (+ circuit resolution, default Lusail) |
| DriverList | `SESSION_ENTRY_LIST` |
| TimingData | `LAP_COMPLETED`, `POSITION_UPDATE`, `PIT_ENTRY`, `PIT_EXIT`, `DRIVER_RETIRED` |
| TimingAppData | `TYRE_FITTED` (stint changes) |
| TrackStatus | code 1→`TRACK_STATUS_GREEN`, 2→`YELLOW_FLAG`, 4→`SAFETY_CAR_DEPLOYED`, 5→`RED_FLAG`, 6→`VSC_DEPLOYED`, 7→`VSC_ENDING`, else `TRACK_STATUS_UPDATE` |
| WeatherData | `WEATHER_OBSERVATION` |
| RaceControlMessages | `RACE_CONTROL_MESSAGE` (selected categories) |

`LiveTimingService.ingest_raw_frame` passes each envelope to `process_replay_event(publish=True)` — the same path as replay — and pushes a merged timing-tower payload to SSE at most every 0.25 s [Code: `stream/live_service.py`]. A `capture_jsonl_path` parameter exists but nothing writes the live stream to disk [Code].

### 7.3 Standalone tools

`f1_live.py` (prints frames as JSON lines) and `f1_ui.py` (tiny local web dashboard on port 8000) at the repository root, and `main/scripts/f1_live_cli.py` (same CLI using the package) [Code]. Their origin is not recorded; the text "Put this file in the SAME folder as f1_live.py" suggests they began as a standalone snippet that was later merged into `live_timing.py` [Inferred].

---

## 8. Design decisions and alternatives

See [04-decision-log.md](04-decision-log.md) D01–D08, D18, D19, D25. In short: Kafka was chosen for a durable, replayable, partitioned log; a Python fallback keeps tests and laptops working; Flink's present role is modest; replay is deliberately local on seek to avoid duplicate side effects.

## 9. Evidence

Tests: `test_kafka_unit.py`, `test_kafka_integration_t1_t10.py` (live cluster), `test_replay_processing.py`, `test_phase4_2_streaming.py`, `test_phase4_reliability.py`, `test_phase_h_verification.py`, `test_phase_i_replay_and_durability.py`, `test_live_timing_ingestion.py`. Benchmarks: `reports/benchmarks/phase_{i,j}_kafka_sustained.json`, `phase_{i,j}_replay_benchmarks.json`, `reports/benchmarks/kafka/*.json` ([12](12-testing-validation-benchmarks.md)).

## 10. Limitations

- Driver ordering is not guaranteed after Flink; the paused buffer can drop records beyond 5,000.
- End-to-end throughput with SIA is ~10 events/s; latency p95 ~72 s in the sustained test.
- Entire capture files are loaded into memory (~80 MB JSON for full races).
- The Flink connector JAR is git-ignored; Flink deployment needs the Docker CLI and a fixed container name.
- Live mode depends on an unofficial endpoint with undocumented terms.
