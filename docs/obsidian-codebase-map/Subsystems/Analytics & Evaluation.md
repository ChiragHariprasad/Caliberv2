---
subsystem: Analytics & Evaluation
package: main/backend/pulse/analytics/
file_count: 4
tags:
  - subsystem
---

# Analytics & Evaluation

> Rolling causal pace estimator (`1.8s` clean-air threshold, `[0.045, 0.095] s/lap` fuel burn), fuel-compensated stint degradation, 6-baseline LORO & `17`-race Phase J generalization.

- **Canonical Location:** `main/backend/pulse/analytics/`
- **Total Mapped Artifacts:** 4 ({'MAIN': 4})
- **Navigation:** [[00 - Start Here]] · [[02 - System Architecture]] · [[Canvas/Verification and Research Evidence.canvas]] · [[Canvas/Dataset Lineage Graph.canvas]]

## Scientific Notes & Discrepancies

- Strictly causal (`predict_baseline()` before `observe_lap()`); `2,000`-rep stint cluster bootstrap across `17` races (`6` FastF1 + `11` OpenF1).
- Documented Phase K caveats: outer conformal PI wrapper in `baseline_comparison.py` (`94.28–94.41%`) vs live `RollingCleanAirPaceEstimator` (`90.40%`), `is_wet` `"INTERMEDIATE"/"WET"` check vs `"I"/"W"` (`line 233`), and `"RED FLAG"` substring match in `_build_neutralised_intervals()` (`generalization_phase_j.py:101`).

## Component Inventory

## Component Inventory

| File Note | Classification | Category | Size |
|---|---|---|---|
| [[Files/Backend/pulse/analytics/__init__.py|main/backend/pulse/analytics/__init__.py]] | `MAIN` | Source | 571 B |
| [[Files/Backend/pulse/analytics/baseline_comparison.py|main/backend/pulse/analytics/baseline_comparison.py]] | `MAIN` | Source | 42,441 B |
| [[Files/Backend/pulse/analytics/generalization_phase_j.py|main/backend/pulse/analytics/generalization_phase_j.py]] | `MAIN` | Source | 28,025 B |
| [[Files/Backend/pulse/analytics/pace_and_tyre.py|main/backend/pulse/analytics/pace_and_tyre.py]] | `MAIN` | Source | 41,396 B |
