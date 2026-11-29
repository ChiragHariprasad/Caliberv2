---
file_id: F0698
path: f1_ui.py
pre_move_path: null
classification: MAIN
subsystem: Live SignalR & Cockpit Viewer
category: Root Tool
sha256: 14dda413bce2018724a499c9f1bb31b14952cdc58a3a508ed95da0e37168ed32
git_status: tracked
size_bytes: 16373
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/live-streaming
---

# `f1_ui.py`

> **Summary:** Lightweight standalone Python HTTP+SSE local HTML viewer for merged live F1 SignalR streams (`f1_live.py` UI).

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0698` | VERIFIED |
| **Current Path** | `f1_ui.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`, added commit `d418732`) | VERIFIED |
| **Subsystem** | [[Subsystems/Frontend]] / Live SignalR Viewer | VERIFIED |
| **Size** | 16,373 bytes | VERIFIED |
| **SHA-256** | `14dda413bce2018724a499c9f1bb31b14952cdc58a3a508ed95da0e37168ed32` | VERIFIED |

## Purpose & Responsibilities

- Provides an embedded self-contained HTML+SSE browser viewer over `ThreadingHTTPServer` backed by `f1_live` without requiring Node/Vite or FastAPI/Kafka/Flink.
- Implements recursive delta merging (`merge(dst, patch)`, including dict-indexed list updates and `_deleted` filtering) inside `Hub` so browser clients receive merged stream snapshots rather than raw SignalR deltas.

## Dependencies & Dependents

- **IMPORTS** -> [[Files/Root/f1_live.py|f1_live.py]] (`import f1_live`)
- **Backend Equivalent:** [[Files/Backend/pulse/stream/live_timing.py|main/backend/pulse/stream/live_timing.py]] + [[Files/Frontend/src/components/live/LiveTimingView.tsx|main/frontend/src/components/live/LiveTimingView.tsx]]

## Data Flow & Runtime Role

1. Background thread runs `f1_live` asyncio SignalR subscription and pushes frames into `Hub.apply()`.
2. Serves embedded dashboard HTML and pushes per-client queue diffs (queue maxsize `200`) via local HTTP SSE endpoints.
3. Standalone alternative to the full React + FastAPI cockpit.

## Configuration & Caveats

- **Port Conflict Warning:** Binds `127.0.0.1:8000` by default, which collides with FastAPI (`uvicorn pulse.main:app --port 8000`) if run concurrently; override via CLI `--port`.

## Related Diagrams

- [[Canvas/Infrastructure and Execution.canvas]] · [[Canvas/Runtime Pipeline Flow.canvas]] · [[Canvas/Complete Data Lifecycle.canvas]]

## Importance

Fast single-file diagnostic dashboard proving live SignalR delta merge correctness independently of PULSE's main backend.

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
