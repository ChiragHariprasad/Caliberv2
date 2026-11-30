# 03 — System Architecture (as it exists today)

> This describes the code on `main` at commit `22acdd6` plus nothing else. Deeper treatment of each layer is in documents 05–11; file-by-file detail in [18-module-reference.md](18-module-reference.md).

---

## 1. Three products in one repository

| Name | What it is | Where | Runs in the live service? |
|---|---|---|---|
| **PULSE** | The streaming race-intelligence application: ingestion, transport, agents, fusion, state, REST/SSE API, React cockpit | `main/backend/pulse/`, `main/frontend/` | Yes |
| **SIA** (Scoped Integrity Algebra, `sia_core_v3`) | Dependency-free Python kernel that evaluates evidence contracts and keeps hash-chained, bitemporal verdicts | `main/sia_core_v3/sia_core/` | Yes — embedded inside PULSE's Agent 06 |
| **CALIBRE core** | Companion library: portable archive bundles, a standard-library verifier, an admission log, reference A1–A5 agents and C01–C13 contracts | `main/calibre_core/` | **No** — only used by `main/scripts/archive_capture.py` and its own tests [Code: grep of imports] |

"CALIBRE" is also used as the umbrella name of the research line (e.g. Kafka topics prefixed `calibre.*`) [Code: `main/backend/pulse/stream/kafka_io.py`].

---

## 2. System context

```mermaid
flowchart LR
    CAP["Capture files - captures/*/envelopes.jsonl"]
    SIM["Scripted VSC simulator"]
    LIVE["Public F1 live timing - livetiming.formula1.com"]
    PULSE["PULSE backend - FastAPI process"]
    KAFKA["Kafka cluster - 3 brokers, optional"]
    FLINK["Flink normaliser job, optional"]
    DB1["SQLite - sia_ledger.sqlite"]
    DB2["SQLite - pulse_verdicts.sqlite"]
    UI["Browser cockpit - React"]
    CAP --> PULSE
    SIM --> PULSE
    LIVE --> PULSE
    PULSE <--> KAFKA
    KAFKA <--> FLINK
    PULSE --> DB1
    PULSE --> DB2
    PULSE --> UI
```

*Figure 1 — System context.* **How to read it:** boxes are processes or stores; arrows show the direction of data. Three sources feed one backend process. Kafka and Flink are **optional** — without them the backend runs entirely in memory (`MEMORY` mode). Two separate SQLite files are written: the SIA ledger (integrity evidence and verdicts) and the Kafka offset-deduplication table (only in `KAFKA` mode). The browser reads REST endpoints and a Server-Sent Events stream.

---

## 3. Layered view

```mermaid
flowchart TB
    subgraph L1["1 Sources"]
        A1["ReplayController"]
        A2["LiveTimingService"]
        A3["ScenarioRunner"]
    end
    subgraph L2["2 Transport and normalisation"]
        B1["PulseEventBus"]
        B2["Kafka raw and norm topics"]
        B3["Flink SQL job or Python StreamNormalizer"]
    end
    subgraph L3["3 Agents"]
        C1["Agents 01-04 specialists"]
        C2["Agent 06 IntegrityAgent with SIA"]
        C3["Agent 05 Consequence Fusion"]
    end
    subgraph L4["4 State and persistence"]
        D1["StateStore and RaceStateProjector"]
        D2["SIA WAL SQLite"]
    end
    subgraph L5["5 Serving"]
        E1["REST API and SSE"]
    end
    subgraph L6["6 Presentation"]
        F1["React cockpit, six views"]
    end
    L1 --> L2 --> L3 --> L4 --> L5 --> L6
```

*Figure 2 — Six layers.* **How to read it:** data flows top to bottom. Layer 1 creates `EventEnvelope` objects; layer 2 routes them to five canonical "normalised" streams; layer 3 turns events into *findings* (agent conclusions) and *assessments* (fused conclusions); layer 4 holds display state in memory and integrity evidence on disk; layer 5 exposes it; layer 6 renders it.

| Layer | Key modules | Responsibility | Document |
|---|---|---|---|
| 1 Sources | `replay/controller.py`, `stream/live_service.py` + `live_timing.py`, `simulator/` | Produce `EventEnvelope`s at event-time pace; seek; live SignalR | [05](05-streaming-pipeline.md), [11](11-data-captures-and-circuits.md) |
| 2 Transport | `stream/bus.py`, `kafka_client.py`, `kafka_io.py`, `normalizer.py`, `flink/` | Publish/subscribe, Kafka topics, deduplication and routing | [05](05-streaming-pipeline.md) |
| 3 Agents | `agents/*.py`, `integrity/*.py`, `analytics/pace_and_tyre.py` | Domain findings, integrity verdicts, fusion | [06](06-pulse-agents-and-fusion.md), [07](07-sia-integrity-engine.md) |
| 4 State | `state/store.py`, `stream/projections.py`, `sia_core/wal.py` | In-memory snapshot + SSE fan-out; durable SIA ledger | [05](05-streaming-pipeline.md), [07](07-sia-integrity-engine.md) |
| 5 Serving | `api/router.py`, `api/security.py`, `integrity/router.py`, `main.py` | REST, SSE, control-plane authentication | [09](09-api-and-security.md) |
| 6 Presentation | `main/frontend/src/` | Six views | [10](10-frontend.md) |

