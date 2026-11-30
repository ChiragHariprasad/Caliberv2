---
file_id: F0100
path: main/backend/tests/test_phase4_2_streaming.py
pre_move_path: backend/tests/test_phase4_2_streaming.py
classification: MAIN
subsystem: Verification & Testing
category: Test
sha256: b90b7d70c48442010592a83b0bdaacdb8145a8592967939c2245c7d93afe70ff
git_status: tracked
size_bytes: 12730
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/test
---

# `main/backend/tests/test_phase4_2_streaming.py`

> **Summary:** PULSE Phase 4.2 — Automated Streaming Test Suite.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0100` | VERIFIED |
| **Current Path** | `main/backend/tests/test_phase4_2_streaming.py` | VERIFIED |
| **Pre-Move Path** | `backend/tests/test_phase4_2_streaming.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Verification & Testing]] (Verification & Testing) | VERIFIED |
| **Size** | 12,730 bytes | VERIFIED |
| **SHA-256** | `b90b7d70c48442010592a83b0bdaacdb8145a8592967939c2245c7d93afe70ff` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active backend application, package config, tests, or contract ledger

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `test_01_replay_lifecycle_transitions`, `test_02_allowed_speeds_and_scaling`, `test_03_replay_seek_by_index`, `test_04_replay_seek_by_elapsed_ms`, `test_05_run_id_isolation_on_reset`, `test_06_session_registry_catalogue`, `test_07_session_switch_to_historical`, `test_08_session_switch_to_no_session_data`, `test_09_circuit_geometry_preservation_on_no_session_data`, `test_10_sse_sequence_monotonicity`, `test_11_last_event_id_reconnection_buffer`, `test_12_sse_endpoint_initial_snapshot`, `test_13_sse_typed_session_update_emission`, `test_14_sse_typed_driver_update_emission`, `test_15_sse_typed_replay_status_emission`, `test_16_api_replay_status_contract`, `test_17_api_replay_speed_contract`, `test_18_api_sessions_catalogue_and_selection`, `test_19_zero_emojis_in_frontend`, `test_20_execution_transparency_metrics_increment`
- **External / Stdlib Packages:** `__future__`, `fastapi`, `pathlib`, `pytest`, `re`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/api/router.py|main/backend/pulse/api/router.py]] (`VERIFIED` — from pulse.api.router import ...)
- **IMPORTS** -> [[Files/Backend/pulse/main.py|main/backend/pulse/main.py]] (`VERIFIED` — from pulse.main import ...)
- **IMPORTS** -> [[Files/Backend/pulse/replay/controller.py|main/backend/pulse/replay/controller.py]] (`VERIFIED` — from pulse.replay.controller import ...)
- **IMPORTS** -> [[Files/Backend/pulse/sessions/registry.py|main/backend/pulse/sessions/registry.py]] (`VERIFIED` — from pulse.sessions.registry import ...)

## Incoming Dependents & Callers

- **VERIFIED_BY** <- [[Files/Backend/pulse/api/router.py|main/backend/pulse/api/router.py]] (`VERIFIED` — Test module main/backend/tests/test_phase4_2_streaming.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/main.py|main/backend/pulse/main.py]] (`VERIFIED` — Test module main/backend/tests/test_phase4_2_streaming.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/replay/controller.py|main/backend/pulse/replay/controller.py]] (`VERIFIED` — Test module main/backend/tests/test_phase4_2_streaming.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/sessions/registry.py|main/backend/pulse/sessions/registry.py]] (`VERIFIED` — Test module main/backend/tests/test_phase4_2_streaming.py imports module)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
