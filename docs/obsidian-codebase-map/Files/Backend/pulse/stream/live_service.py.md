---
file_id: F0701
path: main/backend/pulse/stream/live_service.py
pre_move_path: null
classification: MAIN
subsystem: Live SignalR Orchestration
category: Source
sha256: 2bf5d74d9d80eca5c878d4675b8c2769306a42b79f553a8711c4d5daaaca939e
git_status: tracked
size_bytes: 8646
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/backend/pulse/stream/live_service.py`

> **Summary:** Singleton coordinator managing live SignalR task lifecycle (`f1-live-current`), pipeline emission, and SSE broadcast.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0701` | VERIFIED |
| **Current Path** | `main/backend/pulse/stream/live_service.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`, added commit `d418732`) | VERIFIED |
| **Subsystem** | [[Subsystems/PULSE Backend]] · [[Subsystems/Replay Architecture]] | VERIFIED |
| **Size** | 8,646 bytes | VERIFIED |

## Purpose & Responsibilities

- Owns `LiveTimingService` singleton (`get_live_timing_service()`), managing background asyncio task start/stop, protocol selection (`auto|core|legacy`), host targeting (`livetiming.formula1.com`), stream selection, and opt-in telemetry toggle.
- Switches `StateStore` session to `f1-live-current` (`SESSION_STARTED` / `LIVE_TIMING_UPDATED` SSE notifications) when active, wires raw SignalR frames through `F1LiveStateHub` and `F1LiveEnvelopeTranslator`, and dispatches translated `EventEnvelope`s into `ReplayEventProcessor` (`set_emitter(emit_live_envelope)` in `main.py`).

## Dependencies & Dependents

- **IMPORTS** -> [[Files/Backend/pulse/stream/live_timing.py|main/backend/pulse/stream/live_timing.py]] · [[Files/Backend/pulse/state/store.py|main/backend/pulse/state/store.py]]
- **IMPORTED_BY** -> [[Files/Backend/pulse/main.py|main/backend/pulse/main.py]] · [[Files/Backend/pulse/api/router.py|main/backend/pulse/api/router.py]] · [[Files/Backend/pulse/replay/controller.py|main/backend/pulse/replay/controller.py]]
- **VERIFIED_BY** -> [[Files/Backend/tests/test_live_timing_ingestion.py|main/backend/tests/test_live_timing_ingestion.py]]

## Data Flow & Runtime Role

1. Triggered via `POST /api/live/start` or selecting `f1-live-current` cleanly stops any running replay loop via `ReplayController`.
2. Calls `ingest_raw_frame()` on every SignalR frame, emitting canonical envelopes (`publish=True`) into `PulseEventBus` or Kafka+Flink and pushing `LIVE_TIMING_UPDATED` over `/api/stream` to [[Files/Frontend/src/components/live/LiveTimingView.tsx|LiveTimingView.tsx]].
3. Stops cleanly on FastAPI lifespan shutdown or `POST /api/live/stop`.

## Related Diagrams

- [[Canvas/Runtime Pipeline Flow.canvas]] · [[Canvas/PULSE Backend Dependency Graph.canvas]] · [[Canvas/Replay Architecture.canvas]]

## Importance

Couples external SignalR live streaming smoothly with PULSE's shared replay/broker pipeline and session isolation lifecycle.

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
