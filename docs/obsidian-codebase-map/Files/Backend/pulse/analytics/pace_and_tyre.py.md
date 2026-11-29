---
file_id: F0020
path: main/backend/pulse/analytics/pace_and_tyre.py
pre_move_path: backend/pulse/analytics/pace_and_tyre.py
classification: MAIN
subsystem: F1 Scientific Analytics
category: Source
sha256: 37c09a534d3a8c2a90fc40a8aaa76cf99ab773f48c75c8591cb4e5c49ede6a6f
git_status: tracked
size_bytes: 41396
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/backend/pulse/analytics/pace_and_tyre.py`

> **Summary:** Scientific Formula 1 Pace, Fuel-Compensated Degradation & Pit Strategy Models.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0020` | VERIFIED |
| **Current Path** | `main/backend/pulse/analytics/pace_and_tyre.py` | VERIFIED |
| **Pre-Move Path** | `backend/pulse/analytics/pace_and_tyre.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Analytics & Evaluation]] (F1 Scientific Analytics) | VERIFIED |
| **Size** | 41,396 bytes | VERIFIED |
| **SHA-256** | `37c09a534d3a8c2a90fc40a8aaa76cf99ab773f48c75c8591cb4e5c49ede6a6f` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Authoritative causal pace, fuel-compensated degradation, and bounded pit-window simulation library

## Purpose, Math & Known Boundaries

- Implements tri-state `resolve_clean_air_status(threshold_sec=1.8)`, `estimate_fuel_burn_rate()` (`(100.0 / total_laps) * 0.035` clamped to `[0.045, 0.095]` or fallback `0.060 s/lap`), `RollingCleanAirPaceEstimator` (rolling median + MAD, fast restart recovery), `FuelCompensatedDegradationModel` (Empirical-Bayes hierarchical compound shrinkage), and `PitWindowStrategySimulator`.
- **Known Caveat:** Direct runtime calls to `RollingCleanAirPaceEstimator.predict_baseline()` produce `90.40%` PI95 vs `94.28%–94.41%` conformal intervals wrapped in `baseline_comparison.py`.
- **Related Diagrams:** [[Canvas/Multi-Agent Architecture.canvas]] · [[Canvas/Verification and Research Evidence.canvas]] · [[Canvas/Dataset Lineage Graph.canvas]]

## Code Surface & Environment

- **Classes / Types:** `BaselinePrediction`, `DegradationEstimate`, `_DriverPaceMemory`, `RollingCleanAirPaceEstimator`, `_StintRecord`, `FuelCompensatedDegradationModel`, `PitWindowStrategySimulator`
- **Top-Level Functions / Exports:** `normalize_compound`, `estimate_fuel_burn_rate`, `resolve_clean_air_status`, `safe_ols_slope`, `_quantile`
- **External / Stdlib Packages:** `__future__`, `collections`, `dataclasses`, `math`, `statistics`, `typing`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/contracts.py|main/backend/pulse/contracts.py]] (`VERIFIED` — from pulse.contracts import ...)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_phase3_f1_scientific.py|main/backend/tests/test_phase3_f1_scientific.py]] (`VERIFIED` — Test module main/backend/tests/test_phase3_f1_scientific.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_phase_i_scientific_semantics.py|main/backend/tests/test_phase_i_scientific_semantics.py]] (`VERIFIED` — Test module main/backend/tests/test_phase_i_scientific_semantics.py imports module)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/Backend/pulse/agents/tyre_strategy.py|main/backend/pulse/agents/tyre_strategy.py]] (`VERIFIED` — from pulse.analytics.pace_and_tyre import ...)
- **IMPORTS** <- [[Files/Backend/pulse/agents/vehicle_response.py|main/backend/pulse/agents/vehicle_response.py]] (`VERIFIED` — from pulse.analytics.pace_and_tyre import ...)
- **IMPORTS** <- [[Files/Backend/pulse/analytics/__init__.py|main/backend/pulse/analytics/__init__.py]] (`VERIFIED` — from pulse.analytics.pace_and_tyre import ...)
- **IMPORTS** <- [[Files/Backend/pulse/analytics/baseline_comparison.py|main/backend/pulse/analytics/baseline_comparison.py]] (`VERIFIED` — from pulse.analytics.pace_and_tyre import ...)
- **IMPORTS** <- [[Files/Backend/pulse/analytics/generalization_phase_j.py|main/backend/pulse/analytics/generalization_phase_j.py]] (`VERIFIED` — from pulse.analytics.pace_and_tyre import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_phase3_f1_scientific.py|main/backend/tests/test_phase3_f1_scientific.py]] (`VERIFIED` — from pulse.analytics.pace_and_tyre import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_phase_i_scientific_semantics.py|main/backend/tests/test_phase_i_scientific_semantics.py]] (`VERIFIED` — from pulse.analytics.pace_and_tyre import ...)
- **IMPORTS** <- [[Files/Scripts/run_f1_scientific_eval.py|main/scripts/run_f1_scientific_eval.py]] (`VERIFIED` — from pulse.analytics.pace_and_tyre import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
