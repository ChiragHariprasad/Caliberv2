---
title: System Architecture
tags: [caliber, architecture]
status: current
related: ["[[05 PULSE Backend]]", "[[06 Streaming Kafka and Flink]]", "[[07 Agents and Fusion]]", "[[08 SIA Engine]]", "[[10 Frontend]]"]
---

# System Architecture

**TL;DR** — One FastAPI process (`pulse.main`) wires sources → event bus (Kafka optional) → normaliser (Flink or Python) → six agents → state store → REST/SSE → React. SIA lives inside Agent 06 and persists to SQLite. Canvas: `Canvas/01 Master Architecture.canvas`, `Canvas/02 Low-Level Architecture.canvas`. Narrative: [03-system-architecture](../03-system-architecture.md).

## Layers and their files

| Layer | Files | Note |
|---|---|---|
| 1 Sources | `pulse/replay/controller.py`, `pulse/stream/live_service.py`, `pulse/stream/live_timing.py`, `pulse/simulator/` | [[06 Streaming Kafka and Flink]] |
| 2 Transport | `pulse/stream/bus.py`, `kafka_client.py`, `kafka_io.py`, `normalizer.py`, `flink/` | [[06 Streaming Kafka and Flink]] |
| 3 Agents | `pulse/agents/*`, `pulse/integrity/*`, `pulse/analytics/pace_and_tyre.py` | [[07 Agents and Fusion]], [[08 SIA Engine]] |
| 4 State / persistence | `pulse/state/store.py`, `pulse/stream/projections.py`, `sia_core/wal.py`, `kafka_io.IdempotentVerdictSink` | [[05 PULSE Backend]] |
| 5 Serving | `pulse/main.py`, `pulse/api/router.py`, `pulse/api/security.py`, `pulse/integrity/router.py` | [[05 PULSE Backend]] |
| 6 UI | `main/frontend/src/` | [[10 Frontend]] |

## Start-up sequence (`pulse/main.py::lifespan`)

```mermaid
sequenceDiagram
    participant L as lifespan
    participant C as Settings
    participant K as KafkaBroker
    participant F as FlinkStreamManager
    participant A as Agents
    participant B as PulseEventBus
    L->>C: validate_security_posture
    L->>K: start if KAFKA mode, else skip
    L->>F: ensure job if Flink online, else Python fallback
    L->>A: create agents 01 to 06 and register in store
    L->>B: subscribe raw, normalised, finding and assessment handlers
    L->>K: start consumer loop on pulse.norm topics if KAFKA
    L->>L: wire LiveTimingService and ReplayController to process_replay_event
```

*How to read:* top to bottom is the order of statements in `lifespan` [Code: `main/backend/pulse/main.py`].

## Topic → handler → agent

| Topic | Handler in `main.py` | Agents called |
|---|---|---|
| `pulse.norm.race_events.v1` | `normalized_race_events_handler` | 01, 02, 04, 06 |
| `pulse.norm.driver_laps.v1` | `normalized_driver_laps_handler` | 03, 06 |
| `pulse.norm.driver_state.v1` | `normalized_driver_state_handler` | 03, 04, 06 |
| `pulse.norm.track_segments.v1` | `normalized_track_handler` | 02, 06 |
| `pulse.norm.tyre_stints.v1` | `normalized_tyre_stints_handler` | 04, 06 |
| `pulse.agent.*.findings.v1` | `agent_finding_handler` | 05 (+ store) |
| `pulse.intelligence.driver_impact.v1` | `intelligence_handler` | store |

Consequence: [[07 Agents and Fusion#Routing gap]].

## Single processing entry point

`process_replay_event(envelope, publish)` [Code: `main.py`]:
- `KAFKA` and `publish=True` → publish to raw topic, return (Flink/consumer bring it back).
- `publish=False` (seek) → `bus.local_only()` + `ReplayEventProcessor.process` (no transport).
- otherwise → `ReplayEventProcessor.process(publish=True)` (in-memory normalise + dispatch).

## Deployment

Host: Uvicorn :8000, Vite :5173. Docker: 3 Kafka brokers (19092–19094), Kafka UI :8080, Flink :8081 → [[14 Runtime and Configuration]].

## Related notes

[[01 Project Overview]] · [[04 Decisions]] · [[11 Data and Lineage]] · [[16 Gaps and Open Questions]]
