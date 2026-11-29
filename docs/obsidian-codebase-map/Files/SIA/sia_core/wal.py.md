---
file_id: F0686
path: main/sia_core_v3/sia_core/wal.py
pre_move_path: sia_core_v3/sia_core/wal.py
classification: MAIN
subsystem: SIA Core v3
category: Source
sha256: 87364ff29721ce9d7efbefdffc695491377e2970a6f170845f142b3153316b0d
git_status: tracked
size_bytes: 20640
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/sia_core_v3/sia_core/wal.py`

> **Summary:** SQLite WAL persistence layer for SIA Core v3.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0686` | VERIFIED |
| **Current Path** | `main/sia_core_v3/sia_core/wal.py` | VERIFIED |
| **Pre-Move Path** | `sia_core_v3/sia_core/wal.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/SIA Core]] (SIA Core v3) | VERIFIED |
| **Size** | 20,640 bytes | VERIFIED |
| **SHA-256** | `87364ff29721ce9d7efbefdffc695491377e2970a6f170845f142b3153316b0d` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Authoritative stdlib Scoped Integrity Algebra kernel & formal verification suite

## Purpose, Schema & Durability Role

- SQLite `journal_mode=WAL` persistence backend (`SIAWALStore`) storing `sia_contracts`, `sia_atoms`, `sia_facts`, `sia_guards`, `sia_decisions`, `sia_assessments`, and `sia_quarantine` partitioned by `session_id`.
- Enables bit-identical `IntegrityEngine` state recovery and hash-chain verification across restarts.
- **Related Diagrams:** [[Canvas/Database and WAL Topology.canvas]] · [[Canvas/SIA Verification Architecture.canvas]] · [[Canvas/Replay Architecture.canvas]]

## Code Surface & Environment

- **Classes / Types:** `SIAWALStore`
- **Top-Level Functions / Exports:** None
- **External / Stdlib Packages:** `__future__`, `json`, `pathlib`, `sqlite3`, `typing`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/SIA/sia_core/algebra.py|main/sia_core_v3/sia_core/algebra.py]] (`VERIFIED` — from sia_core.algebra import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/canon.py|main/sia_core_v3/sia_core/canon.py]] (`VERIFIED` — from sia_core.canon import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/engine.py|main/sia_core_v3/sia_core/engine.py]] (`VERIFIED` — from sia_core.engine import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/evaluator.py|main/sia_core_v3/sia_core/evaluator.py]] (`VERIFIED` — from sia_core.evaluator import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/model.py|main/sia_core_v3/sia_core/model.py]] (`VERIFIED` — from sia_core.model import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/verdict.py|main/sia_core_v3/sia_core/verdict.py]] (`VERIFIED` — from sia_core.verdict import ...)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/SIA/sia_core/__init__.py|main/sia_core_v3/sia_core/__init__.py]] (`VERIFIED` — from sia_core.wal import ...)
- **IMPORTS** <- [[Files/SIA/sia_core/engine.py|main/sia_core_v3/sia_core/engine.py]] (`VERIFIED` — from sia_core.wal import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
