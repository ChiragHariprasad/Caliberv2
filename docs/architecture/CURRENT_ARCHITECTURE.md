# PULSE Current System Architecture

**System:** PULSE — Predictive Unified Live Stream & Integrity Engine *(reorganized cleanly under `main/` in commit `07283f7`)*  
**Branch / Baseline:** `complete_rewamp` *(post-Phase-J/K restructuring `07283f7` & live SignalR commit `d418732`)*  
**Primary Domain:** Formula 1 race telemetry, neutralisation events, pace estimation, tyre degradation, strategy advisory, live SignalR ingestion, and causal evidence integrity.

---

## 1. High-Level Overview & Execution Modes

PULSE separates **domain-independent cryptographic evidence verification** (`main/sia_core_v3`), **canonical event ingestion & stream normalization** (Apache Kafka KRaft + Apache Flink SQL v3), **live F1 SignalR ingestion** (`live_timing.py`, `live_service.py`), **asynchronous specialist race-intelligence synthesis** (`main/backend/pulse/agents/`), **deterministic replay & keyframe checkpoints** (`main/backend/pulse/replay/`, `main/backend/pulse/state/`), and a **6-view React 19 broadcast cockpit** (`main/frontend/`).

| Runtime Dimension | Mode / Option | Ingestion & Transport | Primary Purpose |
| :--- | :--- | :--- | :--- |
| **Transport (`PULSE_TRANSPORT_MODE`)** | **`KAFKA`** *(default)* | 3-broker KRaft Kafka (`localhost:19092..19094` host, `kafka-1..3:29092` internal) + Flink 1.18.1 SQL (`normalizer_job.sql`, `upsert-kafka`) + `IdempotentVerdictSink` (`data/pulse_verdicts.sqlite`) | Multi-broker fault tolerance, partitioned fan-out, Flink canonical normalization |
| **Transport (`PULSE_TRANSPORT_MODE`)** | **`MEMORY`** | In-process `PulseEventBus` + `StreamNormalizer` | Reproducible offline FastAPI runs, pytest integration & replay benchmarks |
| **Run Mode (`RunMode`)** | **`REPLAY`** | `ReplayController` streaming `captures/<session>/envelopes.jsonl` with keyframe checkpoints | Deterministic historical playback & checkpointed seek |
| **Run Mode (`RunMode`)** | **`LIVE`** *(commit `d418732`)* | `LiveTimingService` (`livetiming.formula1.com` SignalR Core / Legacy 1.5, `12` public streams, optional `.z` streams) -> `process_replay_event(..., publish=True)` | Real-time F1 timing ingestion into session `f1-live-current` |
| **Run Mode (`RunMode`)** | **`SIMULATED`** | `ScenarioRunner` -> `PulseEventBus` (17-event VSC drill) | Interactive synthetic drill triggered via `/api/runs/{run_id}/controls` |

> [!IMPORTANT]
> Historical F1 captures (`f1-2023-silverstone-race`, `2021/2022` FastF1 datasets), synthetic simulation captures (`f1-2026-monaco-sim`, `f1-2026-suzuka-race`), and live public SignalR streams (`f1-live-current`) carry explicit provenance (`SYNTHETIC`, `LAB`, `PUBLIC`, `AVAILABLE_NO_DATA`) in `SESSION_REGISTRY` (`13` sessions across `11` circuits incl. `lusail.json`) and remain separated cleanly from offline scientific validation bundles.

---

## 2. Six Canonical Architecture Diagrams

### 2.1 System Context & Trust Boundaries

```mermaid
flowchart LR
    LIVE_SR["Live SignalR\nlivetiming.formula1.com"] -->|"LIVE Frames"| LV["LiveTimingService"]
    EXT["Historical Captures (10) & ScenarioRunner"] -->|"JSONL / Sim Events"| ING["ReplayController"]
    LV & ING -->|"EventEnvelope"| KVK["3-Broker KRaft Kafka Cluster (or PulseEventBus)"]
    KVK -->|"Flink SQL v3 Normalization"| FIN["Flink 1.18.1 Normalizer (5 upsert sinks)"]
    FIN -->|"pulse-backend-normalised-consumer-v2"| CORE["PULSE FastAPI Backend"]
    subgraph Trusted["Backend Execution & Persistence Boundary"]
        CORE --> AG["Agents 01-05 Specialist Pipeline"]
        CORE --> SIA["Agent 06 / SIA Core v3 Bridge"]
        SIA <-->|"ACID WAL / Finality Quarantine"| WAL["SQLite WAL (data/sia_ledger.sqlite)"]
        CORE -->|"IdempotentVerdictSink"| PV["SQLite WAL (data/pulse_verdicts.sqlite)"]
        AG <-->|"Snapshot & Ring Buffer (500)"| STORE["StateStore & RaceStateProjector"]
    end
    CORE -->|"REST API + Bounded SSE (/api/stream)"| UI["React 19 Cockpit (6 Views)"]
    SEC["Control Auth Guard (Fail-Closed CORS + PULSE_API_KEY)"] -.->|"Protects 13 POST Routes"| CORE
```