---

## 4. The composition root: what happens at start-up

`main/backend/pulse/main.py` builds the whole runtime inside FastAPI's *lifespan* function [Code]:

1. **Validate security posture** (`Settings.validate_security_posture`) — refuses to start with wildcard CORS, or with a missing/weak API key when exposed beyond localhost ([09](09-api-and-security.md)).
2. **Choose transport** from `PULSE_TRANSPORT_MODE`:
   - `KAFKA` (default): connect the Kafka producer; failure is fatal. Check Flink at `PULSE_FLINK_REST_URL`; if online, ensure the job `pulse-canonical-normalizer-v3` runs; if offline, continue with the in-process Python normaliser unless `PULSE_FLINK_REQUIRED=true`.
   - `MEMORY` / `SIMULATOR`: in-process bus only.
3. **Create six agents** and register them in the `StateStore`: Event Control (01), Track State (02), Vehicle Response (03), Tyre Strategy (04), Consequence Fusion (05), Integrity (06, with the SIA WAL path).
4. **Subscribe handlers**: the Python normaliser on the 9 raw topics (only when Flink is not used); five normalised-topic handlers that call the agents; one finding handler that feeds Agent 05; one assessment handler that feeds the store.
5. **Build `process_replay_event(envelope, publish)`** — the single entry point every source uses.
6. **In `KAFKA` mode, start a consumer loop** on the five normalised topics with manual commits and an SQLite offset-deduplication table.
7. **Wire sources**: the live service and the replay controller both call `process_replay_event`; the store loads the default session (`f1-2026-monaco-sim`).

### 4.1 Which agent hears which stream

| Normalised topic | Event types (examples) | Handlers called |
|---|---|---|
| `pulse.norm.race_events.v1` | `SESSION_STARTED`, `VSC_DEPLOYED`, `SAFETY_CAR_*`, `RED_FLAG`, race-control messages, retirements | Agents 01, 02, **04**, 06 |
| `pulse.norm.driver_laps.v1` | `LAP_COMPLETED`, `SECTOR_COMPLETED` | Agents **03**, 06 |
| `pulse.norm.driver_state.v1` | `POSITION_UPDATE`, `CAR_TELEMETRY`, `INTERVAL_UPDATE` | Agents 03, 04, 06 |
| `pulse.norm.track_segments.v1` | `TRACK_STATUS_UPDATE`, `WEATHER_OBSERVATION` | Agents 02, 06 |
| `pulse.norm.tyre_stints.v1` | `TYRE_FITTED`, `PIT_ENTRY`, `PIT_EXIT`, `PIT_STOP` | Agents 04, 06 |
| all `pulse.agent.*.findings.v1` | every finding | Agent 05 (fusion) and the store |

[Code: `main/backend/pulse/main.py` lines 125–214; `stream/normalizer.py`]

> **Two consequences of this wiring** (verified by reading, not by running): Agent 04 never receives `LAP_COMPLETED`, so its lap-based tyre-degradation and pit-loss learning cannot run in the live service; Agent 03 never receives VSC/SC/green-flag events, so its neutralisation flag never switches on. Unit tests and the end-to-end harness call agents directly and therefore do not exercise this routing ([06](06-pulse-agents-and-fusion.md) §7, [17](17-limitations-gaps-and-open-questions.md)). [Code + Inferred]

---

## 5. Runtime data flow in the two transport modes

### 5.1 `KAFKA` mode with Flink online

```mermaid
sequenceDiagram
    participant S as Source
    participant M as process_replay_event
    participant K as Kafka
    participant F as Flink job
    participant C as Consumer loop
    participant A as Agents 01-04 and 06
    participant Z as Agent 05 Fusion
    participant T as StateStore
    S->>M: EventEnvelope
    M->>K: publish to pulse.raw topic
    K->>F: raw record
    F->>K: deduplicated record to pulse.norm topic
    K->>C: normalised record
    C->>C: skip if offset already in pulse_verdicts.sqlite
    C->>A: call topic handlers
    A->>K: findings to pulse.agent topics
    A->>Z: findings also dispatched locally
    Z->>T: assessments
    C->>K: commit offsets after processing
```

*Figure 3 — Kafka path.* **How to read it:** time runs downward. The source never calls agents directly in this mode; events make a round trip through Kafka and Flink. After agents run, findings are published to Kafka *and* delivered in-process to fusion (the bus does both) [Code: `stream/bus.py::publish`]. Offsets are committed only after handlers return, and each `(topic, partition, offset)` is recorded in `data/pulse_verdicts.sqlite` so a re-delivered record is skipped [Code: `main.py::kafka_consumer_loop`].

