---
title: PULSE Backend
tags: [caliber, pulse, backend, python]
status: current
related: ["[[02 System Architecture]]", "[[06 Streaming Kafka and Flink]]", "[[07 Agents and Fusion]]", "[[08 SIA Engine]]", "[[14 Runtime and Configuration]]"]
---

# PULSE Backend (`main/backend/pulse/`)

**TL;DR** — A FastAPI application whose lifespan builds the whole runtime: transport, normaliser, six agents, state store, API and SSE. All state except the SIA ledger and the Kafka offset table is in memory. File-level digest also in [18-module-reference](../18-module-reference.md).

## Package map

| Path | Role | Key symbols | Calls → |
|---|---|---|---|
| `main.py` | composition root | `lifespan`, `create_app`, `process_replay_event`, `kafka_consumer_loop` | agents, store, bus, broker, Flink manager, replay, live |
| `config.py` | settings + security posture | `Settings`, `get_settings`, `validate_security_posture` | — |
| `contracts.py` | data contracts | `EventEnvelope`, `Finding`, `Assessment`, enums | — |
| `topics.py` | topic names, raw routing | `RAW_TOPICS`, `NORMALISED_TOPICS`, `raw_topic_for_event`, `routing_key` | — |
| `state/store.py` | in-memory state, SSE fan-out, checkpoints | `StateStore`, `record_canonical_event`, `record_finding`, `record_assessment`, `switch_session`, `export_checkpoint`, `_notify_listeners`, `try_add_listener` | projector, registry, agents |
| `stream/projections.py` | UI projection | `RaceStateProjector.apply_event`, `DRIVER_META` | — |
| `stream/bus.py` | pub/sub | `PulseEventBus.publish`, `local_only` | broker |
| `stream/kafka_client.py` | Kafka transport | `KafkaBroker.start/publish/create_consumer/publish_dlq` | `kafka_io` |
| `stream/kafka_io.py` | catalogue, partitioning, producer, sink | `build_topic_catalogue`, `DriverSlots`, `CalibreProducer`, `IdempotentVerdictSink` | confluent-kafka, sqlite3 |
| `stream/normalizer.py` | Python normaliser | `StreamNormalizer.process` | — |
| `stream/flink/{client,manager}.py`, `jobs/normalizer_job.sql` | Flink deploy + job | `FlinkClient.submit_sql_job`, `FlinkStreamManager.ensure_normalizer_job_running` | httpx, docker CLI |
| `stream/live_timing.py`, `live_service.py` | SignalR ingestion | `stream_signalr_forever`, `F1LiveEnvelopeTranslator`, `LiveTimingService` | websockets |
| `replay/controller.py`, `processor.py` | replay & seek | `ReplayController.start/pause/resume/reset/seek/_replay_loop`, `ReplayEventProcessor` | store, live service |
| `sessions/registry.py` | 13 sessions | `SESSION_REGISTRY`, `_apply_honest_session_provenance` | — |
| `simulator/{scenarios,runner}.py` | VSC scenario | `build_vsc_scenario`, `ScenarioRunner` | bus |
| `agents/*` | Agents 01–05 | see [[07 Agents and Fusion]] | analytics, store, bus |
| `analytics/*` | models + evaluation | see [[07 Agents and Fusion]], [[13 Tests and Validation]] | — |
| `integrity/*` | Agent 06 + bridge + contracts + router | see [[08 SIA Engine]] | `sia_core` |
| `api/router.py`, `api/security.py` | REST, SSE, auth | `api_router`, `event_stream`, `require_control_api_key` | store, controller, live |
| `circuits/*` | geometry | see [[12 Circuits]] | — |
| `intelligence/groq_client.py` | **unused** LLM client | `GroqRaceAnalyst` | — |
| `testing/orchestrator.py`, `run_e2e.py` | E2E verifier | `VerticalSliceVerifier` | agents directly |

## StateStore in one diagram

```mermaid
flowchart LR
    EV["record_canonical_event"] --> PR["RaceStateProjector"]
    FI["record_finding"] --> FL["findings list"]
    AS["record_assessment"] --> LA["latest per driver and history"]
    PR --> NL["_notify_listeners"]
    FL --> NL
    LA --> NL
    NL --> RB["ring buffer 500"]
    NL --> Q["listener queues, 2000 each, max 64"]
    Q --> SSE["GET /api/stream"]
```

*How to read:* every write path ends in `_notify_listeners`, which numbers the update (`sse-evt-N`), stores it in a 500-event ring buffer for reconnects, and pushes it to each SSE queue (oldest dropped when full) [Code: `state/store.py`].

## Things to know when reading the code

- Singletons via `get_*()` functions (`get_state_store`, `get_event_bus`, `get_kafka_broker`, `get_replay_controller`, `get_live_timing_service`, `get_scenario_runner`).
- `RaceStateProjector` starts with a hard-coded illustrative Monaco grid; captures replace it via `SESSION_ENTRY_LIST` / `entry_list.json`.
- `get_health()` always returns `HEALTHY` and a fixed agent list.
- Checkpoints are pickles (in-process only).

Related: [[06 Streaming Kafka and Flink]] · [[09 CALIBRE Core]] · [[14 Runtime and Configuration]]