### 2.2 End-to-End Streaming Dataflow

```mermaid
flowchart LR
    ENV["captures/*/envelopes.jsonl"] -->|"Driver-Affine Key"| RAW["9 Raw Topics (pulse.raw.*)"]
    RAW -->|"Watermark + Unit Validation"| FLK["Flink SQL normalizer-v3 (18 vertices, 36 subtasks / 4 slots)"]
    FLK -->|"Valid Records (WHERE event_id & event_type NOT NULL)"| NORM["5 Normalized Topics (pulse.norm.*)"]
    NORM -->|"Consumer Group (enable_auto_commit=False)"| DISP["Backend Consumer & Stream Dispatcher"]
    DISP -->|"Poison Consumer Record"| DLQ["Consumer DLQ (calibre.dlq / pulse.dlq)"]
    DISP -->|"Telemetry, Laps, Weather, Flags"| SPEC["Agents 01-04"]
    DISP -->|"Reference & Evidence Atoms"| SIAAG["Agent 06 IntegrityEngine"]
    SPEC -->|"Domain Findings"| FUS["Agent 05 ConsequenceFusionEngine"]
    SIAAG -->|"INTEGRITY_ASSESSMENT Findings"| FUS
    FUS -->|"Epistemic Assessment Chain"| SINK["IdempotentVerdictSink + StateStore"]
    SINK -->|"SSE Frame (max 64 listeners)"| DASH["Frontend UI"]
```

### 2.3 Replay & Keyframe Seek Control Flow

```mermaid
sequenceDiagram
    participant Caller as UI / API Caller
    participant Sec as Control Auth Guard
    participant RC as ReplayController
    participant Store as StateStore & Agents
    participant IA as IntegrityAgent & SIA WAL

    Caller->>Sec: POST /api/replay/seek (target_index)
    Sec->>RC: Authorized seek request
    RC->>RC: Rotate run_id, acquire async lock, pause WAL sync
    RC->>RC: Find highest cached keyframe idx <= target_index
    alt Keyframe Hit and Valid Pickle
        RC->>Store: restore_checkpoint(blob)
    else Keyframe Missing or Corrupted
        RC->>Store: Pop bad keyframe (if any), switch_session() from index 0
    end
    loop For i in range(start_idx, target_index)
        RC->>Store: process_replay_event(_for_current_run(env[i]), publish=false)
        Note over RC,Store: Save checkpoint every 2,000 events (max 35/session)
    end
    RC->>IA: Resume WAL & single batched sync_engine()
    RC-->>Caller: Return updated ReplayStatus + Snapshot
```

### 2.4 Multi-Agent Consequence Fusion Pipeline

```mermaid
flowchart LR
    A1["Agent 01: EventControlAgent"] -->|"RACE_EVENT_LIFECYCLE / DRIVER_EVENT_EXPOSURE"| A5["Agent 05: ConsequenceFusionEngine"]
    A2["Agent 02: TrackStateAgent"] -->|"TRACK_CONDITION_STATE / WEATHER_TRANSITION"| A5
    A3["Agent 03: VehicleResponseAgent"] -->|"PACE_DEVIATION (clean_air_status, baseline)"| A5
    A4["Agent 04: TyreStrategyAgent"] -->|"DEGRADATION_ANALYSIS / PIT_WINDOW_OPPORTUNITY"| A5
    A6["Agent 06: IntegrityAgent (SIA v3)"] -->|"INTEGRITY_ASSESSMENT (state, finality_status)"| A5
    A5 -->|"Conflict & Corroboration Gate"| POL["Epistemic Policy Evaluator"]
    POL -->|"Raw Clean Measurement"| OBS["OBSERVED"]
    POL -->|"Uncalibrated / Missing / Unknown / Open SIA"| PROV["PROVISIONAL"]
    POL -->|"Empirical + Sample>=5 + Corroborated/Final SIA"| CONF["CONFIRMED"]
    POL -->|"SIA DEGRADED/VOID or Contradiction"| REJ["REJECTED"]
    POL -->|"Supersedes Prior Assessment ID"| SUP["Prior -> SUPERSEDED"]
```