### 5.2 `MEMORY` mode (tests, offline demonstrations)

```mermaid
flowchart LR
    S["Source"] --> P["ReplayEventProcessor"]
    P --> N["StreamNormalizer - dedupe and route"]
    N --> H["Normalised-topic handlers"]
    H --> A["Agents 01-04 and 06"]
    A --> B["In-process bus"]
    B --> Z["Agent 05 Fusion"]
    Z --> T["StateStore"]
    T --> E["SSE listeners"]
```

*Figure 4 — In-memory path.* **How to read it:** the same handlers and agents run, but routing is done by a Python normaliser and no broker is involved. This is the mode used by `conftest.py` for tests [Code: `main/backend/tests/conftest.py`].

### 5.3 Seek (rebuild) path

When a user scrubs the replay timeline, the controller restores the nearest saved checkpoint and replays events with `publish=False` inside `bus.local_only()`, so agents rebuild their state without producing any Kafka traffic [Code: `replay/controller.py::seek`, `stream/bus.py::local_only`]. Details in [05](05-streaming-pipeline.md) §6.

---

## 6. Deployment topology

```mermaid
flowchart TB
    subgraph HOST["Developer machine"]
        API["uvicorn pulse.main:app - port 8000"]
        VITE["Vite dev server - port 5173, proxies /api"]
        F1["SQLite files under data/"]
    end
    subgraph DOCKER["docker-compose.kafka.yml"]
        K1["kafka-1 host 19092"]
        K2["kafka-2 host 19093"]
        K3["kafka-3 host 19094"]
        KU["kafka-ui 8080"]
        JM["flink-jobmanager 8081"]
        TM["flink-taskmanager 4 slots"]
    end
    VITE --> API
    API --> F1
    API --> K1
    API --> JM
    JM --> TM
    TM --> K1
```

*Figure 5 — Where processes run.* **How to read it:** the backend and the Vite dev server run directly on the host; Kafka, Kafka UI and Flink run in Docker. The backend reaches brokers through host ports 19092–19094 and deploys the Flink job by `docker exec` into the container named `calibre-flink-jobmanager` [Code: `stream/flink/client.py::submit_sql_job`]. Flink talks to Kafka on the internal listeners `kafka-1..3:29092` [Code: `normalizer_job.sql`]. The Flink containers mount a Kafka connector JAR from `main/docker/flink/lib/`, which is **excluded from git by the `lib/` rule in `.gitignore`** — a fresh clone must download it ([13](13-setup-configuration-operations.md)). The backend `Dockerfile` exists but is not used by Compose and does not copy `sia_core_v3` ([13](13-setup-configuration-operations.md) §6).

---

## 7. Key data contracts (summary)

| Object | Defined in | Produced by | Consumed by |
|---|---|---|---|
| `EventEnvelope` | `pulse/contracts.py` | captures, simulator, live translator | normaliser, agents, store |
| `Finding` | `pulse/contracts.py` | Agents 01–04, 06 | Agent 05, store, UI |
| `Assessment` (PULSE) | `pulse/contracts.py` | Agent 05 | store, UI |
| `EvidenceAtom`, `ReferenceFact`, `GuardFact` | `sia_core/model.py` | integrity bridge / agent | SIA ledger |
| SIA `Assessment` (verdict revision) | `sia_core/verdict.py` | `IntegrityEngine.evaluate` | integrity API, WAL, UI |
| SSE envelope `{id, seq, session_id, run_id, data_mode, type, data, …}` | `state/store.py::_notify_listeners` | store | frontend |

Two different classes are both called **Assessment**: PULSE's fused driver assessment and SIA's verdict revision. This documentation always qualifies which one is meant.

---

## 8. Architectural properties and their limits

| Property | How it is achieved | Limit |
|---|---|---|
| Determinism of integrity verdicts | SIA reads no clock; time comes from the stream; content-addressed IDs; canonical JSON [Code] | Verdict *content* depends on evidence arrival order through `auto_open` (Phase K note) [Doc] |
| Replayability | Captures + run-scoped event IDs + checkpoints [Code] | Checkpoints are in-memory pickles, lost on restart |
| Fault isolation | Agents are independent classes; exceptions are logged per handler [Code] | All agents run in **one** Python process; "independent scaling" from the charter is not realised |
| Durability | SIA WAL (SQLite), offset-dedup table [Code] | Two uncoordinated SQLite files; display state is in memory only |
| Provenance honesty | Registry and loader relabelling, regimes [Code] | Frontend copy partly contradicts on synthetic data |
| Security | Fail-closed posture, single shared API key on POST routes [Code] | GET routes and SSE are unauthenticated; the UI cannot send the key |
