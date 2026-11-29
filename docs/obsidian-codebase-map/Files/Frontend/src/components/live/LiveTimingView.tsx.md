---
file_id: F0704
path: main/frontend/src/components/live/LiveTimingView.tsx
pre_move_path: null
classification: MAIN
subsystem: Frontend Cockpit
category: Source
sha256: 30563b18f9e6729a037a16e803911200ef5d5a2d378f94a0846699563e2d5126
git_status: tracked
size_bytes: 13321
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/frontend/src/components/live/LiveTimingView.tsx`

> **Summary:** 6th primary Cockpit tab rendering live SignalR connection controls, stream pills, timing tower, clock, weather, and FIA race control notices.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0704` | VERIFIED |
| **Current Path** | `main/frontend/src/components/live/LiveTimingView.tsx` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`, added commit `d418732`) | VERIFIED |
| **Subsystem** | [[Subsystems/Frontend]] | VERIFIED |
| **Size** | 13,321 bytes | VERIFIED |

## Purpose & Responsibilities

- Implements the `'live'` (`Live F1 Timing`) tab rendered by [[Files/Frontend/src/App.tsx|App.tsx]] and navigated from [[Files/Frontend/src/components/shell/AppHeader.tsx|AppHeader.tsx]].
- Connects to `/api/live/status`, `/api/live/state`, `POST /api/live/start` (with optional opt-in telemetry checkbox and protocol selector `auto|core|legacy`), and `POST /api/live/stop`.
- Subscribes to `LIVE_TIMING_UPDATED` SSE pushes (plus background fallback polling) to render live session info, extrapolated race clock, air/track weather, active `PUBLIC_STREAMS` pills, `20`-car live timing leaderboard (position, driver TLA, compound, stint laps, gap, last lap, sector times), and live FIA Race Control feed.

## Dependencies & Dependents

- **IMPORTS** -> [[Files/Frontend/src/api.ts|main/frontend/src/api.ts]] · [[Files/Frontend/src/types.ts|main/frontend/src/types.ts]]
- **IMPORTED_BY** -> [[Files/Frontend/src/App.tsx|main/frontend/src/App.tsx]]

## Caveats

- Depends on `postJson()` in `api.ts`; when backend `PULSE_REQUIRE_CONTROL_AUTH=true` outside dev loopback, UI `Start`/`Stop` mutators require proxy-injected credentials because `postJson()` does not currently send `X-PULSE-API-Key`.

## Related Diagrams

- [[Canvas/Frontend Component Graph.canvas]] · [[Canvas/Runtime Pipeline Flow.canvas]] · [[Canvas/Master Architecture.canvas]]

## Importance

Surfaces PULSE's live real-time F1 SignalR ingestion pipeline interactively in the Mission Control Cockpit.

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
