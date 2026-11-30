---
file_id: F0124
path: main/calibre_core/contracts/catalogue.py
pre_move_path: calibre_core/contracts/catalogue.py
classification: MAIN
subsystem: CALIBRE Core
category: Source
sha256: 4863c28e74d83f33a51bd74ad89d00473227a1121395b476855df15945d83767
git_status: tracked
size_bytes: 21619
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/calibre_core/contracts/catalogue.py`

> **Summary:** CALIBRE F1 Contract Catalogue (C01 through C13).

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0124` | VERIFIED |
| **Current Path** | `main/calibre_core/contracts/catalogue.py` | VERIFIED |
| **Pre-Move Path** | `calibre_core/contracts/catalogue.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/CALIBRE Core]] (CALIBRE Core) | VERIFIED |
| **Size** | 21,619 bytes | VERIFIED |
| **SHA-256** | `4863c28e74d83f33a51bd74ad89d00473227a1121395b476855df15945d83767` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active durable provenance, archive verifier, circuit geometry & A1-A5 contracts

## Architectural Role & Verified Behaviour

`calibre_core/contracts/catalogue.py` defines CALIBRE's contract catalogue covering standalone companion verification rules across circuits and telemetry streams.

- **Distinction from PULSE Contracts:** Separate from PULSE's 5 runtime integrity contracts (`lap_time`, `pit_speed`, `sector_time`, `driver_position`, `weather_observation`) in [[Files/Backend/pulse/integrity/contracts.py]].
- **Links:** [[Subsystems/CALIBRE Core]], [[Files/CALIBRE/admission.py]], [[Files/Backend/pulse/integrity/contracts.py]]

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `get_c01_lap_time`, `get_c02_sector_sum`, `get_c03_pit_speed`, `get_c04_vehicle_kinematics`, `get_c05_telemetry_alignment`, `get_c06_position_track`, `get_c07_session_status`, `get_c08_incident_timing`, `get_c09_weather_reporting`, `get_c10_weather_advisory`, `get_c11_feed_integrity`, `get_c12_monitor_health`, `get_c13_rule_regime`, `get_contract`, `list_all_contracts`
- **External / Stdlib Packages:** `__future__`, `collections`, `typing`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **VERIFIED_BY** -> [[Files/CALIBRE/tests/test_agents_and_contracts.py|main/calibre_core/tests/test_agents_and_contracts.py]] (`VERIFIED` — Test module main/calibre_core/tests/test_agents_and_contracts.py imports module)
- **VERIFIED_BY** -> [[Files/CALIBRE/tests/test_historical_scenarios.py|main/calibre_core/tests/test_historical_scenarios.py]] (`VERIFIED` — Test module main/calibre_core/tests/test_historical_scenarios.py imports module)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/CALIBRE/contracts/__init__.py|main/calibre_core/contracts/__init__.py]] (`VERIFIED` — from calibre_core.contracts.catalogue import ...)
- **IMPORTS** <- [[Files/CALIBRE/tests/test_agents_and_contracts.py|main/calibre_core/tests/test_agents_and_contracts.py]] (`VERIFIED` — from calibre_core.contracts.catalogue import ...)
- **IMPORTS** <- [[Files/CALIBRE/tests/test_historical_scenarios.py|main/calibre_core/tests/test_historical_scenarios.py]] (`VERIFIED` — from calibre_core.contracts.catalogue import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
