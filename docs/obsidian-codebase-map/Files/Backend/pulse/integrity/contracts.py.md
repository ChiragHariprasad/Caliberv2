---
file_id: F0044
path: main/backend/pulse/integrity/contracts.py
pre_move_path: backend/pulse/integrity/contracts.py
classification: MAIN
subsystem: Integrity Bridge
category: Source
sha256: 9afcf441e5c7442282a811e6c294518b16ce21a487fdfa2a25d55eb76fab4597
git_status: tracked
size_bytes: 13732
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/backend/pulse/integrity/contracts.py`

> **Summary:** Default F1 Decision Evidence Contracts for PULSE.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0044` | VERIFIED |
| **Current Path** | `main/backend/pulse/integrity/contracts.py` | VERIFIED |
| **Pre-Move Path** | `backend/pulse/integrity/contracts.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Integrity Bridge]] (Integrity Bridge) | VERIFIED |
| **Size** | 13,732 bytes | VERIFIED |
| **SHA-256** | `9afcf441e5c7442282a811e6c294518b16ce21a487fdfa2a25d55eb76fab4597` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active backend application, package config, tests, or contract ledger

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `_lap_time_contract`, `_pit_speed_contract`, `_sector_time_contract`, `_driver_position_contract`, `_weather_contract`, `get_default_contracts`, `load_contracts_for_session`, `get_contract_by_id`
- **External / Stdlib Packages:** `__future__`, `typing`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **VERIFIED_BY** -> [[Files/Backend/tests/test_integrity.py|main/backend/tests/test_integrity.py]] (`VERIFIED` — Test module main/backend/tests/test_integrity.py imports module)
- **VERIFIED_BY** -> [[Files/SIA/tests/test_sia_durability_and_hardening.py|main/sia_core_v3/tests/test_sia_durability_and_hardening.py]] (`VERIFIED` — Test module main/sia_core_v3/tests/test_sia_durability_and_hardening.py imports module)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/Backend/pulse/integrity/agent.py|main/backend/pulse/integrity/agent.py]] (`VERIFIED` — from pulse.integrity.contracts import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_integrity.py|main/backend/tests/test_integrity.py]] (`VERIFIED` — from pulse.integrity.contracts import ...)
- **IMPORTS** <- [[Files/SIA/tests/test_sia_durability_and_hardening.py|main/sia_core_v3/tests/test_sia_durability_and_hardening.py]] (`VERIFIED` — from pulse.integrity.contracts import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
