---
file_id: F0024
path: main/backend/pulse/circuits/__init__.py
pre_move_path: backend/pulse/circuits/__init__.py
classification: MAIN
subsystem: Circuits & Geometry
category: Source
sha256: 8088b2c96e84bffb491e0d11e823ed75c97a8e7a03011aa60bd82328ec0d444f
git_status: tracked
size_bytes: 567
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/backend/pulse/circuits/__init__.py`

> **Summary:** Active backend application, package config, tests, or contract ledger

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0024` | VERIFIED |
| **Current Path** | `main/backend/pulse/circuits/__init__.py` | VERIFIED |
| **Pre-Move Path** | `backend/pulse/circuits/__init__.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Circuits & Track Geometry]] (Circuits & Geometry) | VERIFIED |
| **Size** | 567 bytes | VERIFIED |
| **SHA-256** | `8088b2c96e84bffb491e0d11e823ed75c97a8e7a03011aa60bd82328ec0d444f` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active backend application, package config, tests, or contract ledger

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** None
- **External / Stdlib Packages:** None
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/circuits/catalogue.py|main/backend/pulse/circuits/catalogue.py]] (`VERIFIED` — from pulse.circuits.catalogue import ...)
- **IMPORTS** -> [[Files/Backend/pulse/circuits/models.py|main/backend/pulse/circuits/models.py]] (`VERIFIED` — from pulse.circuits.models import ...)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_circuits_and_operations.py|main/backend/tests/test_circuits_and_operations.py]] (`VERIFIED` — Test module main/backend/tests/test_circuits_and_operations.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_phase3_contracts_and_integration.py|main/backend/tests/test_phase3_contracts_and_integration.py]] (`VERIFIED` — Test module main/backend/tests/test_phase3_contracts_and_integration.py imports module)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/Backend/pulse/api/router.py|main/backend/pulse/api/router.py]] (`VERIFIED` — from pulse.circuits import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_circuits_and_operations.py|main/backend/tests/test_circuits_and_operations.py]] (`VERIFIED` — from pulse.circuits import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_phase3_contracts_and_integration.py|main/backend/tests/test_phase3_contracts_and_integration.py]] (`VERIFIED` — from pulse.circuits import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
