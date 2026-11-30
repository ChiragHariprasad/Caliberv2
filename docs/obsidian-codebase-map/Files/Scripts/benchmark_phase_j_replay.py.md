---
file_id: F0647
path: main/scripts/benchmark_phase_j_replay.py
pre_move_path: scripts/benchmark_phase_j_replay.py
classification: MAIN
subsystem: Operational Scripts
category: Script
sha256: bc356647dd7088bf07d5fdab42cdec33fc885484df47f941f86ca8af101fa4bc
git_status: tracked
size_bytes: 15972
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/script
---

# `main/scripts/benchmark_phase_j_replay.py`

> **Summary:** Phase J Release Replay Performance & Boundary Decomposition Benchmark.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0647` | VERIFIED |
| **Current Path** | `main/scripts/benchmark_phase_j_replay.py` | VERIFIED |
| **Pre-Move Path** | `scripts/benchmark_phase_j_replay.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Verification & Testing]] (Operational Scripts) | VERIFIED |
| **Size** | 15,972 bytes | VERIFIED |
| **SHA-256** | `bc356647dd7088bf07d5fdab42cdec33fc885484df47f941f86ca8af101fa4bc` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active benchmark, acquisition, documentation guard, or validation script

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `_stats`, `_worker_single_cold`, `_worker_wal_restart_recovery`, `_run_subproc`, `_free_port`, `_http_json`, `_measure_http_boundaries`, `main`
- **External / Stdlib Packages:** `__future__`, `argparse`, `asyncio`, `datetime`, `json`, `os`, `pathlib`, `socket`, `statistics`, `subprocess`, `sys`, `tempfile`, `time`, `typing`, `urllib`
- **Environment Variable Keys:** `PULSE_SIA_WAL_PATH`, `PULSE_TRANSPORT_MODE`

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/integrity/agent.py|main/backend/pulse/integrity/agent.py]] (`VERIFIED` — from pulse.integrity.agent import ...)
- **IMPORTS** -> [[Files/Backend/pulse/main.py|main/backend/pulse/main.py]] (`VERIFIED` — from pulse.main import ...)
- **IMPORTS** -> [[Files/Backend/pulse/replay/controller.py|main/backend/pulse/replay/controller.py]] (`VERIFIED` — from pulse.replay.controller import ...)
- **IMPORTS** -> [[Files/Backend/pulse/state/store.py|main/backend/pulse/state/store.py]] (`VERIFIED` — from pulse.state.store import ...)
- **WRITES_REPORT** -> [[Files/Reports/benchmarks/phase_j_replay_benchmarks.json|reports/benchmarks/phase_j_replay_benchmarks.json]] (`VERIFIED` — Path reference matching phase_j_replay_benchmarks\.json)

## Incoming Dependents & Callers

- None recorded within indexed project-owned files.

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
