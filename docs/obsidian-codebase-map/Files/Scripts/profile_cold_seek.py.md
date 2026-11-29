---
file_id: F0655
path: main/scripts/profile_cold_seek.py
pre_move_path: scripts/profile_cold_seek.py
classification: MAIN
subsystem: Operational Scripts
category: Script
sha256: 6717f6fa760eba82fee943627a32ea23701802511e4df3a5a93298a6eaf8b351
git_status: tracked
size_bytes: 3602
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/script
---

# `main/scripts/profile_cold_seek.py`

> **Summary:** Profile truly cold seek(36321) vs cached seeks in isolated cold subprocesses (zero singleton reuse).

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0655` | VERIFIED |
| **Current Path** | `main/scripts/profile_cold_seek.py` | VERIFIED |
| **Pre-Move Path** | `scripts/profile_cold_seek.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Verification & Testing]] (Operational Scripts) | VERIFIED |
| **Size** | 3,602 bytes | VERIFIED |
| **SHA-256** | `6717f6fa760eba82fee943627a32ea23701802511e4df3a5a93298a6eaf8b351` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active benchmark, acquisition, documentation guard, or validation script

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `_measure_once`, `main`
- **External / Stdlib Packages:** `__future__`, `argparse`, `asyncio`, `cProfile`, `io`, `json`, `os`, `pathlib`, `pstats`, `tempfile`, `time`
- **Environment Variable Keys:** `PULSE_SIA_WAL_PATH`, `PULSE_TRANSPORT_MODE`

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/main.py|main/backend/pulse/main.py]] (`VERIFIED` — from pulse.main import ...)
- **IMPORTS** -> [[Files/Backend/pulse/replay/controller.py|main/backend/pulse/replay/controller.py]] (`VERIFIED` — from pulse.replay.controller import ...)
- **IMPORTS** -> [[Files/Backend/pulse/state/store.py|main/backend/pulse/state/store.py]] (`VERIFIED` — from pulse.state.store import ...)

## Incoming Dependents & Callers

- **INVOKES_SCRIPT** <- [[Files/Documentation/validation/VALIDATION_AND_BENCHMARKS.md|docs/validation/VALIDATION_AND_BENCHMARKS.md]] (`VERIFIED` — Path reference matching profile_cold_seek\.py)
- **INVOKES_SCRIPT** <- [[Files/Scripts/benchmark_phase_i_replay.py|main/scripts/benchmark_phase_i_replay.py]] (`VERIFIED` — Path reference matching profile_cold_seek\.py)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
