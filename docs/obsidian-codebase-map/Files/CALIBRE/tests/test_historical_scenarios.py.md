---
file_id: F0139
path: main/calibre_core/tests/test_historical_scenarios.py
pre_move_path: calibre_core/tests/test_historical_scenarios.py
classification: MAIN
subsystem: CALIBRE Core
category: Test
sha256: f97d6c81cde2c82ecfd00d143cb73a5a00c9b988ea7e3a095413e248eed1a031
git_status: tracked
size_bytes: 12130
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/test
---

# `main/calibre_core/tests/test_historical_scenarios.py`

> **Summary:** Historical Scenario Test Suite for CALIBRE.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0139` | VERIFIED |
| **Current Path** | `main/calibre_core/tests/test_historical_scenarios.py` | VERIFIED |
| **Pre-Move Path** | `calibre_core/tests/test_historical_scenarios.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/CALIBRE Core]] (CALIBRE Core) | VERIFIED |
| **Size** | 12,130 bytes | VERIFIED |
| **SHA-256** | `f97d6c81cde2c82ecfd00d143cb73a5a00c9b988ea7e3a095413e248eed1a031` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active durable provenance, archive verifier, circuit geometry & A1-A5 contracts

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `test_scenario_abu_dhabi_2021_safety_car_restart_timing`, `test_scenario_monaco_pit_lane_pattern_p3_uncertainty_witness`, `test_scenario_monaco_expired_layout_reference_fact`, `test_scenario_saudi_arabia_lap_37_kinematic_deceleration_anomaly`, `test_scenario_austria_2023_post_finality_amendment_invariance`, `test_scenario_belgium_2021_red_flag_decision_voiding`
- **External / Stdlib Packages:** `__future__`, `datetime`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/CALIBRE/agents/spatial.py|main/calibre_core/agents/spatial.py]] (`VERIFIED` — from calibre_core.agents.spatial import ...)
- **IMPORTS** -> [[Files/CALIBRE/agents/telemetry.py|main/calibre_core/agents/telemetry.py]] (`VERIFIED` — from calibre_core.agents.telemetry import ...)
- **IMPORTS** -> [[Files/CALIBRE/contracts/catalogue.py|main/calibre_core/contracts/catalogue.py]] (`VERIFIED` — from calibre_core.contracts.catalogue import ...)
- **IMPORTS** -> [[Files/CALIBRE/durable.py|main/calibre_core/durable.py]] (`VERIFIED` — from calibre_core.durable import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/algebra.py|main/sia_core_v3/sia_core/algebra.py]] (`VERIFIED` — from sia_core.algebra import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/engine.py|main/sia_core_v3/sia_core/engine.py]] (`VERIFIED` — from sia_core.engine import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/model.py|main/sia_core_v3/sia_core/model.py]] (`VERIFIED` — from sia_core.model import ...)

## Incoming Dependents & Callers

- **VERIFIED_BY** <- [[Files/CALIBRE/agents/spatial.py|main/calibre_core/agents/spatial.py]] (`VERIFIED` — Test module main/calibre_core/tests/test_historical_scenarios.py imports module)
- **VERIFIED_BY** <- [[Files/CALIBRE/agents/telemetry.py|main/calibre_core/agents/telemetry.py]] (`VERIFIED` — Test module main/calibre_core/tests/test_historical_scenarios.py imports module)
- **VERIFIED_BY** <- [[Files/CALIBRE/contracts/catalogue.py|main/calibre_core/contracts/catalogue.py]] (`VERIFIED` — Test module main/calibre_core/tests/test_historical_scenarios.py imports module)
- **VERIFIED_BY** <- [[Files/CALIBRE/durable.py|main/calibre_core/durable.py]] (`VERIFIED` — Test module main/calibre_core/tests/test_historical_scenarios.py imports module)
- **VERIFIED_BY** <- [[Files/SIA/sia_core/algebra.py|main/sia_core_v3/sia_core/algebra.py]] (`VERIFIED` — Test module main/calibre_core/tests/test_historical_scenarios.py imports module)
- **VERIFIED_BY** <- [[Files/SIA/sia_core/engine.py|main/sia_core_v3/sia_core/engine.py]] (`VERIFIED` — Test module main/calibre_core/tests/test_historical_scenarios.py imports module)
- **VERIFIED_BY** <- [[Files/SIA/sia_core/model.py|main/sia_core_v3/sia_core/model.py]] (`VERIFIED` — Test module main/calibre_core/tests/test_historical_scenarios.py imports module)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
