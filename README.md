# PULSE — Provenance-Aware Multi-Agent Stream Analytics & Scoped Integrity Algebra Engine

**PULSE** (*formerly reconstructed alongside the CALIBRE research lineage*) is a distributed Formula 1 stream-processing, multi-agent tactical analytics, and formal epistemic integrity verification platform. It separates **domain analytics** (what telemetry, timing, weather, and tyre models infer) from **epistemic integrity verification** (whether the evidence supporting a decision is timely, corroborated by genuinely independent origins, scope-consistent, constraint-valid, and cryptographically auditable under Scoped Integrity Algebra kernel `sia_core_v3`).

---

## Table of Contents

1. [What PULSE Is](#1-what-pulse-is)
2. [Core Architectural Philosophy](#2-core-architectural-philosophy)
3. [Complete End-to-End Architecture Overview](#3-complete-end-to-end-architecture-overview)
4. [Repository Layout](#4-repository-layout)
5. [Runtime Topology and Execution Modes](#5-runtime-topology-and-execution-modes)
6. [Event Ingestion and Normalization Lifecycle](#6-event-ingestion-and-normalization-lifecycle)
7. [Kafka and Flink Streaming Architecture](#7-kafka-and-flink-streaming-architecture)
8. [Multi-Agent Architecture](#8-multi-agent-architecture)
9. [Scoped Integrity Algebra (SIA)](#9-scoped-integrity-algebra-sia)
10. [Relationship Between PULSE, SIA Core v3, and CALIBRE Core](#10-relationship-between-pulse-sia-core-v3-and-calibre-core)
11. [Live Formula 1 SignalR Timing Integration](#11-live-formula-1-signalr-timing-integration)
12. [Replay and Simulation Engine](#12-replay-and-simulation-engine)
13. [Scientific Methodology and Analytics](#13-scientific-methodology-and-analytics)
14. [Circuits and Track Geometry](#14-circuits-and-track-geometry)
15. [Backend REST API, SSE Streaming, and Security](#15-backend-rest-api-sse-streaming-and-security)
16. [Frontend Cockpit Architecture](#16-frontend-cockpit-architecture)
17. [Databases, Storage, and Datasets](#17-databases-storage-and-datasets)
18. [Configuration and Environment Variables](#18-configuration-and-environment-variables)
19. [Running the System Locally](#19-running-the-system-locally)
20. [Testing, Benchmarks, and Verification](#20-testing-benchmarks-and-verification)
21. [Known Limitations, Architectural Boundaries, and Discrepancies](#21-known-limitations-architectural-boundaries-and-discrepancies)
22. [Further Exploration](#22-further-exploration)

---

## 1. What PULSE Is

PULSE ingests Formula 1 race events—either from historical/synthetic JSONL race captures (`REPLAY`), synthetic VSC drills (`SIMULATED`), or live public Formula 1 SignalR streams (`LIVE`)—routes them through either an in-process bus (`MEMORY`) or an Apache Kafka + Apache Flink cluster (`KAFKA`), evaluates them across **5 domain specialist agents**, verifies every evidentiary input inside **Agent 06 (`IntegrityAgent`)** using **`sia_core_v3`**, persists verdicts and audit chains to dual SQLite WAL ledgers, and streams updates via Server-Sent Events (SSE) to a 6-view **React 19 + TypeScript Mission Control Cockpit**.

Specifically, PULSE answers two distinct questions concurrently:

1. **Analytical / Tactical Question:** Given current race control notices, sector conditions, vehicle gaps/speeds, and stint history, what is the predicted clean-air pace, fuel-compensated tyre degradation, and pit-stop net saving?
2. **Epistemic Integrity Question:** Given the **origin lineage**, **typed time class**, **freshness bounds**, **slot deadlines**, and **cross-role physical constraints** declared in a Decision Evidence Contract (DEC), is the evidence supporting a decision `HEALTHY`, `SUSPECT`, `UNKNOWN`, or `DEGRADED`—and what would happen if an upstream timing provider failed?

---

## 2. Core Architectural Philosophy

- **Never Fabricate Certainty or Synthetic Telemetry:** Predictions carry explicit `CalibrationStatus` tags (`UNCALIBRATED` / `DETERMINISTIC_HEURISTIC` / `STATISTICAL_ESTIMATE`) and empirical uncertainty intervals rather than opaque confidence percentages. Clean-air classification uses a tri-state enum (`CLEAN_AIR`, `DIRTY_AIR`, `UNKNOWN`) where missing interval data stays `UNKNOWN` rather than defaulting to clean air.
- **Explicit Data Regime Governance:** Every session and dataset declares a regime (`PUBLIC`, `LAB`, `SYNTHETIC`, `LICENSED`, `INSTITUTIONAL`). Public F1 feeds share an upstream FOM/FIA source dependency; SIA mechanics detect common-cause exposure rather than treating two repackaged public feeds as independent corroboration.
- **Separation of Analytics, Epistemic Kernel, and Durable Archive:**
  - `main/backend/pulse/` executes real-time streaming, agent analytics, replay control, FastAPI APIs, and the SIA runtime bridge.
  - `main/sia_core_v3/` is a zero-dependency pure-Python standard-library epistemic kernel implementing the 4-state lattice, bitemporal timeline evaluation, RFC 8785 JCS canonicalization, SHA-256 verdict chains, and SQLite WAL persistence.
  - `main/calibre_core/` is an offline/companion v4 package providing portable immutable archive bundles (`calibre-manifest.json` + stdlib `verify_bundle.py`), batch replay profiles (`batch-v1`), `LOG_v1.0` admission chains, effective-dated reference registries, and `A1–A5` / `C01–C13` specification archetypes.
- **Logical Time Over Wall-Clock Leakage:** In `REPLAY` mode, SIA evaluation timestamps (`K`) advance monotonically from historical event timestamps—never wall-clock `datetime.now()`—so seeking to an earlier offset (`seek(N)`) followed by deterministic rebuild produces bit-identical content hashes and record chains.

---

## 3. Complete End-to-End Architecture Overview

```mermaid
flowchart TB
    subgraph Sources["Event Sources and Acquisition"]
        LIVE_SR["F1 SignalR Public Streams\nlivetiming.formula1.com"]
        CAPS["Canonical JSONL Captures\ncaptures/*/envelopes.jsonl (10 sessions)"]
        SIM["ScenarioRunner\nSimulated VSC Drill (17 events)"]
        ROOT_CLI["Standalone Scripts\nf1_live.py / f1_ui.py / f1_live_cli.py"]
    end

    subgraph Ingestion["Backend Runtime (main/backend/pulse)"]
        LIVE_SVC["LiveTimingService & F1LiveEnvelopeTranslator\nlive_service.py / live_timing.py"]
        RPL["ReplayController & ReplayEventProcessor\nreplay/controller.py & processor.py"]
        REG["SessionRegistry (13 sessions)\nCircuitCatalogue (11 circuits)"]
    end

    subgraph Transport["Streaming & Normalization Layer"]
        BUS["PulseEventBus\n(MEMORY mode)"]
        KAFKA["Apache Kafka 3-Broker KRaft\nPorts 19092..19094 (RF=3, min.isr=2)"]
        FLINK["Apache Flink 1.18.1 SQL\nnormalizer_job.sql (5 upsert sinks)"]
        CONS["KafkaConsumer Loop\npulse-backend-normalised-consumer-v2"]
        SINK["IdempotentVerdictSink\ndata/pulse_verdicts.sqlite"]
    end

    subgraph Cognition["Multi-Agent & Epistemic Pipeline"]
        A1["Agent 01: EventControlAgent"]
        A2["Agent 02: TrackStateAgent"]
        A3["Agent 03: VehicleResponseAgent"]
        A4["Agent 04: TyreStrategyAgent"]
        A6["Agent 06: IntegrityAgent\npulse/integrity/bridge.py & agent.py"]
        SIA["SIA Core v3 Kernel\nmain/sia_core_v3/sia_core/"]
        WAL["SIAWALStore\ndata/sia_ledger.sqlite"]
        A5["Agent 05: ConsequenceFusionEngine"]
    end

    subgraph Serving["State, API & Frontend Cockpit"]
        STORE["StateStore + SSE Ring Buffer (500)\n64 max listeners"]
        API["FastAPI api_router + integrity_router\nPort 8000 (X-PULSE-API-Key / Bearer)"]
        UI["React 19 + TypeScript Cockpit (main/frontend)\n6 Primary Views on Vite :5173"]
    end

    LIVE_SR --> LIVE_SVC --> RPL
    CAPS --> RPL
    SIM --> RPL
    REG --> RPL
    LIVE_SR -. optional standalone .-> ROOT_CLI

    RPL -->|MEMORY| BUS
    RPL -->|KAFKA produce Raw| KAFKA
    KAFKA --> FLINK -->|upsert pulse.norm.*| KAFKA
    KAFKA --> CONS --> SINK
    CONS --> BUS

    BUS --> A1 & A2 & A3 & A4 & A6
    A6 <--> SIA
    SIA <--> WAL
    A1 & A2 & A3 & A4 & A6 --> A5
    A5 --> STORE
    STORE -->|SSE /api/stream| API
    API <--> UI
```

---

## 4. Repository Layout

Following commit `07283f7` (repository restructuring) and `d418732` (live SignalR F1 ingestion), the repository is organized cleanly at root and under `main/`:

```text
E:\Caliberv2\
├── README.md                          # Authoritative self-contained documentation (this file)
├── CHANGELOG.md                       # Chronological phase evolution ledger
├── docker-compose.kafka.yml           # 3-broker Kafka KRaft + Flink JobManager/TaskManager + Kafka UI
├── pytest.ini                         # Pytest configuration (testpaths = main/backend/tests ...)
├── pyrightconfig.json                 # Type checking configuration
├── .env / .env.example                # Root environment config & sanitized template
├── f1_live.py                         # Standalone F1 SignalR -> JSONL CLI stream client
├── f1_ui.py                           # Standalone lightweight SignalR HTML dashboard (binds :8000)
│
├── main/                              # Active application code, tests, scripts, frontend
│   ├── backend/
│   │   ├── Dockerfile                 # Backend container definition (see Section 21 caveats)
│   │   ├── pyproject.toml             # Python dependencies & metadata (Requires Python >=3.11)
│   │   ├── requirements.txt           # Pip dependency requirements
│   │   ├── data/sia_ledger.sqlite     # CWD fallback contracts-seeded SQLite ledger
│   │   ├── pulse/
│   │   │   ├── main.py                # FastAPI lifespan, Kafka consumer loop, agent wiring
│   │   │   ├── config.py              # Pydantic Settings (env_prefix="PULSE_")
│   │   │   ├── contracts.py           # EventEnvelope, Finding, Assessment, DriverState, RunMode
│   │   │   ├── topics.py              # 29 pulse.* ALL_TOPICS & DriverSlots routing helpers
│   │   │   ├── api/                   # REST + SSE router.py & security.py auth dependency
│   │   │   ├── agents/                # Agents 01–05 + base metrics + fusion engine
│   │   │   ├── integrity/             # Agent 06 bridge, 5 DEC contracts, /api/integrity/* router
│   │   │   ├── analytics/             # Pace/degradation/pit window, baselines & Phase J stats
│   │   │   ├── circuits/              # 11 JSON circuit maps (incl. lusail.json) & geometry models
│   │   │   ├── replay/                # ReplayController (checkpoints/seek) & ReplayEventProcessor
│   │   │   ├── sessions/              # 13-session SESSION_REGISTRY
│   │   │   ├── simulator/             # ScenarioRunner VSC synthetic drill
│   │   │   ├── state/                 # Thread-safe StateStore & SSE listener management
│   │   │   ├── stream/                # PulseEventBus, Kafka IO, normalizer, projections, live_timing, flink/
│   │   │   ├── intelligence/          # GroqRaceAnalyst wrapper (currently unused at runtime)
│   │   │   └── testing/               # 11-stage E2E pipeline orchestrator
│   │   └── tests/                     # 27 backend test files (165 non-T2 + 10 T1-T10 collected items)
│   ├── calibre_core/                  # Companion durable v4 archive, admission log, A1-A5 & C01-C13 packs (23 tests)
│   ├── sia_core_v3/                   # Pure stdlib SIA v3.0.0 kernel, bitemporal index, JCS, WAL (276 tests)
│   ├── frontend/                      # React 19 + TypeScript + Vite 6-view Mission Control Cockpit
│   ├── docker/flink/lib/              # flink-sql-connector-kafka-3.1.0-1.18.jar
│   └── scripts/                       # Acquisition, benchmarking, screenshot, browser check, check_docs.py, f1_live_cli.py
│
├── captures/                          # 10 canonical F1 race/sim capture dirs (envelopes.jsonl + metadata)
├── data/
│   ├── pulse_verdicts.sqlite          # Consumer idempotency ledger (+ -wal / -shm sidecars)
│   ├── sia_ledger.sqlite              # Default SIA WAL ledger (+ -wal / -shm sidecars)
│   ├── f1_corpus/                     # Normalized 10-race controversy corpus + corpus_manifest.json
│   ├── fastf1_cache/                  # 6 cached FastF1 race weekends (.ff1pkl + fastf1_http_cache.sqlite)
│   └── openf1_cache/                  # 11 unseen 2023–2024 OpenF1 Grand Prix JSON bundles
├── docs/
│   ├── DOCUMENTATION_INDEX.md         # Canonical 12-file documentation index
│   ├── METHODOLOGY.md                 # Scientific analytics & empirical validation methodology
│   ├── architecture/                  # CURRENT_ARCHITECTURE.md, ARCHITECTURE_HISTORY.md, KAFKA_ARCHITECTURE.md, AGENT_ARCHITECTURE.md
│   ├── research/                      # SCIENTIFIC_FOUNDATIONS.md, RESEARCH_AND_PRIOR_ART.md
│   ├── validation/                    # VALIDATION_AND_BENCHMARKS.md
│   ├── decisions/                     # DECISION_LOG.md
│   ├── screenshots/                   # 22 canonical Cockpit PNG captures
│   └── obsidian-codebase-map/         # Obsidian Knowledge Graph vault (.md notes, CSV ledgers, .canvas boards)
├── reports/                           # Benchmarks JSONs, E2E outputs, browser screenshots, Phase K Independent Audit
├── legacy/                            # 146 archived historical docs, benchmark_run_1..10, v1 TSX, old scripts
└── redundant/                         # 63 SHA-256 verified duplicate artifacts (reports, alias captures, PNGs)
```

---

## 5. Runtime Topology and Execution Modes

PULSE distinguishes **Transport Mode** (how normalized envelopes flow) from **Run Mode** (where events originate):

| Dimension | Option | Mechanism | Operational Notes |
|---|---|---|---|
| **Transport Mode** | `KAFKA` (default) | Produces raw envelopes via `CalibreProducer` -> Kafka KRaft (`localhost:19092,19093,19094`) -> Flink SQL `normalizer_job.sql` -> backend Kafka consumer loop (`pulse-backend-normalised-consumer-v2`) -> `IdempotentVerdictSink` + Agents + `StateStore` | Requires `docker compose -f docker-compose.kafka.yml up -d` unless testing offline. On consumer start, `auto_offset_reset="latest"` and `enable_auto_commit=False`. |
| **Transport Mode** | `MEMORY` | Bypasses external brokers; `ReplayEventProcessor` publishes directly onto `PulseEventBus` in-process | Used automatically when `PULSE_TRANSPORT_MODE=MEMORY` and in FastAPI unit/integration tests without Docker. |
| **Run Mode** | `REPLAY` | Streams `captures/<session_id>/envelopes.jsonl` via `ReplayController` (`0.25x` to `5.0x` speeds) with periodic state/SIA checkpoints (`CHECKPOINT_INTERVAL=2000`) | Supports play, pause, resume, reset, speed control, and arbitrary `seek(index)`. |
| **Run Mode** | `LIVE` | `LiveTimingService` connects via SignalR to `livetiming.formula1.com`, merges deltas in `F1LiveStateHub`, translates to `RunMode.LIVE` `EventEnvelope`, and emits via `ReplayEventProcessor(..., publish=True)` | Active when `f1-live-current` is started or selected via `/api/live/start` or UI Live tab. |
| **Run Mode** | `SIMULATED` | `ScenarioRunner` replays a deterministic 17-event synthetic VSC scenario triggered from `/api/runs/{run_id}/controls` | Separate run lifecycle from capture replay; cleaned up on FastAPI shutdown. |
| **Session Preview** | `NO_DATA` | Registry entries with `status="AVAILABLE_NO_DATA"` (e.g., `f1-2026-suzuka-preview`) or `"NO_DATA"` (`f1-unloaded-preview`) | Renders honest circuit & waiting banner without synthetic mock telemetry. |

---

## 6. Event Ingestion and Normalization Lifecycle

```mermaid
sequenceDiagram
    autonumber
    participant Src as Source (Capture / SignalR / Sim)
    participant Ctrl as ReplayController / LiveTimingService
    participant Proc as ReplayEventProcessor
    participant Kafka as Kafka Raw Topic (DriverSlots)
    participant Flink as Flink 1.18.1 SQL Job
    participant Norm as Kafka Norm Topic (upsert)
    participant Cons as Backend Consumer Loop
    participant Sink as IdempotentVerdictSink
    participant Agents as Agents 01..04 + 06 (SIA)
    participant Fusion as Agent 05 Fusion
    participant SSE as StateStore + SSE (/api/stream)

    Src->>Ctrl: Raw record or captured EventEnvelope
    Ctrl->>Proc: process_replay_event(envelope, publish=True)
    alt KAFKA mode and publish=True
        Proc->>Kafka: Produce to raw_topic_for_event() keyed by routing_key()
        Kafka->>Flink: Consume pulse.raw.*
        Flink->>Norm: Deduplicate (proc_time, 5m TTL) + emit pulse.norm.* keyed by event_id
        Norm->>Cons: Poll batch (enable.auto.commit=False)
        Cons->>Cons: Drop retired runs, stale sessions, or tombstones
        Cons->>Sink: Check/persist (topic, partition, offset)
        Cons->>Agents: Dispatch canonical EventEnvelope
    else MEMORY mode OR publish=False (seek rebuild)
        Proc->>Agents: Dispatch locally via PulseEventBus / direct handlers
    end
    Agents->>Fusion: Emit Domain Findings + IntegrityFindings
    Fusion->>SSE: Update StateStore + emit typed SSE event
```

---

## 7. Kafka and Flink Streaming Architecture

### Cluster & Broker Configuration (`docker-compose.kafka.yml`)
- **3-Broker KRaft Quorum:** `kafka-1`, `kafka-2`, `kafka-3` running `confluentinc/cp-kafka:7.7.0` with external listeners `localhost:19092`, `localhost:19093`, `localhost:19094` and internal `kafka-*:29092` (plus `kafka-controller` port `29093`).
- **Cluster Durability Defaults:** `KAFKA_DEFAULT_REPLICATION_FACTOR=3`, `KAFKA_OFFSETS_TOPIC_REPLICATION_FACTOR=3`, `KAFKA_TRANSACTION_STATE_LOG_REPLICATION_FACTOR=3`, `KAFKA_TRANSACTION_STATE_LOG_MIN_ISR=2`, `KAFKA_MIN_INSYNC_REPLICAS=2`, `KAFKA_UNCLEAN_LEADER_ELECTION_ENABLE=false`.
- **Execution Services:** `flink-jobmanager` (`localhost:8081`), `flink-taskmanager` (`4` task slots, `parallelism.default: 2`, executing `pulse-canonical-normalizer-v3` submitted/ensured by backend `FlinkStreamManager`), and `kafka-ui` (`http://localhost:8080`).

### Topic Inventory & Partitioning (`main/backend/pulse/topics.py` & `stream/kafka_io.py`)
- **`build_topic_catalogue(driver_partitions=11)`** enumerates **70** `TopicSpec` definitions (`41` `calibre.*` + `29` `pulse.*`, including `pulse.dlq`).
- **`pulse/topics.py` (`ALL_TOPICS`)** defines **29** active runtime `pulse.*` topics across 6 families (`9` `pulse.raw.*`, `5` `pulse.norm.*`, `3` `pulse.features.*`, `6` `pulse.agent.*`, `4` `pulse.intelligence.*`, `2` `pulse.ops.*`), including **`pulse.agent.integrity.findings.v1`**, which is currently **omitted from `build_topic_catalogue()`** (a verified discrepancy noted in Section 21).
- **Driver-Affine Partitioning (`DriverSlots` & `driver_partition()`):** Computes `int(hashlib.sha256(key.encode()).hexdigest()[:8], 16) % driver_partitions` across **11** partitions on high-volume driver-keyed topics (`timing.laps`, `timing.positions`, `telemetry.car`, `tyres.stints`, `pit.events`). Session-wide topics (`race_control`, `track_status`, `weather`, `session_status`) use **1** partition.

```mermaid
flowchart LR
    subgraph Raw["9 Raw Topics (PulseProducer / CalibreProducer)"]
        R1["pulse.raw.race_control.v1 (1p)"]
        R2["pulse.raw.track_status.v1 (1p)"]
        R3["pulse.raw.weather.v1 (1p)"]
        R4["pulse.raw.session_status.v1 (1p)"]
        R5["pulse.raw.timing.laps.v1 (11p)"]
        R6["pulse.raw.timing.positions.v1 (11p)"]
        R7["pulse.raw.telemetry.car.v1 (11p)"]
        R8["pulse.raw.tyres.stints.v1 (11p)"]
        R9["pulse.raw.pit.events.v1 (11p)"]
    end

    subgraph FlinkSQL["Apache Flink 1.18.1 normalizer_job.sql"]
        FN["ROW_NUMBER() OVER (PARTITION BY event_id ORDER BY proc_time ASC)\nIdle state retention TTL: 5 min"]
    end

    subgraph Norm["5 Normalized Upsert Topics (upsert-kafka keyed by event_id)"]
        N1["pulse.norm.race_events.v1 (1p)"]
        N2["pulse.norm.driver_laps.v1 (11p)"]
        N3["pulse.norm.driver_state.v1 (11p)"]
        N4["pulse.norm.track_segments.v1 (1p)"]
        N5["pulse.norm.tyre_stints.v1 (11p)"]
    end

    subgraph Down["Backend Consumer & Internal Bus"]
        C["pulse-backend-normalised-consumer-v2\nIdempotentVerdictSink + DLQ -> pulse.dlq"]
    end

    Raw --> FN --> Norm --> C
```

### Flink Stream Normalizer (`normalizer_job.sql`) & Delivery Semantics

```mermaid
flowchart TD
    IN["Kafka Source Tables (scan.startup.mode = latest-offset)"] --> UNION["Map 9 Raw Topics -> 5 Canonical Schemas"]
    UNION --> DEDUP["Deduplicate per event_id via proc_time ROW_NUMBER() = 1"]
    DEDUP --> UPSERT["Write to 5 upsert-kafka Sinks (PRIMARY KEY event_id)"]
    UPSERT --> POLL["Backend Consumer poll() (enable.auto.commit=False)"]
    POLL --> DEDUP_MEM{"In StateStore deque(20000) or retired_runs?"}
    DEDUP_MEM -- Yes --> SKIP["Skip / Ignore"]
    DEDUP_MEM -- No --> SINK_CHK["IdempotentVerdictSink.try_record(topic, partition, offset)"]
    SINK_CHK --> DISPATCH["Dispatch to Agents 01..04 + 06 (SIA) -> Agent 05"]
    DISPATCH --> COMMIT["Manual consumer.commit(asynchronous=False)"]
```

- **Honest Delivery Guarantee Boundary:** Despite `TransactionalProcessor` existing in `kafka_io.py`, `main.py` does **not** run a 2PC transaction spanning Kafka offsets, `data/pulse_verdicts.sqlite`, and `data/sia_ledger.sqlite`. Actual end-to-end delivery semantics are **at-least-once broker/Flink delivery paired with coordinate-keyed SQLite idempotency (`PRIMARY KEY (topic, partition, offset)`) and in-memory event-ID deduplication (`deque(maxlen=20000)`)**.
- **Partition Affinity Caveat Past Flink:** Because `normalizer_job.sql` uses `upsert-kafka` with `PRIMARY KEY (event_id)`, normalized messages on 11-partition `pulse.norm.*` topics are hash-partitioned by `event_id` rather than `driver_number`, scattering a single driver's normalized events across multiple partitions downstream of Flink.

---

## 8. Multi-Agent Architecture

When an `EventEnvelope` reaches the domain pipeline (`main/backend/pulse/agents/` and `main/backend/pulse/integrity/`), every active agent records execution latency telemetry (`p50`/`p95` over a `256`-sample ring buffer via `BaseAgent`) and emits typed `Finding` records (and/or `IntegrityFinding` records):

| Agent | Module | Subscribed / Handled Inputs | Key Implemented Algorithms & Logic | Primary Outputs |
|---|---|---|---|---|
| **Agent 01: `EventControlAgent`** | `pulse/agents/event_control.py` | `RACE_CONTROL`, `TRACK_STATUS`, `SESSION_STATUS`, `INCIDENT` | Maps FIA notices (SC, VSC, Red Flag, Track Clear, Black/Orange, Penalty, Retirement, DRS Enabled/Disabled) into normalized `Finding` interpretations (`CRITICAL_NEUTRALIZATION`, `INCIDENT_INVESTIGATION`, `PENALTY_ALERT`, `SESSION_STATE`), extracting car numbers and sector scopes. | `EventEnvelope` findings -> `Agent 05`, Race Control timeline, `StateStore` flags |
| **Agent 02: `TrackStateAgent`** | `pulse/agents/track_state.py` | `TRACK_STATUS`, `SECTOR_STATUS`, `WEATHER`, `RACE_CONTROL` | Computes per-sector surface/grip states (dry, damp, wet) and hazard severity from weather rainfall/track-temp/humidity channels and yellow/red sector messages. | Sector health (`TrackSector`), weather findings -> `Agent 05` |
| **Agent 03: `VehicleResponseAgent`** | `pulse/agents/vehicle_response.py` | `LAP_SUMMARY`, `POSITION`, `TELEMETRY`, `GAP_INTERVAL` | Updates per-car telemetry channels (`speed`, `throttle`, `brake`, `gear`, `rpm`, `drs`) and history rings; runs `RollingCleanAirPaceEstimator` (clean-air tri-state, MAD/IQR outlier screening, fuel-corrected median/trimmed mean, Student-t bounds) and computes deterministic momentum scores. | Pace findings (`PACE_BASELINE`, `PACE_DEVIATION`, `GAP_CHANGE`) + driver state |
| **Agent 04: `TyreStrategyAgent`** | `pulse/agents/tyre_strategy.py` | `STINT_TYRE`, `PIT_STOP`, `LAP_SUMMARY`, `TRACK_STATUS`, `RACE_CONTROL` | Tracks compound (`S`/`M`/`H`/`I`/`W`), stint age, pit stops; fits `FuelCompensatedDegradationModel` (causal slope + Bayesian hierarchical compound prior shrinkage once `>= 5` inliers and `>= 3` lap span exist); runs `PitWindowStrategySimulator` under Green (`21.5s` prior) vs VSC (`11.0s`) vs SC (`8.5s` backend / `8.7s` UI card) loss models to estimate net gain. | `PIT_WINDOW_OPPORTUNITY` & `TYRE_DEGRADATION` findings -> `Agent 05` |
| **Agent 06: `IntegrityAgent`** | `pulse/integrity/agent.py` | All canonical `EventEnvelope` types | Translates envelopes into SIA `EvidenceAtom`s, `ReferenceFact`s (`session_t0`, `lap_start`, `configured_distance`, `track_geometry`), and `GuardFact`s (`STALLED`/`RESUMED`) via `PulseSiaBridge`; throttles 1 Hz `position_report`/`vehicle_speed` heartbeats (`12s` window); invokes `sia_core_v3.IntegrityEngine` (`tick(K)`, WAL persistence). | `IntegrityFinding` + `Assessment` chains in SIA ledger -> `Agent 05` + `/api/integrity/*` |
| **Agent 05: `ConsequenceFusionEngine`** | `pulse/agents/fusion.py` | Findings from Agents 01–04 + `IntegrityFinding` from Agent 06 | Cross-domain fusion with active integrity policy: updates driver states, tracks active SC/VSC regimes, creates `Assessment` cards (`CRITICAL`/`WARNING`/`POSITIVE`/`NEUTRAL`), supersedes prior assessments per driver, and applies SIA status policy (`DEGRADED -> REJECTED`, `UNKNOWN -> UNRESOLVED`, `SUSPECT -> PROVISIONAL`, `HEALTHY -> CONFIRMED`). | `Assessment` feed, tactical alerts, integrity alert badges -> `StateStore` -> SSE |

*(Note: `main/backend/pulse/intelligence/groq_client.py` defines `GroqRaceAnalyst`, an optional Groq LLM client, but **zero modules** in `main/` import or call `get_groq_analyst()` at runtime. Separately, `main/calibre_core/agents/` contains offline archetype classes `A1–A5` that are **not** executed in the FastAPI runtime.)*

```mermaid
sequenceDiagram
    participant E as Canonical EventEnvelope
    participant A1 as Agent 01 EventControl
    participant A2 as Agent 02 TrackState
    participant A3 as Agent 03 VehicleResponse
    participant A4 as Agent 04 TyreStrategy
    participant A6 as Agent 06 IntegrityAgent (SIA)
    participant A5 as Agent 05 ConsequenceFusion
    participant SS as StateStore + SSE

    par Parallel / Sequential Domain Dispatch
        E->>A1: Race control & flag state
        E->>A2: Sector hazard & weather grip
        E->>A3: Clean-air pace & car telemetry
        E->>A4: Tyre deg slope & pit window delta
        E->>A6: Content-addressed EvidenceAtom / Fact -> SIAWALStore
    end
    A1-->>A5: Neutralization & penalty findings
    A2-->>A5: Track hazard & wetness findings
    A3-->>A5: Pace deviation & momentum findings
    A4-->>A5: Pit window net saving & deg findings
    A6-->>A5: Scalar IntegrityFinding (integrity_state, finality_status)
    A5->>A5: Apply FindingStatus policy & supersede driver Assessment
    A5->>SS: Commit Assessment + DriverState + Integrity alert -> SSE broadcast
```

---

## 9. Scoped Integrity Algebra (SIA)

**`sia_core_v3`** (`main/sia_core_v3/sia_core/`) is a pure standard-library epistemic verification engine designed around zero hidden state and deterministic replay.

### 9.1 Four-State Distributive Lattice & Superpositions (`algebra.py`)
States form a total order:

$$\text{DEGRADED}\ (0) < \text{UNKNOWN}\ (1) < \text{SUSPECT}\ (2) < \text{HEALTHY}\ (3)$$

- **`AND` (meet):** `min(*states)` (defaults to `HEALTHY` if empty).
- **`OR` (join):** `max(*states)` (defaults to `DEGRADED` if empty).
- **`K_OF_N`:** `k`-th highest state (`sorted(s, reverse=True)[k - 1]`).
- **`StateSet` Superposition & Collapse:** Before open slots reach their deadline/cutoff, unresolved slots hold sets of admissible future states; lifted combinations yield `[lower, upper]` envelopes that **collapse** (`resolution_maturity`: `OPEN -> STATE_RESOLVED -> TUPLE_RESOLVED`) once open slots resolve or close.
- **`Timeline` Step Function:** Maps integer microsecond instants (`valid_time`) -> `IntegrityState`. Crucially, states are **`UNKNOWN` prior to their first breakpoint** (never retro-extended into the past).

### 9.2 Scope Locality, Typed Time & Origin Independence (`model.py`, `timeclass.py`, `contract.py`)
- **Five Hierarchical Scopes (`ScopeClass`):** `SESSION` -> `DRIVER_SESSION` -> `DRIVER_LAP` -> `SECTOR` -> `ZONE` (bound by `SCOPE_FIELDS`). Decisions are isolated per `decision_instance_id = "<contract_id>@<field1>|<field2>..."` so one corrupted car/lap cannot poison unrelated decisions (unless a shared `SESSION` reference fact fails, handled explicitly via `scope_covers`).
- **Typed Time Lattice:** Only semantic time classes can convert along reference-gated paths:
  - `LAP_RELATIVE` $\xrightarrow{+\text{lap\_start}}$ `SESSION_ELAPSED` $\xrightarrow{+\text{session\_t0}}$ `ABSOLUTE_UTC` (and inverse).
  - Non-timestamp classes (`LAP_DURATION`, `RECEIPT_TIME_ONLY`, `PROCESSING_TIME`, `UNKNOWN`) trigger `ILLEGAL_TIME_CLASS` if misused as instants.
- **Origin Closure (`OriginRegistry`):** Every `EvidenceAtom` declares `source_origins` (`S:...`) and `processing_origins` (`P:...`). The engine computes transitive upstream closures (e.g., both `F1_LIVE_TIMING`, `FASTF1`, and `JOLPICA_F1` trace to `F1_FOM_TIMING` in `DEFAULT_ORIGINS`). Two observations count as **independent corroboration** on the source axis **only if** their source closures are disjoint—preventing mirrored public feeds from masquerading as independent sensors.

### 9.3 Decision Evaluation Pipeline, Diagnosis & Resilience (`evaluator.py`, `engine.py`, `calibration.py`)
1. **Role Evaluation:** Evaluates every `evidence` and `reference` role against admissibility, `TimeClass` conversion, `FreshnessSpec` (`soft_us`, `hard_us`), `SlotSpec` (`deadline_us`, `lateness_us`), `AgreementSpec` (`abs_diff`, `relative_diff`, `discrete_equality`), and `CorroborationSpec` (`min_source_depth`, `min_processing_depth` computed via Bron-Kerbosch disjoint cliques).
2. **Cross-Role Constraints:** Evaluates `bounds`, `abs_diff`, `ratio`, `equals`, `linear`, and `interval` constraints across roles (e.g., `|T_lap - (T_end - T_start)| <= tol`, or Pattern P3 guard-band proximity emitting `WITHIN_UNCERTAINTY`).
3. **Minimal Hitting-Set Diagnosis (`diagnose`):** When conflicts occur within `diagnosis_budget = f`, computes all inclusion-minimal subsets of faulty dependency tokens. An observation is excluded **only if every minimal diagnosis eliminates it** (`EXCLUDED_FAULTS`); otherwise `DIAGNOSIS_AMBIGUOUS` or `FAULT_BUDGET_EXCEEDED`.
4. **Resilience ("Possible Worlds"):** Evaluates subsets of up to `resilience_cap_k` source origin failures to identify Single Points of Failure (`critical_origins`) and flag `COMMON_CAUSE_EXPOSURE` / `INSUFFICIENT_RESILIENCE`.
5. **Population Calibration (`estimate_bias`):** Uses exact `Decimal` medians across `(reference, measured)` pairs to emit session-scoped `calibration_bias` `ReferenceFact`s without breaking scope locality.

### 9.4 Five Active Runtime Contracts vs. 13 CALIBRE Catalogue Contracts
- **Active PULSE Runtime Contracts (`main/backend/pulse/integrity/contracts.py`):**
  1. `pit_speed` (`SECTOR`): `AND(timing_speed, vehicle_speed, configured_distance, track_geometry, calibration_bias)` — `timing_speed` & `vehicle_speed` require **`MANDATORY` `min_source_depth = 1`** and `resilience_requirement = 1`, with `speed_ratio` (`0.03`), `distance_check` (`10.0 cm`), and Pattern P3 `pit_speed_bounds` (`[0.0, 80.5]`, `uncertainty = 0.15`).
  2. `lap_time` (`DRIVER_LAP`): `AND(lap_record, lap_start, session_t0)` — bounds `[1.0, 300.0]`, `INFORMATIONAL` corroboration.
  3. `sector_time` (`SECTOR`): `sector_record` — bounds `[0.5, 120.0]`, `INFORMATIONAL` corroboration.
  4. `driver_position` (`DRIVER_LAP`): `position_report` — `discrete_equality`, `INFORMATIONAL` corroboration.
  5. `weather_observation` (`SESSION`): `weather_reading` — `abs_diff` (`1.0 °C` tolerance), `INFORMATIONAL` corroboration.
- **Companion CALIBRE Catalogue (`main/calibre_core/contracts/catalogue.py`):** Defines 13 formal contract specs `C01–C13` covering failure taxonomy `E1–E17` and patterns `P1–P9`.

### 9.5 Bitemporal Audit Chain & SQLite WAL (`verdict.py`, `wal.py`)
- **Dual Hashing:** Every `Assessment` separates:
  - `content_hash`: RFC 8785 Canonical JSON SHA-256 of immutable conclusion payload (excludes evaluation clock `evaluated_at`, preventing revision churn on unchanged ticks).
  - `record_hash`: SHA-256 of `(content_hash, previous_record_hash, revision_number, knowledge_time, reason)` chained from `GENESIS = "0"*64`.
- **Bitemporal Index & Pre-Admission Quarantine:** `as_of(instance_id, K)` retrieves the latest revision with `knowledge_time <= K` without mutating history. For sealed (`FINAL`) instances, valid `EvidenceAtom`s arriving post-finality trigger `POST_FINALITY_QUARANTINED` (stored in `sia_quarantine`) without mutating the finalized verdict (`SIA` invariant).
- **WAL Recovery (`SIAWALStore`):** Persists contracts, atoms, facts, guards, decisions, assessments, and quarantine rows in SQLite `journal_mode=WAL` (`data/sia_ledger.sqlite`), rebuilding `IntegrityEngine` state and running `verify_chain` on restart.

```mermaid
flowchart TB
    IN["Admitted Item (Atom / ReferenceFact / GuardFact)"] --> CHK{"Sealed Decision?"}
    CHK -- Yes --> Q["QUARANTINED\nsia_quarantine table\n(Sealed verdict immutable)"]
    CHK -- No --> LED["Append to Ledger (kt monotonic)\nPersist to SIAWALStore"]
    LED --> ROLE["1. Role Leaf Evaluation\n(Scope, TimeClass, Freshness, Disjoint Cliques)"]
    ROLE --> CONS["2. Cross-Role Constraints\n(bounds, abs_diff, ratio, linear, P3 band)"]
    CONS --> DIAG["3. Hitting-Set Diagnosis\n(budget <= f minimal diagnoses)"]
    DIAG --> RES["4. Resilience Profile\n(SPOF & k-origin loss simulation)"]
    RES --> ENV["5. Envelope & Collapse\nOPEN -> STATE_RESOLVED -> TUPLE_RESOLVED"]
    ENV --> HASH{"content_hash changed?"}
    HASH -- No --> REUSE["Update evaluated_at only\n(Zero revision churn)"]
    HASH -- Yes --> CHAIN["Mint Revision N+1\nCompute record_hash -> Save Assessment + WAL"]
```

---

## 10. Relationship Between PULSE, SIA Core v3, and CALIBRE Core

| Package | Location | Role & Boundaries | Coupling Evidence |
|---|---|---|---|
| **PULSE** | `main/backend/pulse/` | Active live/replay server: FastAPI API/SSE, SignalR live ingestion, Kafka/Flink integration, Agents 01–05 + Agent 06 bridge,ReplayController, Scientific Analytics. | Imports `sia_core` by prepending `main/sia_core_v3` to `sys.path` inside `pulse/__init__.py` & `integrity/agent.py`. Does **NOT** import `calibre_core` at runtime. |
| **SIA Core v3** | `main/sia_core_v3/sia_core/` | Zero-external-dependency epistemic kernel (`3.0.0`): distributive lattice, timelines, typed time, DEC evaluator, RFC 8785 JCS, hash chains, SQLite WAL. | Imported by both `main/backend/pulse/` and `main/calibre_core/`. Domain-agnostic (verified cleanly on ICU medical data in `test_sia_domain_independence.py`). |
| **CALIBRE Core** | `main/calibre_core/` | Companion v4 durable platform & offline research SDK: immutable `ArchiveBundle` creator & stdlib `standalone_verifier.py` (`calibre-manifest.json`), `BatchProfile` (`batch-v1`), `LOG_v1.0` `AdmissionLogWriter`, `SourcePack` regime graph, `ReferenceRegistry`, offline archetypes `A1–A5` & contract catalogue `C01–C13`. | `main/calibre_core/__init__.py` imports `sia_core`; `calibre_core/kafka_io.py` is a reverse compatibility alias pointing **to** `pulse.stream.kafka_io`; invoked by `main/scripts/archive_capture.py` and its 23 unit/historical tests, plus linked conceptually inside `AgentsPipelineView.tsx` target cards. |

---

## 11. Live Formula 1 SignalR Timing Integration

Introduced in commit `d418732`, PULSE now includes **direct live SignalR ingestion** against Formula 1's timing service (`livetiming.formula1.com`), complementing historical replay:

### How Live Ingestion Works
1. **Protocol Client (`main/backend/pulse/stream/live_timing.py`):**
   - Negotiates SignalR Core (`POST https://livetiming.formula1.com/signalrcore/negotiate?negotiateVersion=1` -> `wss://.../signalrcore?id=...`) with fallback to SignalR Legacy 1.5 (`GET /signalr/negotiate?connectionData=[{"name":"Streaming"}]&clientProtocol=1.5`), identifying as `User-Agent: BestHTTP`.
   - Subscribes by default to **12 public streams (`PUBLIC_STREAMS`)**: `Heartbeat`, `SessionInfo`, `SessionStatus`, `TrackStatus`, `LapCount`, `ExtrapolatedClock`, `WeatherData`, `DriverList`, `TimingData`, `TimingAppData`, `TopThree`, `RaceControlMessages`.
   - Supports **2 opt-in `.z` binary compressed streams (`TELEMETRY_STREAMS`)**: `CarData.z` and `Position.z` (server-gated to F1 TV Pro subscribers; decompressed via base64 + raw `zlib.decompress(..., -zlib.MAX_WBITS)`).
2. **Delta Merging (`F1LiveStateHub`):** Applies SignalR incremental delta patches (`M` messages and `R` initial snapshot frames, including dict-indexed array patches like `{"0": {...}, "3": {...}}`) into a coherent snapshot per stream.
3. **Envelope Translation (`F1LiveEnvelopeTranslator`):** Converts snapshots/updates into canonical `EventEnvelope`s (`RunMode.LIVE`, session `f1-live-current`, `SourceRef(source_type="F1_LIVE_TIMING", upstream="F1_FOM_TIMING")`, `DataRegime.PUBLIC`) covering driver positions, lap completions, sector times, stints, track/session flags, weather, race control messages, and optional car telemetry.
4. **Service Orchestration (`LiveTimingService` in `main/backend/pulse/stream/live_service.py`):**
   - Managed from `ReplayController` (stops any active replay cleanly when starting live mode) and exposed via `/api/live/status`, `/api/live/state`, `POST /api/live/start`, and `POST /api/live/stop`.
   - Feeds every live envelope into `ReplayEventProcessor.process_replay_event(env, publish=True)` (full Kafka+Flink or Memory bus -> Agents 01–06 -> SIA WAL pipeline) and pushes `LIVE_TIMING_UPDATED` frames over `/api/stream` SSE to `LiveTimingView.tsx`.
5. **Standalone Tools Outside FastAPI:**
   - `f1_live.py` (root): self-contained CLI printing SignalR snapshot/update lines as JSONL to stdout (`websockets` dependency only).
   - `f1_ui.py` (root): standalone local SSE HTML viewer (`ThreadingHTTPServer`) **binding `127.0.0.1:8000` by default**—note this conflicts with FastAPI's port `8000` unless `--port` is overridden.
   - `main/scripts/f1_live_cli.py`: CLI wrapper around `pulse.stream.live_timing`.

> **Governance & Historical Contrast Note:** Earlier pre-`d418732` documents stated PULSE never connects directly to `livetiming.formula1.com`. As implemented today, **unauthenticated SignalR live public streaming (`f1-live-current`) IS actively implemented and wired**, while offline scientific benchmarks remain strictly reproducible from cached OpenF1/FastF1 files. Operators should assess Formula 1 terms-of-service compliance in their deployment environment before enabling external SignalR connections in production.

---

## 12. Replay and Simulation Engine

- **Session Catalogue (`SESSION_REGISTRY`, 13 sessions in `pulse/sessions/registry.py`):** Includes `f1-2026-monaco-sim` (synthetic), `f1-2023-silverstone-race` (reconstructed LAB archive), `f1-2026-suzuka-race`, 7 historical controversy captures (`f1-2021-abu-dhabi`, `f1-2021-belgium`, `f1-2021-saudi-arabia`, `f1-2023-austria`, `f1-2023-australia`, `f1-2024-united-states`, `f1-2023-las-vegas`), `2` empty preview entries (`f1-2026-suzuka-preview`, `f1-unloaded-preview`), and `f1-live-current` (`AVAILABLE_LIVE`).
- **Deterministic Seek & Checkpointing (`ReplayController`):**
  - Reads JSONL captures into memory-bounded timeline order; supports play, pause (`WAL.pause_sync_engine`), resume (`WAL.resume_sync_engine`), speed multipliers `[0.25, 0.5, 1.0, 2.0, 5.0]`, reset (which clears capture runs, resets agents/SIA/StateStore, and bumps retired run epoch), and seek (`0..N-1`).
  - Captures state snapshots every `CHECKPOINT_INTERVAL = 2000` events (capped at `MAX_CHECKPOINTS_PER_SESSION = 35` uniformly across long captures), serializing `StateStore`, domain agent states, and `IntegrityEngine.export_state()`.
  - On warm `seek(target)`, restores the nearest prior checkpoint (`<= target`) and replays only the remaining delta locally (`publish=False`, bypassing external Kafka broker publication while preserving identical local SIA/agent outputs); corrupt checkpoints fall back automatically to a clean `seek(0)` cold rebuild.

```mermaid
flowchart TD
    START["POST /api/replay/start or select(session_id)"] --> LOAD["Load Session JSONL -> Capture Queue"]
    LOAD --> RUN["Playback Loop (speed in 0.25x..5.0x)\nprocess_replay_event(env, publish=True)"]
    RUN --> CKPT{"idx % 2000 == 0\n(< 35 checkpoints)?"}
    CKPT -- Yes --> SAVE["Snapshot StateStore + Agents + SIA.export_state()"]
    CKPT -- No --> RUN

    SEEK["POST /api/replay/seek?target_index=K"] --> PAUSE["Pause loop + pause WAL sync"]
    PAUSE --> LOOK{"Nearest Checkpoint <= K?"}
    LOOK -- Hit --> RESTORE["Restore Snapshot + SIA.restore_state()\nRebuild K - ckpt locally (publish=False)"]
    LOOK -- Miss / Corrupt --> COLD["Reset State + Replay 0..K locally (publish=False)"]
    RESTORE & COLD --> SYNC["Resume WAL sync + SIA verify_chain()"]
    SYNC --> SSE_OUT["Broadcast REPLAY_SEEK SSE Snapshot"]
```

---

## 13. Scientific Methodology and Analytics

Implemented in `main/backend/pulse/analytics/` (`pace_and_tyre.py`, `baseline_comparison.py`, `generalization_phase_j.py`):

- **Strictly Causal Evaluation Protocol:** On every lap `L`, predictors must call `predict_baseline()` **before** observing lap `L` (`observe_lap()`). Inter-car gaps are reconstructed strictly from same-lap `LapStartTime` timestamps `<= my_start` (zero future-lap peeking).
- **Clean-Air Tri-State (`CleanAirStatus`):** `CLEAN_AIR_CONFIRMED` when running track interval `>= 1.8s` (or `position == 1` and not pitting); `TRAFFIC_AFFECTED` when `< 1.8s` or pitting; `CLEAN_AIR_UNKNOWN` when interval telemetry is missing (`None`), non-finite, or unconfirmed.
- **Rolling Clean-Air Pace Estimator (`RollingCleanAirPaceEstimator`):** Maintains bounded causal rolling windows of clean-air green laps; screens outliers via rolling median + MAD; compensates fuel burn via `estimate_fuel_burn_rate()` (`(100.0 / total_laps) * 0.035` clamped to `[0.045, 0.095] s/lap`, fallback `0.060 s/lap` when `total_laps < 15` or unknown); applies Bayesian hierarchical shrinkage toward session compound priors; and estimates prediction intervals (`PI95`).
- **6-Baseline Comparison & Phase J Generalization (`reports/benchmarks/`):**
  - Evaluated across `6` FastF1 races (`3` calibration + `2` holdout + `1` edge case `2021 Belgium`) and `11` unseen `2023–2024` OpenF1 races (`17` races total), with `2,000`-replicate **stint-clustered block bootstrap** confidence intervals accounting for positive within-stint lag-1 autocorrelation (`~+0.37..+0.40`).
  - **Empirical Tradeoff Disclosed Honestly:** On calm, steady green-flag laps (`LORO-16` common subset), `previous_lap` lag-1 persistence achieves lower raw point MAE (`0.4868s` vs `0.5239s` in `baseline_comparison` Phase J data). PULSE's advantage lies in **tail-risk RMSE suppression (`2.3170s -> 1.0300s`)**, **post-restart recovery (`<= 5` laps after SC/VSC/Red: `1.9416s -> 0.7616s`)**, and **principled abstention** on unstable/red-flag races (e.g., `2021 Belgium` abstains `0/13`).
  - **Known Harness Divergences:** The Phase J benchmark harness wraps predictions in a calibrated conformal interval yielding `93.91%–94.41%` PI95, whereas the live runtime `RollingCleanAirPaceEstimator.predict_baseline()` currently yields `90.40%` PI95; furthermore, `is_wet` checks `comp in {"INTERMEDIATE", "WET"}` after `normalize_compound()` returns `"I"`/`"W"`, omitting damp/drying wet stints unless updated.

---

## 14. Circuits and Track Geometry

- **11 Supported Circuits (`main/backend/pulse/circuits/`):** `albert_park`, `cota`, `jeddah`, `las_vegas`, `lusail` (*added in `d418732`, `qa-2004`, `5,380 m`*), `monaco`, `red_bull_ring`, `silverstone`, `spa`, `suzuka`, and `yas_marina`, resolved with fuzzy aliases (`"losail"` / `"qatar"` -> `"lusail"`, `"abu dhabi"` -> `"yas_marina"`, etc.).
- **Coordinate System & Provenance Boundary (`circuits/data/README.md`):** Uses `LOCAL_NORMALIZED_1000` 2D SVGs derived via local equirectangular projection from MIT-licensed `bacinger/f1-circuits` OpenStreetMap `LineString` GeoJSONs. Because `bacinger/f1-circuits` provides centrelines only, `inner_boundary`, `outer_boundary`, `pit_lane.path`, and `drs_zones` were intentionally cleared on updated circuits, and corner pins were remapped by along-track progress (not FIA survey ground truth).
- **Arc-Length Car Interpolation:** Both `catalogue.py` (`interpolate_track_position`) and `TrackMap.tsx` (`buildSplineDistanceIndex` + `requestAnimationFrame` lerp) interpolate progress `0.0..1.0` smoothly along cumulative Euclidean segment length, parking `RETIRED` cars into an inset pit bay.

---

## 15. Backend REST API, SSE Streaming, and Security

### Endpoints (`main/backend/pulse/api/router.py` & `integrity/router.py`)
- **Health & Meta:** `GET /`, `GET /api/health`, `GET /api/pipeline/status`, `GET /api/pipeline/verification-runs`, `GET /api/pipeline/verification-runs/{run_id}`, `GET /api/pipeline/lineage`, `GET /api/circuits`, `GET /api/circuit/{circuit_id}`, `GET /api/operations`
- **Sessions & Snapshot State (`GET`):** `/api/session`, `/api/sessions`, `/api/sessions/{session_id}`, `/api/sessions/{session_id}/metadata`, `/api/sessions/{session_id}/drivers`, `/api/sessions/{session_id}/drivers/{driver_number}`, `/api/sessions/{session_id}/timeline`, `/api/sessions/{session_id}/track`, `/api/sessions/{session_id}/strategy`, `/api/sessions/{session_id}/assessments`, `/api/drivers`, `/api/telemetry/{driver_number}`, `/api/timeline`, `/api/assessments`, `/api/assessments/{assessment_id}`, `/api/findings`, `/api/findings/{finding_id}`, `/api/agents`, `/api/agents/metrics`, `/api/strategy`, `/api/track`, `/api/race-control`, `/api/snapshot`, `/api/runs`, `/api/runs/{run_id}`
- **Live F1 SignalR Endpoints:**
  - `GET /api/live/status`, `GET /api/live/state`
  - `POST /api/live/start` (`LiveStartPayload`: `streams`, `include_telemetry`, `protocol`, `host`), `POST /api/live/stop` *(Auth protected)*
- **Replay & Simulation Mutators *(All Auth Protected)*:**
  - `POST /api/sessions/select` (`SessionSelectPayload`)
  - `POST /api/replay/start`, `/pause`, `/resume`, `/reset`, `/seek`, `/speed`, `/{action}`
  - `POST /api/runs/{run_id}/controls`
- **SIA Integrity Endpoints (`/api/integrity/*`):**
  - `GET`: `/summary`, `/ledger`, `/contracts`, `/decisions`, `/verdicts`, `/verdicts/{instance_id}`, `/verdicts/{instance_id}/history`, `/verdicts/{instance_id}/explain`, `/verdicts/{instance_id}/as-of`, `/verify`, `/quarantine`
  - `POST /api/integrity/lab-scenario` *(Auth Protected — injects 3 built-in fault drills: Monaco bias, silent feed stall, or conflicting multi-origin speed)*
- **Real-Time SSE (`GET /api/stream`):**
  - Pushes initial `SNAPSHOT`, optional ring-buffered catch-up events (up to `500`), heartbeats (`PING`), and **9 typed event categories**: `SESSION_SELECTED`, `REPLAY_STARTED`, `REPLAY_PAUSED`, `REPLAY_RESUMED`, `REPLAY_RESET`, `REPLAY_SEEK`, `REPLAY_SPEED`, `AGENT_PIPELINE_UPDATED`, and `LIVE_TIMING_UPDATED`.
  - Atomically caps concurrent listeners via `StateStore.try_add_listener(Settings.max_sse_listeners)` (default `64`), returning HTTP `429` if exhausted.

### Security Model (`pulse/config.py`, `pulse/api/security.py`)
- **Fail-Closed Control Plane:** `Settings.validate_security_posture()` enforces at startup that if `PULSE_REQUIRE_CONTROL_AUTH=True` and `PULSE_HOST` is non-loopback or `PULSE_API_KEY` is required for shared access, startup/control calls fail closed. At request time, `require_control_api_key` requires `X-PULSE-API-Key` or `Authorization: Bearer <token>`, returning HTTP `503` if auth is required but no `PULSE_API_KEY` is configured, and HTTP `401` on invalid credentials.
- **Transport Auth Gap in Default UI:** `main/frontend/src/api.ts` and `api/integrity.ts` do **not** attach `X-PULSE-API-Key` headers by default; browser-triggered POST actions require either `PULSE_REQUIRE_CONTROL_AUTH=false` on trusted `127.0.0.1` loopback dev environments or an API proxy injecting credentials. Read `GET` routes, SSE, SQLite WAL files, and Docker KRaft intra-cluster channels do not implement TLS/RBAC/OIDC.

```mermaid
flowchart LR
    UI["React Cockpit\n(main/frontend :5173)"] -->|"Vite Proxy /api -> :8000\nSSE GET /api/stream"| SEC{"Method Type?"}
    SEC -->|GET / SSE| LIM{"SSE Listeners < 64?"}
    LIM -- No --> R429["HTTP 429 Too Many Listeners"]
    LIM -- Yes --> STREAM["FastAPI StateStore -> Snapshot / Updates"]
    SEC -->|"POST Mutator (13 routes)"| AUTH{"PULSE_REQUIRE_CONTROL_AUTH?"}
    AUTH -- False & Loopback --> EXEC["Execute Replay / Session / Live / Lab"]
    AUTH -- True & Empty Key --> R503["HTTP 503 Not Configured"]
    AUTH -- True & Valid Key --> EXEC
    AUTH -- True & Bad/Missing Key --> R401["HTTP 401 Unauthorized"]
```

---

## 16. Frontend Cockpit Architecture

Built with React 19, TypeScript, and Vite (`main/frontend/`):
- **Primary Header & Playback Strip (`AppHeader.tsx`, `ReplayControls.tsx`):** Selects session (`12` dropdown choices incl. `f1-live-current` + circuit badge), connects live SSE with automatic snapshot reconciliation on reconnect, and hosts **6 primary `PulseView` tabs**:
  1. **`trackside` (`Trackside`):** Interactive SVG `TrackMap` (layer toggles, zoom/pan, clickable timing gates), `ParticipantShelf` (Track/Pit/Out filtering), Race Control timeline, `ImpactCard` feed + `EvidenceDrawer`, expandable `TacticalDrawer` (`PitWindowCard` + sector weather), and `DriverTelemetryModal` (`1s` polled telemetry channels + 10s SVG history chart).
  2. **`live` (`Live F1 Timing` — `LiveTimingView.tsx`):** Connects to `/api/live/{status,state,start,stop}` and `LIVE_TIMING_UPDATED` SSE frames; displays SignalR stream subscription pills, live timing tower (pos, driver, compound, gap, last lap, sector badges), extrapolated clock, weather telemetry, and live FIA race control messages.
  3. **`integrity` (`Integrity Board` — `IntegrityMatrix.tsx` + `DecisionInspector.tsx`):** Contract coverage matrix, verdict ledger, `ThresholdMarginGauge` (Pattern P3 guard band visual), revision timeline, SHA-256 hash copy/verification trigger, and quarantine drawer.
  4. **`logic_lab` (`SIA Logic Lab` — `SiaLogicLabView.tsx`):** Interactive visualizers across 4 workspaces—`SuperpositionView` (lattice bounds + open slots), `EntanglementGraph` (origin closure DAG + SPOF highlight), `ContextualityDag` (atom-to-contract isolation), and `StateAlgebraTree` (`MEET`/`JOIN`/`K_OF_N` interactive evaluator).
  5. **`agents` (`Agents & Pipeline` — `AgentsPipelineView.tsx`):** Live latency (`p50`/`p95`), processed counts, last findings drawer across Agents `01–06`, runtime topic topology, and reference documentation mapping to CALIBRE `A1–A5` archetypes.
  6. **`replay` (`Replay & Audit` — `ReplayAuditView.tsx`):** Hash-chain integrity runner (`/api/integrity/verify`), bitemporal `as_of(K)` time-travel query console, checkpoint status, and Fault Scenario Lab injector (`POST /api/integrity/lab-scenario`).

---

## 17. Databases, Storage, and Datasets

```mermaid
flowchart LR
    subgraph Caches["Offline Caches & Captures (Root data/ & captures/)"]
        FF1["data/fastf1_cache/\n6 FastF1 races + fastf1_http_cache.sqlite"]
        OF1["data/openf1_cache/\n11 unseen 2023-2024 OpenF1 JSONs"]
        CORP["data/f1_corpus/\n10 controversy race JSONs"]
        CAP["captures/* (10 sessions)\nenvelopes.jsonl + manifests"]
        SR_LIVE["Live SignalR Feed\n(f1-live-current)"]
    end

    subgraph RuntimeDB["Runtime Persistence (SQLite WAL)"]
        PV["data/pulse_verdicts.sqlite (+ -wal/-shm)\nTable: verdicts (topic, partition, offset)\nSnapshot count: 13,368 rows"]
        SIA_DB["data/sia_ledger.sqlite (+ -wal/-shm)\n7 tables: contracts, atoms, facts, guards,\ndecisions, assessments, quarantine\nSnapshot: 2,780 assessments, 523 decisions"]
        DEV_DB["main/backend/data/sia_ledger.sqlite\nCWD dev ledger (5 contracts, 0 assessments)"]
    end

    subgraph Archive["Research & Companion Artifacts"]
        REPS["reports/\nbenchmarks/*.json + phase_k_independent_audit/"]
        CAL_ARC["main/calibre_core/\nSelf-verifying v4 ArchiveBundle format"]
    end

    FF1 & OF1 --> CORP & REPS
    CAP & SR_LIVE --> PV & SIA_DB
```

| Storage Artifact | Schema / Contents (Observed) | Writer(s) | Purpose |
|---|---|---|---|
| `data/pulse_verdicts.sqlite` | `verdicts (topic, partition, offset, key, value, created_at_utc)` (`13,368` rows + active `-wal`/`-shm`) | `IdempotentVerdictSink` in `main.py` (`KAFKA` mode) | Prevents reprocessing identical `(topic, partition, offset)` Kafka records on consumer restart |
| `data/sia_ledger.sqlite` | `sia_contracts` (`15`), `sia_atoms` (`1,783`), `sia_facts` (`253`), `sia_guards` (`0`), `sia_decisions` (`523`), `sia_assessments` (`2,780`), `sia_quarantine` (`345`) + `sqlite_sequence` | `SIAWALStore` (`PULSE_SIA_WAL_PATH`, default `data/sia_ledger.sqlite`) | Durable append-only SIA ledger, revision chains, and quarantine audit log |
| `main/backend/data/sia_ledger.sqlite` | Same SIA WAL schema (`5` contracts, `0` atoms/decisions/assessments) | Backend when started with CWD `main/backend` using relative default | Pre-seeded contract store artifact created when launched outside repo root |
| `data/f1_corpus/`, `data/fastf1_cache/`, `data/openf1_cache/` | 10 FastF1/Jolpica controversy bundles, 6 `.ff1pkl` races + HTTP cache DB, 11 OpenF1 race bundles | `acquire_f1_corpus.py`, `run_phase_j_generalization.py` | Strictly offline reproducible scientific evaluation inputs |
| `captures/<session_id>/` | 10 session directories (`envelopes.jsonl`, `capture_manifest.json`, `entry_list.json`, `session_info.json`, plus extra telemetry/RC logs on Silverstone) | `acquire_historical_race.py`, `generate_*_telemetry.py` | Deterministic `ReplayController` session inputs |

---

## 18. Configuration and Environment Variables

All backend configuration flows through `main/backend/pulse/config.py` (`Settings(BaseSettings)` with `env_prefix="PULSE_"` reading `.env`, `../.env`, `../../.env`). **Never store or print actual secrets from `.env` in documentation.**

| Variable | `Settings` Field | Default in `config.py` | Purpose & Operational Impact |
|---|---|---|---|
| `PULSE_ENV` | `env` | `"dev"` | Environment mode tag (`dev`, `prod`, etc.) |
| `PULSE_HOST` | `host` | `"127.0.0.1"` | FastAPI bind host (loopback fail-safe by default) |
| `PULSE_PORT` | `port` | `8000` | FastAPI listen port |
| `PULSE_CORS_ORIGINS` | `cors_origins` | `"http://localhost:5173,http://127.0.0.1:5173"` | Comma-separated CORS allowlist |
| `PULSE_API_KEY` | `api_key` | `""` | Control-plane token expected in `X-PULSE-API-Key` or `Authorization: Bearer` *(secret in `.env`)* |
| `PULSE_REQUIRE_CONTROL_AUTH` | `require_control_auth` | `True` | Enforces key checks on the `13` POST mutators; fails closed HTTP `503` if key is blank when enabled |
| `PULSE_TRANSPORT_MODE` | `transport_mode` | `"KAFKA"` | `"KAFKA"` (KRaft + Flink) or `"MEMORY"` (`PulseEventBus` in-process) |
| `PULSE_KAFKA_BOOTSTRAP_SERVERS` | `kafka_bootstrap_servers` | `"localhost:19092,localhost:19093,localhost:19094"` | Comma-separated Kafka broker endpoints |
| `PULSE_KAFKA_GROUP_ID` | `kafka_group_id` | `"pulse-api-v1"` | Configured consumer group prefix *(note: `main.py` hardcoded `"pulse-backend-normalised-consumer-v2"`)* |
| `PULSE_DRIVER_PARTITIONS` | `driver_partitions` | `11` | Partition count for driver-keyed Kafka topics |
| `PULSE_KAFKA_EOS` | `kafka_eos` | `1` | Requests transactional/idempotent Kafka semantics |
| `PULSE_FLINK_REST_URL` | `flink_rest_url` | `"http://127.0.0.1:8081"` | Apache Flink JobManager REST API endpoint |
| `PULSE_FLINK_REQUIRED` | `flink_required` | `False` | If `True`, backend checks fail without an active Flink normalizer job |
| `PULSE_SIA_WAL_PATH` | `sia_wal_path` | `"data/sia_ledger.sqlite"` | Path to SIA SQLite WAL database (set to temp path during isolated test runs!) |
| `PULSE_MAX_SSE_LISTENERS` | `max_sse_listeners` | `64` | Hard limit on simultaneous `/api/stream` SSE connections |
| `PULSE_REPLAY_SPEED` | `replay_speed` | `1.0` | Initial replay playback multiplier |
| `PULSE_GROQ_ENABLED` | `groq_enabled` | `True` | Feature flag for `GroqRaceAnalyst` *(present in config; `groq_client.py` currently unused at runtime)* |
| `PULSE_GROQ_API_KEY` | `groq_api_key` | `""` | API key for Groq *(secret in `.env`)* |
| `PULSE_GROQ_MODEL` | `groq_model` | `"openai/gpt-oss-120b"` | Target Groq model ID (`main/backend/.env.example` lags with older string) |
| `VITE_API_BASE_URL` | Frontend `api.ts` | `""` (empty -> Vite `/api` proxy) | Optional backend URL override at frontend build/dev time |
| `VITE_PULSE_API_KEY` | Frontend `api.ts` | *(not wired in `postJson()`)* | Declared in env notes; current `postJson()` does not transmit API keys automatically |

*(Note: `main/backend/.env.example` contains older placeholder values such as `localhost:9092` and `PULSE_GROQ_ENABLED=false`; `config.py` defaults take precedence when omitted from `.env`.)*

---

## 19. Running the System Locally

### Prerequisites
- Python **3.11+** (tested in environment with **3.13.12**)
- Node.js **20+** / npm (tested with **v22.22.2**)
- Docker Engine + Docker Compose (needed for `KAFKA` mode; optional in `MEMORY` mode)

### Option A: Full Distributed Stack (`KAFKA` + Flink + Backend + Frontend)

```powershell
# 1. Start 3-broker Kafka KRaft + Flink 1.18.1 + Kafka UI from repo root
cd E:\Caliberv2
docker compose -f docker-compose.kafka.yml up -d --build

# 2. Verify / ensure Kafka topic catalogue
$env:PYTHONPATH = "E:\Caliberv2;E:\Caliberv2\main\backend;E:\Caliberv2\main\sia_core_v3"
python -m pulse.stream.kafka_io --bootstrap localhost:19092 --verify

# 3. Start FastAPI backend from repo root (so relative data/sia_ledger.sqlite resolves cleanly)
uvicorn pulse.main:app --host 127.0.0.1 --port 8000

# 4. In a second terminal, start the React Mission Control Cockpit (Vite dev server)
cd E:\Caliberv2\main\frontend
npm install
npm run dev
```

- **Cockpit UI:** `http://localhost:5173` (Vite proxies `/api/*` -> `http://127.0.0.1:8000`)
- **Backend Health / OpenAPI:** `http://127.0.0.1:8000/api/health`
- **Flink Dashboard:** `http://127.0.0.1:8081`
- **Kafka UI:** `http://localhost:8080`

### Option B: Lightweight In-Memory Stack (`MEMORY` mode, No Docker)

```powershell
cd E:\Caliberv2
$env:PYTHONPATH = "E:\Caliberv2;E:\Caliberv2\main\backend;E:\Caliberv2\main\sia_core_v3"
$env:PULSE_TRANSPORT_MODE = "MEMORY"
$env:PULSE_REQUIRE_CONTROL_AUTH = "false"   # Dev loopback only; never disable on shared interfaces
uvicorn pulse.main:app --host 127.0.0.1 --port 8000
```

### Option C: Standalone Live F1 SignalR CLI / Viewer

```powershell
# Stream live public SignalR JSONL to stdout
python E:\Caliberv2\f1_live.py --no-heartbeat

# Or use the integrated module CLI wrapper
python E:\Caliberv2\main\scripts\f1_live_cli.py --no-heartbeat --seconds 30

# Or run the standalone HTML viewer on an alternate port if FastAPI is already on :8000
python E:\Caliberv2\f1_ui.py --port 8005
```

### Shutdown

```powershell
# Stop FastAPI / Vite with Ctrl+C (triggers clean ScenarioRunner, LiveTimingService, Consumer & WAL shutdown)
# Tear down Kafka + Flink containers:
docker compose -f E:\Caliberv2\docker-compose.kafka.yml down
```

---

## 20. Testing, Benchmarks, and Verification

### Automated Test Suites (Current Static Inventory Across `36` `test_*.py` Files)

| Suite Directory | Test Files | `def test_` Functions | Collected Pytest Items (Read-Only) | Cluster Needed | Scope |
|---|---|---|---|---|---|
| `main/sia_core_v3/tests/` | `6` | `90` | `276` | No | Lattice axioms, RFC 8785 vectors, typed time, formal invariants, domain independence (ICU), durability & quarantine |
| `main/calibre_core/tests/` | `3` | `23` | `23` | No | Durable archives, stdlib verifier, A1–A5 agents & C01–C13 contracts, historical controversy scenarios |
| `main/backend/tests/` *(non-T2)* | `26` | `165` | `165` | No | APIs, security fail-closed posture, Agents 01–06, fusion, replay checkpoints/seek, scientific semantics, live SignalR ingestion (`6` new tests in `d418732`) |
| **Non-T2 Combined** | **`35`** | **`278`** | **`464`** | **No** | **Full offline + mocked streaming verification suite** |
| `main/backend/tests/test_kafka_integration_t1_t10.py` | `1` | `10` | `10` | Yes (KRaft + Flink) | `T1–T10` broker chaos, `RF=3`/`min.isr=2`, rebalance, idempotent SQLite sink, DLQ, static membership |
| **Total Repository Pytest** | **`36`** | **`288`** | **`474`** | Mixed | — |

### Running Checks Safely (Isolating WAL & Working Tree)

> **Important:** Unisolated pytest runs execute backend endpoints and benchmarks that can mutate tracked files (`data/sia_ledger.sqlite`, `main/backend/data/sia_ledger.sqlite`, or benchmark JSONs). Always direct `PULSE_SIA_WAL_PATH` to a temporary directory before running backend tests cleanly.

```powershell
cd E:\Caliberv2
$env:PYTHONPATH = "E:\Caliberv2;E:\Caliberv2\main\backend;E:\Caliberv2\main\sia_core_v3"
$env:PULSE_SIA_WAL_PATH = "$env:TEMP\pulse_test_sia.sqlite"

# Offline non-T2 test suite (464 collected items)
python -m pytest main/sia_core_v3/tests main/calibre_core/tests main/backend/tests --ignore=main/backend/tests/test_kafka_integration_t1_t10.py

# Kafka T1-T10 chaos suite (requires docker-compose.kafka.yml up)
python -m pytest main/backend/tests/test_kafka_integration_t1_t10.py

# Documentation canonical integrity check (12 canonical docs)
python main/scripts/check_docs.py

# Frontend TypeScript & Vite production build check
cd E:\Caliberv2\main\frontend && npm run build
```

**Historical Independent Reproduction Baseline:** Prior to the `07283f7` restructuring and `d418732` live ingestion additions, Phase K (`reports/phase_k_independent_audit/` on commit `fbc05d3`) independently reproduced `457/457` non-T2 tests, `10/10` T1–T10 chaos tests, `11.04 ev/s` internal (`9.59 ev/s` startup-inclusive) Tier 2 sustained E2E streaming with `1,187/1,187` SQLite WAL hash parity, `541/541` L15 WAL restart chain recovery, and exact `0`-diff scientific JSON reproduction. Post-`07283f7` / pre-`d418732` migration checks recorded `458` passing non-T2 tests (`docs/obsidian-codebase-map/Audit/Audit Summary.md`). Post-`d418732` test execution metrics are not claimed until executed with isolated temp WAL paths.

---

## 21. Known Limitations, Architectural Boundaries, and Discrepancies

The following code/documentation realities are verified directly in the current codebase:

1. **Pre-Admission Quarantine Scope Bypass for Non-SESSION `ReferenceFact`s (`main/sia_core_v3/sia_core/engine.py:180-194`):** While `ScopeClass` is now imported (line `19`) and `EvidenceAtom` finality quarantine checks exact role scopes, `_has_open_target_for_fact()` still checks `r.kind == "reference" and r.fact_type == fact.fact_type` across open instances without verifying `scope_in`/`scope_covers`.
2. **Multidimensional SIA Collapse in Runtime Fusion (`main/backend/pulse/integrity/agent.py` & `agents/fusion.py`):** `IntegrityAgent` forwards scalar `integrity_state` + `finality_status` inside `Finding.result` rather than the full `roles`/`witnesses`/`diagnosis`/`resilience` structure, and `ConsequenceFusionEngine` stores `_integrity_alerts` keyed by `(session_id, driver_num)` rather than `(session_id, driver_num, contract_id)`, allowing later contracts to overwrite earlier driver alerts.
3. **Pattern P3 Guard Band State (`main/sia_core_v3/sia_core/evaluator.py:536-556`):** `WITHIN_UNCERTAINTY` emits an informational witness when a bounds constraint lies within uncertainty `±unc` of `[lo, hi]`, yet constraint `state` still remains `HEALTHY` inside bounds (`ok = True`).
4. **Uncatalogued Integrity Topic (`main/backend/pulse/stream/kafka_io.py:77-172` vs `topics.py:67`):** `pulse.agent.integrity.findings.v1` is in `ALL_TOPICS` (`topics.py`) and used at runtime, but omitted from `build_topic_catalogue()` (`70` `TopicSpec` entries), leaving `--verify` blind to it and risking `RF=1 < min.isr=2` auto-creation failures under `acks="all"`.
5. **Post-Flink Driver Partition Scatter (`normalizer_job.sql`):** `upsert-kafka` sinks key `pulse.norm.*` by `event_id`, scattering a driver's normalized events across multiple partitions downstream of Flink despite `DriverSlots` partitioning on raw ingestion.
6. **Dual Uncoordinated SQLite WALs & Relative CWD Ledger:** `main.py` hardcodes `"data/pulse_verdicts.sqlite"` in `KAFKA` mode independently of `Settings.sia_wal_path` (`data/sia_ledger.sqlite`), with no 2PC across both SQLite DBs and Kafka consumer commits. Launching backend inside `main/backend/` rather than repo root writes to `main/backend/data/sia_ledger.sqlite` instead of root `data/sia_ledger.sqlite`.
7. **Scientific Evaluation Compound Check (`baseline_comparison.py:233`, `generalization_phase_j.py:233`):** `is_wet` compares `comp in {"INTERMEDIATE", "WET"}` even though `normalize_compound()` returns `"I"` / `"W"`, excluding dry/damp intermediate laps lacking simultaneous rainfall sensor flags; additionally, `RollingCleanAirPaceEstimator.predict_baseline()` outputs `90.40%` PI95 in runtime vs `94.28%–94.41%` conformal intervals wrapped inside `baseline_comparison.py`.
8. **Unused `GroqRaceAnalyst` (`pulse/intelligence/groq_client.py`):** Configured in `Settings` (`groq_enabled=True`), yet unimported and uninvoked anywhere in `main/`.
9. **Frontend Mutator Auth, Header Layout & Copy Caveats:** `main/frontend/src/api.ts` `postJson()` sends no `X-PULSE-API-Key` header; `AppHeader.tsx` comments still mention `"5 views"` (`6` implemented tabs); `SessionInfo` TypeScript union in `types.ts` omits `'AVAILABLE_LIVE'`; Phase K screenshot evidence documented header overlap (`#circuit-select` over `Replay & Audit`) at `1600x1000` viewport width; and `ParticipantShelf`/`DriverTelemetryModal` display static `"Live CAN-Bus"` copy on capture archives.
10. **Container Build Context (`main/backend/Dockerfile`) & `f1_ui.py` Port:** `main/backend/Dockerfile` builds from `main/backend/` copying `pulse/` only (cannot resolve `../sia_core_v3` unless mounted/repackaged cleanly); root `f1_ui.py` binds `:8000` by default, conflicting with FastAPI if both run on port `8000`.
11. **Track Geometry Boundaries (`main/backend/pulse/circuits/data/README.md`):** Updated `bacinger/f1-circuits` GeoJSON maps clear `inner_boundary`, `outer_boundary`, `pit_lane.path`, and `drs_zones`, so `TrackMap.tsx` renders centreline geometry only (pit bay animates `RETIRED` cars only).

---

## 22. Further Exploration

For detailed design ledgers, chronological phase diffs, interactive graph views, and primary Phase K audit artifacts:

- **Canonical Documentation Index:** [docs/DOCUMENTATION_INDEX.md](docs/DOCUMENTATION_INDEX.md)
- **Chronological Release History:** [CHANGELOG.md](CHANGELOG.md)
- **Obsidian Knowledge Graph Entrypoint:** [docs/obsidian-codebase-map/](docs/obsidian-codebase-map/) (`00 - Start Here.md`)
- **Phase K Independent Reproduction Audit:** [reports/phase_k_independent_audit/AUDIT_EXECUTIVE_SUMMARY.md](reports/phase_k_independent_audit/AUDIT_EXECUTIVE_SUMMARY.md)