### 2.5 SIA Integrity & Finality Quarantine Lifecycle

```mermaid
stateDiagram-v2
    [*] --> OPEN_UNKNOWN: Open Decision Instance
    OPEN_UNKNOWN --> EVALUATION_LOOP: Admit Atom / ReferenceFact / GuardFact
    EVALUATION_LOOP --> SUSPECT: Conflict, Low Quality Grade, or Pending Corroboration
    EVALUATION_LOOP --> HEALTHY: All Constraints Satisfied + Independent Sources
    EVALUATION_LOOP --> DEGRADED: Constraint Breach, Hash Tamper, or Missing Past Deadline
    SUSPECT --> FINAL_SEALED: K >= slot.deadline_s + allowed_lateness_s
    HEALTHY --> FINAL_SEALED: K >= slot.deadline_s + allowed_lateness_s
    DEGRADED --> FINAL_SEALED: K >= slot.deadline_s + allowed_lateness_s
    FINAL_SEALED --> PRE_ADMISSION_QUARANTINE: Post-Finality Late / Conflicting Event Arrives
    PRE_ADMISSION_QUARANTINE --> FINAL_SEALED: Logged to sia_quarantine; Ledger Unchanged
```

### 2.6 Deployment & Storage Topology

```mermaid
flowchart TD
    subgraph DockerNet["Docker Compose (kafka-net / KRaft Cluster)"]
        K1["kafka-1 (19092 ext / 29092 int)"]
        K2["kafka-2 (19093 ext / 29092 int)"]
        K3["kafka-3 (19094 ext / 29092 int)"]
        KUI["kafka-ui (8080)"]
        FJM["flink-jobmanager (8081)"]
        FTM["flink-taskmanager (4 slots / 36 subtasks)"]
        K1 <--> K2
        K2 <--> K3
        K1 <--> K3
        FJM <--> FTM
        FTM <--> K1
    end
    subgraph LocalHost["Python FastAPI Backend + Vite/React UI"]
        API["FastAPI Uvicorn Server (8000)"]
        UIAPP["React Cockpit (5173 dev / static dist)"]
        SQLITE["SQLite WAL (data/sia_ledger.sqlite, PRAGMA WAL)"]
        DATA["Read-Only Captures & FastF1 Cache"]
        API <-->|"Transactional Produce / Consumer"| K1
        API <-->|"REST Job Ensure & Metrics"| FJM
        API <--> SQLITE
        API --> DATA
        UIAPP <-->|"REST + SSE /api/stream"| API
    end
```

---

## 3. Repository Component Inventory

