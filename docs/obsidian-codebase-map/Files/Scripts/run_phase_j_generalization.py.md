---
file_id: F0659
path: main/scripts/run_phase_j_generalization.py
pre_move_path: scripts/run_phase_j_generalization.py
classification: MAIN
subsystem: Operational Scripts
category: Script
sha256: e85a9efbf9060f9b5a87ccd068192cc6d1f216008b738cf0b4aa09aebfe197f9
git_status: tracked
size_bytes: 2593
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/script
---

# `main/scripts/run_phase_j_generalization.py`

> **Summary:** Run Phase J extended scientific generalization & stint-level block bootstrap validation.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0659` | VERIFIED |
| **Current Path** | `main/scripts/run_phase_j_generalization.py` | VERIFIED |
| **Pre-Move Path** | `scripts/run_phase_j_generalization.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Verification & Testing]] (Operational Scripts) | VERIFIED |
| **Size** | 2,593 bytes | VERIFIED |
| **SHA-256** | `e85a9efbf9060f9b5a87ccd068192cc6d1f216008b738cf0b4aa09aebfe197f9` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active benchmark, acquisition, documentation guard, or validation script

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `main`
- **External / Stdlib Packages:** `__future__`, `datetime`, `json`, `pathlib`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/analytics/generalization_phase_j.py|main/backend/pulse/analytics/generalization_phase_j.py]] (`VERIFIED` — from pulse.analytics.generalization_phase_j import ...)
- **WRITES_REPORT** -> [[Files/Reports/benchmarks/phase_j_generalization.json|reports/benchmarks/phase_j_generalization.json]] (`VERIFIED` — Path reference matching phase_j_generalization\.json)

## Incoming Dependents & Callers

- None recorded within indexed project-owned files.

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
