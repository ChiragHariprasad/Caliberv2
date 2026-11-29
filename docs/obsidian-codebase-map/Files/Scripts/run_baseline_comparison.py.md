---
file_id: F0656
path: main/scripts/run_baseline_comparison.py
pre_move_path: scripts/run_baseline_comparison.py
classification: MAIN
subsystem: Operational Scripts
category: Script
sha256: c3fc58129b92e74398d804235369d2db9bea8dd08f21a4027bed0eddc501a94f
git_status: tracked
size_bytes: 2538
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/script
---

# `main/scripts/run_baseline_comparison.py`

> **Summary:** Run Priority B scientific validation across all cached FastF1 races and write reproducible JSON reports.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0656` | VERIFIED |
| **Current Path** | `main/scripts/run_baseline_comparison.py` | VERIFIED |
| **Pre-Move Path** | `scripts/run_baseline_comparison.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Verification & Testing]] (Operational Scripts) | VERIFIED |
| **Size** | 2,538 bytes | VERIFIED |
| **SHA-256** | `c3fc58129b92e74398d804235369d2db9bea8dd08f21a4027bed0eddc501a94f` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active benchmark, acquisition, documentation guard, or validation script

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `main`
- **External / Stdlib Packages:** `__future__`, `datetime`, `json`, `pathlib`, `warnings`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/analytics/baseline_comparison.py|main/backend/pulse/analytics/baseline_comparison.py]] (`VERIFIED` — from pulse.analytics.baseline_comparison import ...)
- **WRITES_REPORT** -> [[Files/Reports/benchmarks/ablation_study.json|reports/benchmarks/ablation_study.json]] (`VERIFIED` — Path reference matching ablation_study\.json)
- **WRITES_REPORT** -> [[Files/Reports/benchmarks/baseline_comparison.json|reports/benchmarks/baseline_comparison.json]] (`VERIFIED` — Path reference matching baseline_comparison\.json)

## Incoming Dependents & Callers

- None recorded within indexed project-owned files.

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
