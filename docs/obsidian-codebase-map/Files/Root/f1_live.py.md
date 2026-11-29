---
file_id: F0697
path: f1_live.py
pre_move_path: null
classification: MAIN
subsystem: Live SignalR & Kafka Pipeline
category: Root Tool
sha256: 8c4552ba56279a59d96c35c3fff57a0e6380ab495f8d5664aa3e46a323246afa
git_status: tracked
size_bytes: 9808
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/live-streaming
---

# `f1_live.py`

> **Summary:** Standalone root CLI connecting to Formula 1 SignalR (`livetiming.formula1.com`) and emitting JSON lines to stdout.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0697` | VERIFIED |
| **Current Path** | `f1_live.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`, added commit `d418732`) | VERIFIED |
| **Subsystem** | [[Subsystems/Kafka Pipeline]] (Live SignalR Ingestion) | VERIFIED |
| **Size** | 9,808 bytes | VERIFIED |
| **SHA-256** | `8c4552ba56279a59d96c35c3fff57a0e6380ab495f8d5664aa3e46a323246afa` | VERIFIED |

## Purpose & Responsibilities

- Standalone dependency-minimal SignalR client (`websockets` only) used to inspect or capture live Formula 1 streams without starting the FastAPI/Kafka/Flink stack.
- Negotiates either SignalR Core (`/signalrcore/negotiate?negotiateVersion=1`) or SignalR Legacy 1.5 (`/signalr/negotiate`) using `User-Agent: BestHTTP`.
- Subscribes by default to the `12` free `PUBLIC_STREAMS` (`Heartbeat`, `SessionInfo`, `SessionStatus`, `TrackStatus`, `LapCount`, `ExtrapolatedClock`, `WeatherData`, `DriverList`, `TimingData`, `TimingAppData`, `TopThree`, `RaceControlMessages`) and optionally decompresses `.z` `TELEMETRY_STREAMS` (`CarData.z`, `Position.z`) when `--telemetry` is supplied.

## Dependencies & Dependents

- **Imported By:** [[Files/Root/f1_ui.py|f1_ui.py]] (`import f1_live`)
- **Functional Sibling (Backend Integrated):** [[Files/Backend/pulse/stream/live_timing.py|main/backend/pulse/stream/live_timing.py]] · [[Files/Scripts/f1_live_cli.py|main/scripts/f1_live_cli.py]]

## Data Flow & Runtime Role

1. Resolves HTTP/WS endpoints via `Endpoint(host, plain)` and `negotiate(ep, mode)`.
2. Opens persistent WebSocket stream with HTTP session cookie forwarding, receives initial snapshot (`kind="snapshot"`) and incremental stream updates (`kind="update"`), and prints one JSON object per line to `stdout` while logging diagnostics to `stderr`.
3. Executes outside the FastAPI runtime as an independent acquisition/inspection tool or library dependency for [[Files/Root/f1_ui.py|f1_ui.py]].

## Configuration & Caveats

- CLI flags: `--host`, `--plain`, `--protocol`, `--streams`, `--telemetry`, `--no-heartbeat`, `--pretty`, `--out`, `--seconds`.
- Connects externally to `livetiming.formula1.com`; never used during offline reproducible scientific benchmarks.

## Related Diagrams

- [[Canvas/Master Architecture.canvas]] · [[Canvas/Runtime Pipeline Flow.canvas]] · [[Canvas/Infrastructure and Execution.canvas]] · [[Canvas/Complete Data Lifecycle.canvas]]

## Importance

Primary zero-friction developer tool and standalone SignalR transport reference for PULSE's live Formula 1 ingestion layer.

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
