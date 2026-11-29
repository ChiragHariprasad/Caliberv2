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

- Active runtime Decision Evidence Contract (DEC) catalogue (5 Python specs)

## Purpose, Contracts & Policy Caveats

- Defines the `5` active SIA contracts parsed at runtime (`lap_time`, `pit_speed`, `sector_time`, `driver_position`, `weather_observation`), replacing any legacy YAML expectations.
- **Important Details:** Only `pit_speed` (`SECTOR`) enables `MANDATORY` `min_source_depth=1` corroboration (`timing_speed`, `vehicle_speed`), `resilience_requirement=1`, and Pattern P3 guard bands (`[0.0, 80.5]`, `uncertainty=0.15`); the other `4` contracts run with `INFORMATIONAL` corroboration and `resilience_requirement=0`.
- **Related Diagrams:** [[Canvas/SIA Verification Architecture.canvas]] · [[Canvas/Multi-Agent Architecture.canvas]]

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
