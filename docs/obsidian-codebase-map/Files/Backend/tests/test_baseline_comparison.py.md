---
file_id: F0087
path: main/backend/tests/test_baseline_comparison.py
pre_move_path: backend/tests/test_baseline_comparison.py
classification: MAIN
subsystem: Verification & Testing
category: Test
sha256: fdf0cf9b39d6ff93439fb95aa802507dcc5b179b873dba485cd0b21aa2c2494c
git_status: tracked
size_bytes: 6186
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/test
---

# `main/backend/tests/test_baseline_comparison.py`

> **Summary:** Regression checks for Priority B baseline comparison and zero-leakage protocol.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0087` | VERIFIED |
| **Current Path** | `main/backend/tests/test_baseline_comparison.py` | VERIFIED |
| **Pre-Move Path** | `backend/tests/test_baseline_comparison.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Verification & Testing]] (Verification & Testing) | VERIFIED |
| **Size** | 6,186 bytes | VERIFIED |
| **SHA-256** | `fdf0cf9b39d6ff93439fb95aa802507dcc5b179b873dba485cd0b21aa2c2494c` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active backend application, package config, tests, or contract ledger

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `_synth_race`, `test_zero_future_leakage_across_all_6_baselines`, `test_sia_and_fusion_ablation_eliminates_false_confirmations`, `test_openf1_causal_loader_no_leakage_and_stint_bootstrap`
- **External / Stdlib Packages:** `__future__`, `asyncio`, `json`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/analytics/baseline_comparison.py|main/backend/pulse/analytics/baseline_comparison.py]] (`VERIFIED` — from pulse.analytics.baseline_comparison import ...)
- **IMPORTS** -> [[Files/Backend/pulse/analytics/generalization_phase_j.py|main/backend/pulse/analytics/generalization_phase_j.py]] (`VERIFIED` — from pulse.analytics.generalization_phase_j import ...)
- **IMPORTS** -> [[Files/Backend/pulse/contracts.py|main/backend/pulse/contracts.py]] (`VERIFIED` — from pulse.contracts import ...)

## Incoming Dependents & Callers

- **VERIFIED_BY** <- [[Files/Backend/pulse/analytics/baseline_comparison.py|main/backend/pulse/analytics/baseline_comparison.py]] (`VERIFIED` — Test module main/backend/tests/test_baseline_comparison.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/analytics/generalization_phase_j.py|main/backend/pulse/analytics/generalization_phase_j.py]] (`VERIFIED` — Test module main/backend/tests/test_baseline_comparison.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/contracts.py|main/backend/pulse/contracts.py]] (`VERIFIED` — Test module main/backend/tests/test_baseline_comparison.py imports module)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
