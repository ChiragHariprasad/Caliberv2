---
file_id: F0658
path: main/scripts/run_f1_scientific_eval.py
pre_move_path: scripts/run_f1_scientific_eval.py
classification: MAIN
subsystem: Operational Scripts
category: Script
sha256: 39dbbcd72557a3ee2b907098faba61ee78df95035c4ea5d847c757c75d852f99
git_status: tracked
size_bytes: 8288
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/script
---

# `main/scripts/run_f1_scientific_eval.py`

> **Summary:** Held-Out Causal Evaluation of PULSE Scientific F1 Pace, Tyre & Strategy Models.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0658` | VERIFIED |
| **Current Path** | `main/scripts/run_f1_scientific_eval.py` | VERIFIED |
| **Pre-Move Path** | `scripts/run_f1_scientific_eval.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Verification & Testing]] (Operational Scripts) | VERIFIED |
| **Size** | 8,288 bytes | VERIFIED |
| **SHA-256** | `39dbbcd72557a3ee2b907098faba61ee78df95035c4ea5d847c757c75d852f99` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active benchmark, acquisition, documentation guard, or validation script

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `evaluate`
- **External / Stdlib Packages:** `__future__`, `fastf1`, `json`, `math`, `pathlib`, `statistics`, `sys`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/analytics/pace_and_tyre.py|main/backend/pulse/analytics/pace_and_tyre.py]] (`VERIFIED` — from pulse.analytics.pace_and_tyre import ...)
- **WRITES_REPORT** -> [[Files/Reports/f1_scientific_eval.json|reports/f1_scientific_eval.json]] (`VERIFIED` — Path reference matching reports/f1_scientific_eval\.json)

## Incoming Dependents & Callers

- None recorded within indexed project-owned files.

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
