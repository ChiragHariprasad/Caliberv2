---
file_id: F0050
path: main/backend/pulse/replay/controller.py
pre_move_path: backend/pulse/replay/controller.py
classification: MAIN
subsystem: Replay & State
category: Source
sha256: 4525d945e3943950c8402a12bb2b1c6d89fa690ba7ee5f972e89a527cc2dc1c8
git_status: tracked
size_bytes: 24137
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/backend/pulse/replay/controller.py`

> **Summary:** Active backend application, package config, tests, or contract ledger

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0050` | VERIFIED |
| **Current Path** | `main/backend/pulse/replay/controller.py` | VERIFIED |
| **Pre-Move Path** | `backend/pulse/replay/controller.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Replay Architecture]] (Replay & State) | VERIFIED |
| **Size** | 24,137 bytes | VERIFIED |
| **SHA-256** | `4525d945e3943950c8402a12bb2b1c6d89fa690ba7ee5f972e89a527cc2dc1c8` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active deterministic replay engine with keyframe checkpoints & seek reconstruction

## Purpose, Algorithm & Live Integration

- **Purpose:** Orchestrates `REPLAY` session loading (`captures/*/envelopes.jsonl`), play/pause/resume/reset/speed controls (`ALLOWED_SPEEDS = [0.25, 0.5, 1.0, 2.0, 5.0]`), deterministic keyframe checkpoints (`CHECKPOINT_INTERVAL = 2000`, capped at `MAX_CHECKPOINTS_PER_SESSION = 35`), and arbitrary `seek(target_index)` reconstruction (`publish=False` locally, pausing/resuming SIA WAL sync cleanly and falling back to cold `seek(0)` if a checkpoint pickle is corrupted).
- **Live SignalR Interaction (`d418732`):** Integrates `live_svc` (`LiveTimingService`) on session switch/stop/reset so switching to `f1-live-current` cleanly halts historical loops and routes live `RunMode.LIVE` envelopes through `ReplayEventProcessor`.
- **Related Diagrams:** [[Canvas/Replay Architecture.canvas]] · [[Canvas/Runtime Pipeline Flow.canvas]] · [[Canvas/PULSE Backend Dependency Graph.canvas]]

## Code Surface & Environment

- **Classes / Types:** `ReplayStatus`, `ReplayController`
- **Top-Level Functions / Exports:** `get_replay_controller`
- **External / Stdlib Packages:** `__future__`, `asyncio`, `collections`, `datetime`, `enum`, `json`, `logging`, `pathlib`, `typing`, `uuid`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/contracts.py|main/backend/pulse/contracts.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** -> [[Files/Backend/pulse/sessions/registry.py|main/backend/pulse/sessions/registry.py]] (`VERIFIED` — from pulse.sessions.registry import ...)
- **IMPORTS** -> [[Files/Backend/pulse/simulator/scenarios.py|main/backend/pulse/simulator/scenarios.py]] (`VERIFIED` — from pulse.simulator.scenarios import ...)
- **IMPORTS** -> [[Files/Backend/pulse/state/store.py|main/backend/pulse/state/store.py]] (`VERIFIED` — from pulse.state.store import ...)
- **IMPORTS** -> [[Files/Backend/pulse/stream/bus.py|main/backend/pulse/stream/bus.py]] (`VERIFIED` — from pulse.stream.bus import ...)
- **IMPORTS** -> [[Files/Backend/pulse/topics.py|main/backend/pulse/topics.py]] (`VERIFIED` — from pulse.topics import ...)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_phase10_audit_regressions.py|main/backend/tests/test_phase10_audit_regressions.py]] (`VERIFIED` — Test module main/backend/tests/test_phase10_audit_regressions.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_phase4_2_streaming.py|main/backend/tests/test_phase4_2_streaming.py]] (`VERIFIED` — Test module main/backend/tests/test_phase4_2_streaming.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_phase6_replay_and_api_isolation.py|main/backend/tests/test_phase6_replay_and_api_isolation.py]] (`VERIFIED` — Test module main/backend/tests/test_phase6_replay_and_api_isolation.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_phase_h_verification.py|main/backend/tests/test_phase_h_verification.py]] (`VERIFIED` — Test module main/backend/tests/test_phase_h_verification.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_phase_i_replay_and_durability.py|main/backend/tests/test_phase_i_replay_and_durability.py]] (`VERIFIED` — Test module main/backend/tests/test_phase_i_replay_and_durability.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_replay_processing.py|main/backend/tests/test_replay_processing.py]] (`VERIFIED` — Test module main/backend/tests/test_replay_processing.py imports module)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/Backend/pulse/api/router.py|main/backend/pulse/api/router.py]] (`VERIFIED` — from pulse.replay.controller import ...)
- **IMPORTS** <- [[Files/Backend/pulse/main.py|main/backend/pulse/main.py]] (`VERIFIED` — from pulse.replay.controller import ...)
- **IMPORTS** <- [[Files/Backend/pulse/replay/__init__.py|main/backend/pulse/replay/__init__.py]] (`VERIFIED` — from pulse.replay.controller import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_phase10_audit_regressions.py|main/backend/tests/test_phase10_audit_regressions.py]] (`VERIFIED` — from pulse.replay.controller import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_phase4_2_streaming.py|main/backend/tests/test_phase4_2_streaming.py]] (`VERIFIED` — from pulse.replay.controller import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_phase6_replay_and_api_isolation.py|main/backend/tests/test_phase6_replay_and_api_isolation.py]] (`VERIFIED` — from pulse.replay.controller import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_phase_h_verification.py|main/backend/tests/test_phase_h_verification.py]] (`VERIFIED` — from pulse.replay.controller import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_phase_i_replay_and_durability.py|main/backend/tests/test_phase_i_replay_and_durability.py]] (`VERIFIED` — from pulse.replay.controller import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_replay_processing.py|main/backend/tests/test_replay_processing.py]] (`VERIFIED` — from pulse.replay.controller import ...)
- **IMPORTS** <- [[Files/Scripts/benchmark_phase_i_replay.py|main/scripts/benchmark_phase_i_replay.py]] (`VERIFIED` — from pulse.replay.controller import ...)
- **IMPORTS** <- [[Files/Scripts/benchmark_phase_j_replay.py|main/scripts/benchmark_phase_j_replay.py]] (`VERIFIED` — from pulse.replay.controller import ...)
- **IMPORTS** <- [[Files/Scripts/benchmark_pipeline_latency.py|main/scripts/benchmark_pipeline_latency.py]] (`VERIFIED` — import pulse.replay.controller)
- **IMPORTS** <- [[Files/Scripts/profile_cold_seek.py|main/scripts/profile_cold_seek.py]] (`VERIFIED` — from pulse.replay.controller import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
