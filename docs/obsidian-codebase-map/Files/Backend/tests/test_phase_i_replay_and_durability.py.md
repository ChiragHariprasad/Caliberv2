---
file_id: F0105
path: main/backend/tests/test_phase_i_replay_and_durability.py
pre_move_path: backend/tests/test_phase_i_replay_and_durability.py
classification: MAIN
subsystem: Verification & Testing
category: Test
sha256: 3f272f87db9aa65fc231815e2b218323cc835b636867a0822ce8bb3359934e05
git_status: tracked
size_bytes: 2012
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/test
---

# `main/backend/tests/test_phase_i_replay_and_durability.py`

> **Summary:** Priority D regression checks: replay checkpoint corruption fallback, partial WAL recovery, and session isolation.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0105` | VERIFIED |
| **Current Path** | `main/backend/tests/test_phase_i_replay_and_durability.py` | VERIFIED |
| **Pre-Move Path** | `backend/tests/test_phase_i_replay_and_durability.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Verification & Testing]] (Verification & Testing) | VERIFIED |
| **Size** | 2,012 bytes | VERIFIED |
| **SHA-256** | `3f272f87db9aa65fc231815e2b218323cc835b636867a0822ce8bb3359934e05` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active backend application, package config, tests, or contract ledger

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `test_corrupted_checkpoint_falls_back_cleanly_to_cold_replay`, `test_partial_wal_recovery_handles_corrupted_tail_or_fresh_reopen`
- **External / Stdlib Packages:** `__future__`, `pathlib`, `pytest`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/integrity/agent.py|main/backend/pulse/integrity/agent.py]] (`VERIFIED` — from pulse.integrity.agent import ...)
- **IMPORTS** -> [[Files/Backend/pulse/replay/controller.py|main/backend/pulse/replay/controller.py]] (`VERIFIED` — from pulse.replay.controller import ...)

## Incoming Dependents & Callers

- **VERIFIED_BY** <- [[Files/Backend/pulse/integrity/agent.py|main/backend/pulse/integrity/agent.py]] (`VERIFIED` — Test module main/backend/tests/test_phase_i_replay_and_durability.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/replay/controller.py|main/backend/pulse/replay/controller.py]] (`VERIFIED` — Test module main/backend/tests/test_phase_i_replay_and_durability.py imports module)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
