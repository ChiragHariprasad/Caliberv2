---
file_id: F0689
path: main/sia_core_v3/tests/helpers.py
pre_move_path: sia_core_v3/tests/helpers.py
classification: MAIN
subsystem: SIA Core v3
category: Test
sha256: 0981b713f19fd15d41439d716e8093438134d1c1117a1ee869968806b0b973f8
git_status: tracked
size_bytes: 5472
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/test
---

# `main/sia_core_v3/tests/helpers.py`

> **Summary:** Shared builders for SIA core tests and the scenario demo.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0689` | VERIFIED |
| **Current Path** | `main/sia_core_v3/tests/helpers.py` | VERIFIED |
| **Pre-Move Path** | `sia_core_v3/tests/helpers.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/SIA Core]] (SIA Core v3) | VERIFIED |
| **Size** | 5,472 bytes | VERIFIED |
| **SHA-256** | `0981b713f19fd15d41439d716e8093438134d1c1117a1ee869968806b0b973f8` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Authoritative stdlib Scoped Integrity Algebra kernel & formal verification suite

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `ts`, `registry`, `role`, `contract`, `engine`, `atom`, `lap_time_contract`, `pit_speed_contract`, `lap_consistency_contract`, `lap_start_fact`, `t0_fact`
- **External / Stdlib Packages:** `__future__`, `collections`, `typing`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/SIA/sia_core/__init__.py|main/sia_core_v3/sia_core/__init__.py]] (`VERIFIED` — from sia_core import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/model.py|main/sia_core_v3/sia_core/model.py]] (`VERIFIED` — from sia_core.model import ...)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/SIA/demo_scenarios.py|main/sia_core_v3/demo_scenarios.py]] (`VERIFIED` — from sia_core_v3.tests.helpers import ...)
- **IMPORTS** <- [[Files/SIA/tests/test_core.py|main/sia_core_v3/tests/test_core.py]] (`VERIFIED` — from sia_core_v3.tests.helpers import ...)
- **IMPORTS** <- [[Files/SIA/tests/test_properties.py|main/sia_core_v3/tests/test_properties.py]] (`VERIFIED` — from sia_core_v3.tests.helpers import ...)
- **VERIFIED_BY** <- [[Files/SIA/sia_core/__init__.py|main/sia_core_v3/sia_core/__init__.py]] (`VERIFIED` — Test module main/sia_core_v3/tests/helpers.py imports module)
- **VERIFIED_BY** <- [[Files/SIA/sia_core/model.py|main/sia_core_v3/sia_core/model.py]] (`VERIFIED` — Test module main/sia_core_v3/tests/helpers.py imports module)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
