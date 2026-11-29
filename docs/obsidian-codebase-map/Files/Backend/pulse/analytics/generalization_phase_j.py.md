---
file_id: F0019
path: main/backend/pulse/analytics/generalization_phase_j.py
pre_move_path: backend/pulse/analytics/generalization_phase_j.py
classification: MAIN
subsystem: F1 Scientific Analytics
category: Source
sha256: 07feab1f0d65ee01c3c1d07c3182c3946509a8335c1ba868b2adfb3d1c6fd015
git_status: tracked
size_bytes: 28025
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/backend/pulse/analytics/generalization_phase_j.py`

> **Summary:** Phase J Independent Scientific Generalization & Cluster-Bootstrap Uncertainty Module.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0019` | VERIFIED |
| **Current Path** | `main/backend/pulse/analytics/generalization_phase_j.py` | VERIFIED |
| **Pre-Move Path** | `backend/pulse/analytics/generalization_phase_j.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Analytics & Evaluation]] (F1 Scientific Analytics) | VERIFIED |
| **Size** | 28,025 bytes | VERIFIED |
| **SHA-256** | `07feab1f0d65ee01c3c1d07c3182c3946509a8335c1ba868b2adfb3d1c6fd015` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active Phase J 17-race generalization & 2,000-replicate cluster bootstrap evaluation engine

## Purpose, Methods & Known Caveats

- Executes walk-forward (`15` folds), LORO-16, external `2023–2024` (`11` unseen OpenF1 races), and `2,000`-rep stint-clustered block bootstrap CIs (accounting for within-stint lag-1 autocorrelation `~+0.38..+0.40`).
- **Known Caveats (`DEF-05`, `DEF-06`):** `is_wet` checks `comp in {"INTERMEDIATE", "WET"}` after `normalize_compound()` returns `"I"`/`"W"`, and `_build_neutralised_intervals()` (`line 101`) checks `"RED FLAG" in msg`, matching `"CHEQUERED FLAG"` messages.
- **Related Diagrams:** [[Canvas/Dataset Lineage Graph.canvas]] · [[Canvas/Verification and Research Evidence.canvas]]

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `_parse_iso_ts`, `_is_top_constructor`, `_build_neutralised_intervals`, `load_openf1_causal_laps`, `compute_residual_autocorrelation`, `cluster_bootstrap_metrics`, `paired_common_support_comparison`, `run_extended_generalization_suite`
- **External / Stdlib Packages:** `__future__`, `bisect`, `collections`, `datetime`, `json`, `math`, `pathlib`, `random`, `statistics`, `typing`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/analytics/baseline_comparison.py|main/backend/pulse/analytics/baseline_comparison.py]] (`VERIFIED` — from pulse.analytics.baseline_comparison import ...)
- **IMPORTS** -> [[Files/Backend/pulse/analytics/pace_and_tyre.py|main/backend/pulse/analytics/pace_and_tyre.py]] (`VERIFIED` — from pulse.analytics.pace_and_tyre import ...)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_baseline_comparison.py|main/backend/tests/test_baseline_comparison.py]] (`VERIFIED` — Test module main/backend/tests/test_baseline_comparison.py imports module)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/Backend/tests/test_baseline_comparison.py|main/backend/tests/test_baseline_comparison.py]] (`VERIFIED` — from pulse.analytics.generalization_phase_j import ...)
- **IMPORTS** <- [[Files/Scripts/run_phase_j_generalization.py|main/scripts/run_phase_j_generalization.py]] (`VERIFIED` — from pulse.analytics.generalization_phase_j import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
