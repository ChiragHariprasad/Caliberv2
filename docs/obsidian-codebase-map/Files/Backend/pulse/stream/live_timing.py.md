---
file_id: F0700
path: main/backend/pulse/stream/live_timing.py
pre_move_path: null
classification: MAIN
subsystem: Live SignalR Ingestion
category: Source
sha256: f46771178f22c61fee8bb39977f9cfbb6995a9ec8d0611e48c232be1d9db995c
git_status: tracked
size_bytes: 47811
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/backend/pulse/stream/live_timing.py`

> **Summary:** Core live F1 SignalR protocol client, state-merge hub, and canonical `EventEnvelope` translator (`RunMode.LIVE`).

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0700` | VERIFIED |
| **Current Path** | `main/backend/pulse/stream/live_timing.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`, added commit `d418732`) | VERIFIED |
| **Subsystem** | [[Subsystems/Kafka Pipeline]] · [[Subsystems/PULSE Backend]] | VERIFIED |
| **Size** | 47,811 bytes | VERIFIED |

## Purpose & Responsibilities

- Implements SignalR Core (`POST /signalrcore/negotiate?negotiateVersion=1` -> `wss://.../signalrcore`) and SignalR Legacy 1.5 (`GET /signalr/negotiate`) negotiation and WebSocket streaming with `User-Agent: BestHTTP` and cookie forwarding (`stream_signalr_forever`, `parse_signalr_core_frames`, `parse_signalr_legacy_frames`).
- Defines `PUBLIC_STREAMS` (`12` streams: `Heartbeat`, `SessionInfo`, `SessionStatus`, `TrackStatus`, `LapCount`, `ExtrapolatedClock`, `WeatherData`, `DriverList`, `TimingData`, `TimingAppData`, `TopThree`, `RaceControlMessages`) and opt-in `.z` compressed `TELEMETRY_STREAMS` (`CarData.z`, `Position.z`) decoded via raw deflate (`_decompress_z_payload`).
- Maintains coherent merged snapshot state inside `F1LiveStateHub` (`merge_f1_delta`), maps meeting location/short names to PULSE circuit IDs (`resolve_circuit_from_session_info` incl. `lusail`), and translates live frames into canonical `EventEnvelope`s (`RunMode.LIVE`, `SourceRef(source_type="F1_LIVE_TIMING", upstream="F1_FOM_TIMING")`) inside `F1LiveEnvelopeTranslator`.

## Dependencies & Dependents

- **IMPORTS** -> [[Files/Backend/pulse/contracts.py|main/backend/pulse/contracts.py]] · [[Files/Backend/pulse/circuits/catalogue.py|main/backend/pulse/circuits/catalogue.py]]
- **IMPORTED_BY** -> [[Files/Backend/pulse/stream/live_service.py|main/backend/pulse/stream/live_service.py]] · [[Files/Scripts/f1_live_cli.py|main/scripts/f1_live_cli.py]]
- **VERIFIED_BY** -> [[Files/Backend/tests/test_live_timing_ingestion.py|main/backend/tests/test_live_timing_ingestion.py]]

## Data Flow & Runtime Role

1. Connects to `livetiming.formula1.com` and receives snapshots (`R` / `type=3`) + deltas (`M` / `type=1`).
2. `F1LiveStateHub` merges stream trees and exposes formatted timing tower rows, weather, clock, and race control logs.
3. `F1LiveEnvelopeTranslator` emits `SESSION_STARTED`, `SESSION_ENTRY_LIST`, `LAP_COMPLETED`, `VSC_DEPLOYED`, `TRACK_STATUS_*`, `RACE_CONTROL_MESSAGE`, `WEATHER_OBSERVATION`, etc. for downstream Kafka/Bus + Multi-Agent + SIA execution.

## Related Diagrams

- [[Canvas/Master Architecture.canvas]] · [[Canvas/Runtime Pipeline Flow.canvas]] · [[Canvas/Complete Data Lifecycle.canvas]] · [[Canvas/Kafka and Flink Streaming Graph.canvas]]

## Importance

Turns live real-time Formula 1 timing feeds into provenance-tagged canonical `EventEnvelope`s processed uniformly alongside historical captures.

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