| Component | Path | Responsibility |
| :--- | :--- | :--- |
| SIA Core Engine | [`main/sia_core_v3/`](../../main/sia_core_v3/sia_core/__init__.py) | Pure domain-configurable integrity algebra (`3.0.0`), bitemporal timelines, SHA-256 JCS hash chains, SQLite WAL & quarantine |
| Companion CALIBRE Core | [`main/calibre_core/`](../../main/calibre_core/__init__.py) | Companion v4 immutable archive bundles (`ArchiveBundle`), stdlib verifier, `SourcePack`, `A1–A5` & `C01–C13` specs *(not imported by live runtime)* |
| Analytics Models | [`pace_and_tyre.py`](../../main/backend/pulse/analytics/pace_and_tyre.py), [`baseline_comparison.py`](../../main/backend/pulse/analytics/baseline_comparison.py) | Causal rolling clean-air pace (`1.8s` threshold), fuel-compensated tyre degradation, advisory pit simulator, `17`-race validation |
| Specialist Agents 01-05 | [`main/backend/pulse/agents/`](../../main/backend/pulse/agents/fusion.py) | Event control, track state, vehicle response, tyre strategy, strict epistemic consequence fusion |
| SIA Bridge & Agent 06 | [`main/backend/pulse/integrity/`](../../main/backend/pulse/integrity/agent.py) | Maps canonical events into `5` runtime SIA contracts/decisions (`F1_LIVE_TIMING` throttled over `12s`) and publishes `INTEGRITY_ASSESSMENT` |
| Live SignalR Ingestion | [`live_timing.py`](../../main/backend/pulse/stream/live_timing.py), [`live_service.py`](../../main/backend/pulse/stream/live_service.py) | SignalR Core & Legacy 1.5 client (`PUBLIC_STREAMS` 12 + `.z`), `F1LiveStateHub`, `f1-live-current` coordinator; standalone [`f1_live.py`](../../f1_live.py) & [`f1_ui.py`](../../f1_ui.py) |
| Kafka & Flink Layer | [`main/backend/pulse/stream/`](../../main/backend/pulse/stream/kafka_io.py) | `70`-spec topic catalogue, `DriverSlots`, Flink SQL v3 lifecycle manager, `IdempotentVerdictSink` (`data/pulse_verdicts.sqlite`) |
| Circuits & Sessions | [`circuits/`](../../main/backend/pulse/circuits/catalogue.py), [`sessions/`](../../main/backend/pulse/sessions/registry.py) | `11` OSM-derived JSON circuits (incl. `lusail.json`) & `13` registered sessions (`f1-live-current` added) |
| State & Replay | [`store.py`](../../main/backend/pulse/state/store.py), [`controller.py`](../../main/backend/pulse/replay/controller.py) | Deterministic checkpointed seek (`120s` client timeout), atomic SSE fan-out (`max_sse_listeners=64`), session isolation |
| REST API & Security | [`router.py`](../../main/backend/pulse/api/router.py), [`security.py`](../../main/backend/pulse/api/security.py), [`config.py`](../../main/backend/pulse/config.py) | Fail-closed startup/runtime posture guard, CORS allowlist, mandatory non-dev/shared-demo `PULSE_API_KEY`, `13` protected POST route patterns |
| Frontend Cockpit | [`main/frontend/src/`](../../main/frontend/src/App.tsx) | React 19 + TypeScript 6-view Cockpit (`Trackside`, `Live F1 Timing`, `Integrity Board`, `SIA Logic Lab`, `Agents & Pipeline`, `Replay & Audit`) |

---

## 4. Security & Deployment Boundaries

| Tier | CORS Policy | Mutator Auth (`PULSE_API_KEY`) | Transport / Exposure | Appropriate Use |
|---|---|---|---|---|
| **Local Workstation** (default `PULSE_ENV=dev`) | Restricted via `Settings.cors_origin_list` (`localhost:5173`, `127.0.0.1:5173`, `localhost:3000`); wildcard `*` raises startup error | Optional when bound strictly to loopback (`127.0.0.1`/`localhost`) and `PULSE_REQUIRE_CONTROL_AUTH=false`; runtime guard still fails closed (`HTTP 503`) if `require_control_auth` is `True` with empty key *(note: frontend `postJson()` does not transmit API keys automatically)* | Defaults `host="127.0.0.1"`, plaintext HTTP/Kafka | Local single-user development, profiling, research runs |
| **Controlled Shared Demo** (`PULSE_ENV=shared-demo` or non-loopback `host`) | Explicit non-wildcard allowlist via `PULSE_CORS_ORIGINS` (must not stay default `localhost` origins when non-loopback/external) | **Fails closed at startup** (`validate_security_posture()`) unless non-placeholder `>=16`-char `PULSE_API_KEY` is configured; enforced on all POST mutators (`/live/*`, `/replay/*`, `/sessions/select`, `/runs/*/controls`, `/integrity/lab-scenario`) via `X-PULSE-API-Key` or `Authorization: Bearer` | Reverse proxy TLS termination required externally; atomic `store.try_add_listener(64)` active (`HTTP 429`) | Controlled academic/lab demonstrations behind trusted LAN/VPN |
| **Multi-Tenant / Public Production** *(Not Claimed / Not Implemented)* | Explicit tenant-scoped origins | Single shared symmetric key only — no per-user OIDC/JWT, RBAC, or multi-tenant audit trail | Unencrypted local Kafka/Flink containers & dual local SQLite WAL files (`sia_ledger.sqlite` + `pulse_verdicts.sqlite`) | Explicitly **NOT production multi-tenant ready**; requires external KMS, SASL-SSL/mTLS Kafka, OIDC/RBAC, and distributed persistence |
