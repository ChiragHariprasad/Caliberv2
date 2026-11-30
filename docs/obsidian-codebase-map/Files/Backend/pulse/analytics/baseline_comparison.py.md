---
file_id: F0018
path: main/backend/pulse/analytics/baseline_comparison.py
pre_move_path: backend/pulse/analytics/baseline_comparison.py
classification: MAIN
subsystem: F1 Scientific Analytics
category: Source
sha256: 18e38252746b0ac141168903ac882eb6e1fbebaca94364651abf9bc47edfab7d
git_status: tracked
size_bytes: 42441
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/backend/pulse/analytics/baseline_comparison.py`

> **Summary:** Scientific Validation & Baseline Comparison Framework (Priority B).

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0018` | VERIFIED |
| **Current Path** | `main/backend/pulse/analytics/baseline_comparison.py` | VERIFIED |
| **Pre-Move Path** | `backend/pulse/analytics/baseline_comparison.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Analytics & Evaluation]] (F1 Scientific Analytics) | VERIFIED |
| **Size** | 42,441 bytes | VERIFIED |
| **SHA-256** | `18e38252746b0ac141168903ac882eb6e1fbebaca94364651abf9bc47edfab7d` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active backend application, package config, tests, or contract ledger

## Architectural Role & Verified Behaviour

`baseline_comparison.py` implements causal rolling-origin lap prediction comparisons against naive, rolling-mean, OLS, and EKF/shrinkage baselines (`evaluate_all_baselines_on_race`, `run_ablation_study`, `run_full_validation_suite`).

- **Known Code Defect Preserved in Documentation:** At line 233, `is_wet` checks `comp in {"INTERMEDIATE", "WET"}` after `normalize_compound()` already maps compounds to `"I"` and `"W"`, leaving wet laps flagged `False` identically to `generalization_phase_j.py:233`.
- **Links:** [[Subsystems/Analytics & Evaluation]], [[Files/Backend/pulse/analytics/generalization_phase_j.py]], [[Files/Backend/pulse/analytics/pace_and_tyre.py]]

## Code Surface & Environment

- **Classes / Types:** `CausalLapRecord`, `LapPredictionPoint`, `_BaselineState`
- **Top-Level Functions / Exports:** `_quantile`, `_timedelta_seconds`, `_to_finite_int`, `load_fastf1_causal_laps`, `_eval_regression_fit`, `evaluate_all_baselines_on_race`, `_summarize_predictions`, `run_ablation_study`, `_run_ablation_variant_on_race`, `_ablate_shrinkage_on_races`, `_ablate_sia_and_fusion_gating`, `run_full_validation_suite`
- **External / Stdlib Packages:** `__future__`, `asyncio`, `bisect`, `collections`, `dataclasses`, `datetime`, `fastf1`, `math`, `pathlib`, `statistics`, `typing`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/agents/fusion.py|main/backend/pulse/agents/fusion.py]] (`VERIFIED` — from pulse.agents.fusion import ...)
- **IMPORTS** -> [[Files/Backend/pulse/analytics/pace_and_tyre.py|main/backend/pulse/analytics/pace_and_tyre.py]] (`VERIFIED` — from pulse.analytics.pace_and_tyre import ...)
- **IMPORTS** -> [[Files/Backend/pulse/contracts.py|main/backend/pulse/contracts.py]] (`VERIFIED` — from pulse.contracts import ...)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_baseline_comparison.py|main/backend/tests/test_baseline_comparison.py]] (`VERIFIED` — Test module main/backend/tests/test_baseline_comparison.py imports module)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/Backend/pulse/analytics/generalization_phase_j.py|main/backend/pulse/analytics/generalization_phase_j.py]] (`VERIFIED` — from pulse.analytics.baseline_comparison import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_baseline_comparison.py|main/backend/tests/test_baseline_comparison.py]] (`VERIFIED` — from pulse.analytics.baseline_comparison import ...)
- **IMPORTS** <- [[Files/Scripts/run_baseline_comparison.py|main/scripts/run_baseline_comparison.py]] (`VERIFIED` — from pulse.analytics.baseline_comparison import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
