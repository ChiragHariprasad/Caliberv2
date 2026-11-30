---
file_id: F0057
path: main/backend/pulse/state/__init__.py
pre_move_path: backend/pulse/state/__init__.py
classification: MAIN
subsystem: Replay & State
category: Source
sha256: b4ee5bfea1c1d9d352ea72e39ce116538df76c63da9238f6dc68f64979580ab8
git_status: tracked
size_bytes: 103
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/backend/pulse/state/__init__.py`

> **Summary:** Active backend application, package config, tests, or contract ledger

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0057` | VERIFIED |
| **Current Path** | `main/backend/pulse/state/__init__.py` | VERIFIED |
| **Pre-Move Path** | `backend/pulse/state/__init__.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Replay Architecture]] (Replay & State) | VERIFIED |
| **Size** | 103 bytes | VERIFIED |
| **SHA-256** | `b4ee5bfea1c1d9d352ea72e39ce116538df76c63da9238f6dc68f64979580ab8` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active backend application, package config, tests, or contract ledger

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** None
- **External / Stdlib Packages:** None
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/state/store.py|main/backend/pulse/state/store.py]] (`VERIFIED` — from pulse.state.store import ...)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_fusion.py|main/backend/tests/test_fusion.py]] (`VERIFIED` — Test module main/backend/tests/test_fusion.py imports module)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/Backend/tests/test_fusion.py|main/backend/tests/test_fusion.py]] (`VERIFIED` — from pulse.state import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
