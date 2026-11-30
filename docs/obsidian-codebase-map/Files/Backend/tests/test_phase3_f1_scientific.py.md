---
file_id: F0099
path: main/backend/tests/test_phase3_f1_scientific.py
pre_move_path: backend/tests/test_phase3_f1_scientific.py
classification: MAIN
subsystem: Verification & Testing
category: Test
sha256: 9c37c4773ac064c6efe359fac9c34ce59fbab37ab3bf2cb42a0ff69f33a63038
git_status: tracked
size_bytes: 10875
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/test
---

# `main/backend/tests/test_phase3_f1_scientific.py`

> **Summary:** Phase 3 Scientific Tests:

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0099` | VERIFIED |
| **Current Path** | `main/backend/tests/test_phase3_f1_scientific.py` | VERIFIED |
| **Pre-Move Path** | `backend/tests/test_phase3_f1_scientific.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Verification & Testing]] (Verification & Testing) | VERIFIED |
| **Size** | 10,875 bytes | VERIFIED |
| **SHA-256** | `9c37c4773ac064c6efe359fac9c34ce59fbab37ab3bf2cb42a0ff69f33a63038` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active backend application, package config, tests, or contract ledger

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `_lap_evt`, `test_no_hardcoded_76s_baseline_and_stint_reset`, `test_fuel_compensated_slope_recovers_positive_tyre_deg_from_negative_raw_laps`, `test_empirical_pit_loss_and_field_gap_reentry_no_p_minus_1`, `test_agents_03_and_04_do_not_invent_baselines_or_age23_stints`, `test_fastf1_cached_dry_races_pace_mae_under_half_second`
- **External / Stdlib Packages:** `__future__`, `datetime`, `fastf1`, `pathlib`, `pytest`, `unittest`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/agents/tyre_strategy.py|main/backend/pulse/agents/tyre_strategy.py]] (`VERIFIED` — from pulse.agents.tyre_strategy import ...)
- **IMPORTS** -> [[Files/Backend/pulse/agents/vehicle_response.py|main/backend/pulse/agents/vehicle_response.py]] (`VERIFIED` — from pulse.agents.vehicle_response import ...)
- **IMPORTS** -> [[Files/Backend/pulse/analytics/pace_and_tyre.py|main/backend/pulse/analytics/pace_and_tyre.py]] (`VERIFIED` — from pulse.analytics.pace_and_tyre import ...)
- **IMPORTS** -> [[Files/Backend/pulse/contracts.py|main/backend/pulse/contracts.py]] (`VERIFIED` — from pulse.contracts import ...)

## Incoming Dependents & Callers

- **VERIFIED_BY** <- [[Files/Backend/pulse/agents/tyre_strategy.py|main/backend/pulse/agents/tyre_strategy.py]] (`VERIFIED` — Test module main/backend/tests/test_phase3_f1_scientific.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/agents/vehicle_response.py|main/backend/pulse/agents/vehicle_response.py]] (`VERIFIED` — Test module main/backend/tests/test_phase3_f1_scientific.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/analytics/pace_and_tyre.py|main/backend/pulse/analytics/pace_and_tyre.py]] (`VERIFIED` — Test module main/backend/tests/test_phase3_f1_scientific.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/contracts.py|main/backend/pulse/contracts.py]] (`VERIFIED` — Test module main/backend/tests/test_phase3_f1_scientific.py imports module)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
