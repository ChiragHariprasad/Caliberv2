# Runtime and Data Flow

This chapter follows the code path, not an intended diagram. Main references are `main/backend/pulse/main.py`, `replay/controller.py`, `replay/processor.py`, `stream/live_service.py`, `stream/live_timing.py`, `stream/normalizer.py`, `state/store.py`, and the agent modules.

## A. Startup and configuration

**Trigger:** `uvicorn pulse.main:app` enters FastAPI's `lifespan`.

1. `get_settings()` reads the root/backend `.env` search paths and `PULSE_*` values. Only `.env.example` is documentation-safe; real `.env` values are not reproduced here.
2. `validate_security_posture()` can stop startup before an HTTP service exists.
3. The singleton bus, Kafka broker, `StreamNormalizer`, `StateStore`, simulator runner, replay controller, and `LiveTimingService` are acquired.
4. Transport selects wiring: KAFKA starts a broker and attempts to ensure the Flink normaliser job; MEMORY/SIMULATOR use local dispatch. KAFKA with unavailable Flink uses the Python normaliser unless `flink_required` is set.
5. Agents 01–05 and 06 are constructed and registered in `StateStore`. Normalised-topic handlers, finding handlers, and assessment handlers are subscribed. The replay processor is then injected into the replay controller; live service receives an emitter.
6. In KAFKA mode, `kafka_consumer_loop()` consumes normalized topics manually, commits only collected offsets, sends malformed messages to a DLQ, and records consumed coordinates through `IdempotentVerdictSink` before committing.

**Failure behaviour:** mandatory Kafka and mandatory Flink startup fail fast. Individual handler errors are logged so a bad envelope does not kill the process. Consumer poison messages are routed to the DLQ and the offset is advanced. Shutdown cancels consumer work, stops live ingestion, pauses active runs, closes integrity persistence, and stops the broker.

## B. Canonical event path

```mermaid
flowchart LR
  S[Capture / simulator / SignalR] --> C[ReplayController or LiveTimingService]
  C --> P[ReplayEventProcessor]
  P -->|KAFKA publish| R[pulse.raw.*]
  R --> F[Flink SQL normalizer]
  F --> N[pulse.norm.*]
  N --> K[Backend Kafka consumer]
  P -->|MEMORY or seek rebuild| D[Direct normalized dispatch]
  K --> D
  D --> A[Agents 01–04 and 06]
  A --> G[Agent 05 fusion]
  G --> ST[StateStore]
  ST --> API[REST + SSE]
  API --> UI[React cockpit]
```

`ReplayEventProcessor.process()` makes the crucial split explicit. On normal Kafka playback it publishes raw envelope data to a topic selected by `raw_topic_for_event()` and keyed with `routing_key()`. In local replay, it calls `StreamNormalizer.process()` and invokes the same normalised handler functions used by runtime. `StreamNormalizer` validates the Pydantic envelope, remembers event IDs, rejects duplicates/invalid input, and chooses one of five normalised topic families.

The backend's agent routing is intentionally asymmetric:

| Normalised topic family | Recipients |
|---|---|
| race events | EventControl, TrackState, TyreStrategy, Integrity |
| driver laps | VehicleResponse, Integrity |
| driver state | VehicleResponse, TyreStrategy, Integrity |
| track segments | TrackState, Integrity |
| tyre stints | TyreStrategy, Integrity |

Each normalised handler calls `StateStore.record_canonical_event()` before its agent work. Every agent finding reaches `StateStore.record_finding()` and Agent 05. Fused PULSE assessments reach `StateStore.record_assessment()`. These are different types from SIA verdict records.

## Live-session walkthrough

**Trigger:** an operator starts `f1-live-current` via the API/UI live controls.

1. `LiveTimingService` owns the connection lifecycle. `F1LiveStateHub` merges SignalR deltas; `F1LiveEnvelopeTranslator` turns recognised public streams into `RunMode.LIVE` envelopes. Optional `.z` telemetry handling is separately gated in `live_timing.py`.
2. Its emitter is the `process_replay_event(envelope, publish=True)` closure installed during startup.
3. In KAFKA mode the closure produces to `pulse.raw.*`; Flink's SQL job handles the brokered normalisation. The consumer validates the payload, filters retired/stale session runs and tombstones, deduplicates coordinates in `data/pulse_verdicts.sqlite`, invokes the applicable normalised handler, then records the coordinate and commits offsets.
4. Relevant domain agents emit findings. `IntegrityAgent` transforms compatible envelopes into SIA atoms/facts through `integrity/bridge.py`, evaluates registered contracts, and persists SIA verdict revisions when its WAL is enabled.
5. `ConsequenceFusionEngine` correlates bounded session/driver finding buffers. It refuses to treat bad integrity status, conflict, uncalibrated priors, or insufficient observations as confirmation; its result becomes a PULSE assessment.
6. `StateStore` updates projections/history and pushes typed SSE events to bounded listeners. `main/frontend/src/api.ts` reconnects to `/api/stream`; its views refetch or consume updates.

Tests: `test_live_timing_ingestion.py` covers delta merge, parsers, mapping, pipeline/SIA feed, and live endpoints; `test_kafka_integration_t1_t10.py` exercises broker durability/ordering/failure cases when infrastructure is available; `test_multi_agent_pipeline.py` and `test_integrity.py` cover the local pipeline boundaries.

## Historical replay and verification walkthrough

**Trigger:** a client selects a registered capture and invokes replay controls.

1. `ReplayController.select_session()` obtains the session record from `sessions/registry.py`, loads `captures/<session>/envelopes.jsonl`, creates a new run ID, resets specialist/state state, and exposes READY status.
2. `play()` schedules controlled publication at one of `0.25, 0.5, 1, 2, 5` times. Each event flows through the injected processor as above.
3. Periodic checkpoints capture reconstructible controller/agent state. `seek()` selects a usable checkpoint or falls back to cold reconstruction. It calls the processor with `publish=False` within `bus.local_only()`: the same normaliser and handlers rebuild projections and agent/SIA state but do not re-produce source records or duplicate Kafka/finding output.
4. SIA's bridge derives logical knowledge time from the historical envelope. `IntegrityEngine` stores revision records in `SIAWALStore` and supports `/api/integrity/verdicts/{id}/as-of` and chain verification.
5. API consumers can inspect replay status, projections, findings, assessments, decision history, and verification state. The replay UI exposes status, seek, evidence/audit surfaces.

**Failure behaviour:** a processor exception marks replay FAILED; corrupted checkpoints are expected to permit cold replay fallback; failed or rejected normalisation surfaces as `ReplayProcessingError`. The relevant behavioural tests are `test_replay_processing.py`, `test_phase4_2_streaming.py`, `test_phase6_replay_and_api_isolation.py`, `test_phase_i_replay_and_durability.py`, `test_phase_h_verification.py`, and SIA durability tests.

## Persistence and delivery boundary

`StateStore` is an in-memory operational projection with deduplication, retired-run isolation, agent registry, listener queues, and a bounded SSE history. It is not a durable event store. Durability is deliberately scoped:

- `data/pulse_verdicts.sqlite` stores Kafka consumer coordinates for idempotent normalized-event handling.
- `data/sia_ledger.sqlite` stores SIA contracts, evidence/admission material, assessment revisions, and hash-chain metadata through SQLite WAL.
- captures and data corpus files are source/evaluation artifacts, not automatically appended operational logs.

This distinction explains why replay can rebuild state even though the dashboard's direct store is in memory.
