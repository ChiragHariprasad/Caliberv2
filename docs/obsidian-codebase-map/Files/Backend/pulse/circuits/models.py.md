---
file_id: F0038
path: main/backend/pulse/circuits/models.py
pre_move_path: backend/pulse/circuits/models.py
classification: MAIN
subsystem: Circuits & Geometry
category: Source
sha256: e6f1f3dd74da7bf6f346aaec594e7fa2314f8cdae294810fde26a5bcfcf54c61
git_status: tracked
size_bytes: 2302
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/backend/pulse/circuits/models.py`

> **Summary:** Active backend application, package config, tests, or contract ledger

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0038` | VERIFIED |
| **Current Path** | `main/backend/pulse/circuits/models.py` | VERIFIED |
| **Pre-Move Path** | `backend/pulse/circuits/models.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Circuits & Track Geometry]] (Circuits & Geometry) | VERIFIED |
| **Size** | 2,302 bytes | VERIFIED |
| **SHA-256** | `e6f1f3dd74da7bf6f346aaec594e7fa2314f8cdae294810fde26a5bcfcf54c61` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active backend application, package config, tests, or contract ledger

## Code Surface & Environment

- **Classes / Types:** `PositionMode`, `Corner`, `DRSZone`, `PitLaneGeometry`, `SectorBoundary`, `CircuitGeometry`
- **Top-Level Functions / Exports:** None
- **External / Stdlib Packages:** `__future__`, `enum`, `pydantic`, `typing`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **VERIFIED_BY** -> [[Files/Backend/tests/test_circuits_and_operations.py|main/backend/tests/test_circuits_and_operations.py]] (`VERIFIED` — Test module main/backend/tests/test_circuits_and_operations.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_phase3_contracts_and_integration.py|main/backend/tests/test_phase3_contracts_and_integration.py]] (`VERIFIED` — Test module main/backend/tests/test_phase3_contracts_and_integration.py imports module)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/Backend/pulse/circuits/__init__.py|main/backend/pulse/circuits/__init__.py]] (`VERIFIED` — from pulse.circuits.models import ...)
- **IMPORTS** <- [[Files/Backend/pulse/circuits/catalogue.py|main/backend/pulse/circuits/catalogue.py]] (`VERIFIED` — from pulse.circuits.models import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_circuits_and_operations.py|main/backend/tests/test_circuits_and_operations.py]] (`VERIFIED` — from pulse.circuits.models import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_phase3_contracts_and_integration.py|main/backend/tests/test_phase3_contracts_and_integration.py]] (`VERIFIED` — from pulse.circuits.models import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
