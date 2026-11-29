---
file_id: F0089
path: main/backend/tests/test_circuits_and_operations.py
pre_move_path: backend/tests/test_circuits_and_operations.py
classification: MAIN
subsystem: Verification & Testing
category: Test
sha256: 8105c7d3e1827a72a002affa920d5de8d9578fedefbe51f2d2c977ab5ccd4024
git_status: tracked
size_bytes: 8479
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/test
---

# `main/backend/tests/test_circuits_and_operations.py`

> **Summary:** Active backend application, package config, tests, or contract ledger

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0089` | VERIFIED |
| **Current Path** | `main/backend/tests/test_circuits_and_operations.py` | VERIFIED |
| **Pre-Move Path** | `backend/tests/test_circuits_and_operations.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Verification & Testing]] (Verification & Testing) | VERIFIED |
| **Size** | 8,479 bytes | VERIFIED |
| **SHA-256** | `8105c7d3e1827a72a002affa920d5de8d9578fedefbe51f2d2c977ab5ccd4024` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active backend application, package config, tests, or contract ledger

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `reset_simulation_state`, `test_circuits_catalogue_catalogue_and_provenance`, `test_circuit_interpolation_and_coordinates`, `test_api_circuits_endpoints`, `test_api_full_grid_drivers`, `test_api_driver_telemetry`, `test_api_race_control_notices`, `test_api_pipeline_status`
- **External / Stdlib Packages:** `datetime`, `fastapi`, `pytest`, `typing`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/circuits/__init__.py|main/backend/pulse/circuits/__init__.py]] (`VERIFIED` — from pulse.circuits import ...)
- **IMPORTS** -> [[Files/Backend/pulse/circuits/models.py|main/backend/pulse/circuits/models.py]] (`VERIFIED` — from pulse.circuits.models import ...)
- **IMPORTS** -> [[Files/Backend/pulse/contracts.py|main/backend/pulse/contracts.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** -> [[Files/Backend/pulse/main.py|main/backend/pulse/main.py]] (`VERIFIED` — from pulse.main import ...)
- **IMPORTS** -> [[Files/Backend/pulse/state/store.py|main/backend/pulse/state/store.py]] (`VERIFIED` — from pulse.state.store import ...)

## Incoming Dependents & Callers

- **VERIFIED_BY** <- [[Files/Backend/pulse/circuits/__init__.py|main/backend/pulse/circuits/__init__.py]] (`VERIFIED` — Test module main/backend/tests/test_circuits_and_operations.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/circuits/models.py|main/backend/pulse/circuits/models.py]] (`VERIFIED` — Test module main/backend/tests/test_circuits_and_operations.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/contracts.py|main/backend/pulse/contracts.py]] (`VERIFIED` — Test module main/backend/tests/test_circuits_and_operations.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/main.py|main/backend/pulse/main.py]] (`VERIFIED` — Test module main/backend/tests/test_circuits_and_operations.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/state/store.py|main/backend/pulse/state/store.py]] (`VERIFIED` — Test module main/backend/tests/test_circuits_and_operations.py imports module)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
