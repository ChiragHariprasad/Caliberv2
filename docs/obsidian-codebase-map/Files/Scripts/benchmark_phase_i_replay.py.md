---
file_id: F0645
path: main/scripts/benchmark_phase_i_replay.py
pre_move_path: scripts/benchmark_phase_i_replay.py
classification: MAIN
subsystem: Operational Scripts
category: Script
sha256: b1c54928a91c6e0e6df1f1667e3bc4f0807bc0fdf084bc2c450a291c6c21b23f
git_status: tracked
size_bytes: 5251
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/script
---

# `main/scripts/benchmark_phase_i_replay.py`

> **Summary:** Reproducible Priority D multi-trial replay benchmark (cold vs cached, random/seq seeks, session switches).

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0645` | VERIFIED |
| **Current Path** | `main/scripts/benchmark_phase_i_replay.py` | VERIFIED |
| **Pre-Move Path** | `scripts/benchmark_phase_i_replay.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Verification & Testing]] (Operational Scripts) | VERIFIED |
| **Size** | 5,251 bytes | VERIFIED |
| **SHA-256** | `b1c54928a91c6e0e6df1f1667e3bc4f0807bc0fdf084bc2c450a291c6c21b23f` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active benchmark, acquisition, documentation guard, or validation script

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `_summarize`, `_run_cold_trial`, `_run_cached_and_session_benchmarks`, `main`
- **External / Stdlib Packages:** `__future__`, `asyncio`, `datetime`, `json`, `os`, `pathlib`, `statistics`, `subprocess`, `sys`, `tempfile`, `time`
- **Environment Variable Keys:** `PULSE_SIA_WAL_PATH`, `PULSE_TRANSPORT_MODE`

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/main.py|main/backend/pulse/main.py]] (`VERIFIED` — from pulse.main import ...)
- **IMPORTS** -> [[Files/Backend/pulse/replay/controller.py|main/backend/pulse/replay/controller.py]] (`VERIFIED` — from pulse.replay.controller import ...)
- **IMPORTS** -> [[Files/Backend/pulse/state/store.py|main/backend/pulse/state/store.py]] (`VERIFIED` — from pulse.state.store import ...)
- **INVOKES_SCRIPT** -> [[Files/Scripts/profile_cold_seek.py|main/scripts/profile_cold_seek.py]] (`VERIFIED` — Path reference matching profile_cold_seek\.py)
- **WRITES_REPORT** -> [[Files/Reports/benchmarks/phase_i_replay_benchmarks.json|reports/benchmarks/phase_i_replay_benchmarks.json]] (`VERIFIED` — Path reference matching phase_i_replay_benchmarks\.json)

## Incoming Dependents & Callers

- None recorded within indexed project-owned files.

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
