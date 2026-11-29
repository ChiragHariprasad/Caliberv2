---
file_id: F0022
path: main/backend/pulse/api/router.py
pre_move_path: backend/pulse/api/router.py
classification: MAIN
subsystem: Backend API & App
category: Source
sha256: e352399151bb1898312ac82f29df4ebcdff4384f24ee3ee74fbb54a73d26b99a
git_status: tracked
size_bytes: 21564
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/backend/pulse/api/router.py`

> **Summary:** Active backend application, package config, tests, or contract ledger

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0022` | VERIFIED |
| **Current Path** | `main/backend/pulse/api/router.py` | VERIFIED |
| **Pre-Move Path** | `backend/pulse/api/router.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/PULSE Backend]] (Backend API & App) | VERIFIED |
| **Size** | 21,564 bytes | VERIFIED |
| **SHA-256** | `e352399151bb1898312ac82f29df4ebcdff4384f24ee3ee74fbb54a73d26b99a` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active backend application, package config, tests, or contract ledger

## Purpose, API Surface & Runtime Role

- **Purpose:** FastAPI `/api/*` REST and SSE endpoint layer serving cockpit state, session management, replay controls, live F1 SignalR controls (`d418732`), circuits (`11` incl. `lusail`), and pipeline health.
- **Key Route Groups:** Read endpoints (`/health`, `/session`, `/sessions`, `/drivers`, `/telemetry/{n}`, `/timeline`, `/assessments`, `/findings`, `/agents`, `/circuits`, `/snapshot`, `/pipeline/*`, `/live/status`, `/live/state`, `/replay/status`), bounded SSE `/api/stream` (`500`-event catch-up ring, `try_add_listener(64)`, HTTP `429`), and `12` local POST mutators (plus `/integrity/lab-scenario` = `13` total protected routes) gated by `Depends(require_control_api_key)`.
- **Related Diagrams:** [[Canvas/PULSE Backend Dependency Graph.canvas]] · [[Canvas/Frontend Component Graph.canvas]] · [[Canvas/Replay Architecture.canvas]]

## Code Surface & Environment

- **Classes / Types:** `ControlPayload`, `SessionSelectPayload`, `ReplaySeekPayload`, `ReplaySpeedPayload`
- **Top-Level Functions / Exports:** `get_health`, `get_session`, `get_drivers`, `get_timeline`, `get_assessments`, `get_findings`, `get_agents`, `get_agents_metrics`, `get_finding`, `get_assessment_by_id`, `get_runs`, `get_run`, `_require_registered_session`, `_require_active_session_scope`, `get_session_by_id`, `get_session_drivers`, `get_session_driver_by_number`, `get_session_timeline`, `get_session_track`, `get_session_strategy`, `get_session_assessments`, `get_strategy`, `get_track`, `get_operations`, `get_snapshot`
- **External / Stdlib Packages:** `__future__`, `asyncio`, `datetime`, `fastapi`, `json`, `logging`, `pathlib`, `pydantic`, `time`, `typing`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/api/security.py|main/backend/pulse/api/security.py]] (`VERIFIED` — from pulse.api.security import ...)
- **IMPORTS** -> [[Files/Backend/pulse/circuits/__init__.py|main/backend/pulse/circuits/__init__.py]] (`VERIFIED` — from pulse.circuits import ...)
- **IMPORTS** -> [[Files/Backend/pulse/config.py|main/backend/pulse/config.py]] (`VERIFIED` — from pulse.config import ...)
- **IMPORTS** -> [[Files/Backend/pulse/replay/controller.py|main/backend/pulse/replay/controller.py]] (`VERIFIED` — from pulse.replay.controller import ...)
- **IMPORTS** -> [[Files/Backend/pulse/sessions/registry.py|main/backend/pulse/sessions/registry.py]] (`VERIFIED` — from pulse.sessions.registry import ...)
- **IMPORTS** -> [[Files/Backend/pulse/simulator/runner.py|main/backend/pulse/simulator/runner.py]] (`VERIFIED` — from pulse.simulator.runner import ...)
- **IMPORTS** -> [[Files/Backend/pulse/state/store.py|main/backend/pulse/state/store.py]] (`VERIFIED` — from pulse.state.store import ...)
- **IMPORTS** -> [[Files/Backend/pulse/stream/flink/manager.py|main/backend/pulse/stream/flink/manager.py]] (`VERIFIED` — from pulse.stream.flink.manager import ...)
- **IMPORTS** -> [[Files/Backend/pulse/stream/kafka_io.py|main/backend/pulse/stream/kafka_io.py]] (`VERIFIED` — from pulse.stream.kafka_io import ...)
- **READS_REPORT** -> [[Files/Reports/e2e_report.json|reports/e2e_report.json]] (`VERIFIED` — Path reference matching reports/e2e_report\.json)
- **READS_REPORT** -> [[Files/Reports/full_race/e2e_report.json|reports/full_race/e2e_report.json]] (`VERIFIED` — Path reference matching reports/full_race/e2e_report\.json)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_phase4_2_streaming.py|main/backend/tests/test_phase4_2_streaming.py]] (`VERIFIED` — Test module main/backend/tests/test_phase4_2_streaming.py imports module)

## Incoming Dependents & Callers

- **CALLS_HTTP_API** <- [[Files/Frontend/src/api.ts|main/frontend/src/api.ts]] (`VERIFIED` — /api/* fetch & EventSource endpoints)
- **IMPORTS** <- [[Files/Backend/pulse/api/__init__.py|main/backend/pulse/api/__init__.py]] (`VERIFIED` — from pulse.api.router import ...)
- **IMPORTS** <- [[Files/Backend/pulse/main.py|main/backend/pulse/main.py]] (`VERIFIED` — from pulse.api.router import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_phase4_2_streaming.py|main/backend/tests/test_phase4_2_streaming.py]] (`VERIFIED` — from pulse.api.router import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
