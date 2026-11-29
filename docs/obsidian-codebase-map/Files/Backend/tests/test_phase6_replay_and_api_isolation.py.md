---
file_id: F0103
path: main/backend/tests/test_phase6_replay_and_api_isolation.py
pre_move_path: backend/tests/test_phase6_replay_and_api_isolation.py
classification: MAIN
subsystem: Verification & Testing
category: Test
sha256: 9f5b84bf769283a8c61d9ac55f1f6c1de95203ba10446cc10e56e88bdbc98a7c
git_status: tracked
size_bytes: 5792
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/test
---

# `main/backend/tests/test_phase6_replay_and_api_isolation.py`

> **Summary:** Phase 6 Tests:

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0103` | VERIFIED |
| **Current Path** | `main/backend/tests/test_phase6_replay_and_api_isolation.py` | VERIFIED |
| **Pre-Move Path** | `backend/tests/test_phase6_replay_and_api_isolation.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Verification & Testing]] (Verification & Testing) | VERIFIED |
| **Size** | 5,792 bytes | VERIFIED |
| **SHA-256** | `9f5b84bf769283a8c61d9ac55f1f6c1de95203ba10446cc10e56e88bdbc98a7c` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active backend application, package config, tests, or contract ledger

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `test_api_session_isolation_and_replay_speed_validation`, `test_session_switch_resets_counters_and_keyframe_seek_equivalence`
- **External / Stdlib Packages:** `__future__`, `fastapi`, `os`, `time`
- **Environment Variable Keys:** `PULSE_SIA_WAL_PATH`, `PULSE_TRANSPORT_MODE`

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/main.py|main/backend/pulse/main.py]] (`VERIFIED` — from pulse.main import ...)
- **IMPORTS** -> [[Files/Backend/pulse/replay/controller.py|main/backend/pulse/replay/controller.py]] (`VERIFIED` — from pulse.replay.controller import ...)
- **IMPORTS** -> [[Files/Backend/pulse/state/store.py|main/backend/pulse/state/store.py]] (`VERIFIED` — from pulse.state.store import ...)

## Incoming Dependents & Callers

- **VERIFIED_BY** <- [[Files/Backend/pulse/main.py|main/backend/pulse/main.py]] (`VERIFIED` — Test module main/backend/tests/test_phase6_replay_and_api_isolation.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/replay/controller.py|main/backend/pulse/replay/controller.py]] (`VERIFIED` — Test module main/backend/tests/test_phase6_replay_and_api_isolation.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/state/store.py|main/backend/pulse/state/store.py]] (`VERIFIED` — Test module main/backend/tests/test_phase6_replay_and_api_isolation.py imports module)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
