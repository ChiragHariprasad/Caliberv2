---
file_id: F0084
path: main/backend/tests/test_acquisition_provenance.py
pre_move_path: backend/tests/test_acquisition_provenance.py
classification: MAIN
subsystem: Verification & Testing
category: Test
sha256: 581e5dac92ea6cafa711b4dbabf27ae98982c1af12120418461f99a2c1e14429
git_status: tracked
size_bytes: 2241
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/test
---

# `main/backend/tests/test_acquisition_provenance.py`

> **Summary:** Verification of conservative provenance metadata and declared dependencies.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0084` | VERIFIED |
| **Current Path** | `main/backend/tests/test_acquisition_provenance.py` | VERIFIED |
| **Pre-Move Path** | `backend/tests/test_acquisition_provenance.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Verification & Testing]] (Verification & Testing) | VERIFIED |
| **Size** | 2,241 bytes | VERIFIED |
| **SHA-256** | `581e5dac92ea6cafa711b4dbabf27ae98982c1af12120418461f99a2c1e14429` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active backend application, package config, tests, or contract ledger

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `test_confluent_kafka_dependency_declared_in_pyproject`, `test_confluent_kafka_dependency_declared_in_requirements`, `test_historical_acquisition_declares_lab_regime`, `test_silverstone_capture_manifest_declares_lab_regime`
- **External / Stdlib Packages:** `__future__`, `json`, `pathlib`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **AUDITS_SCRIPT** -> [[Files/Scripts/acquire_historical_race.py|main/scripts/acquire_historical_race.py]] (`VERIFIED` — Path reference matching acquire_historical_race\.py)

## Incoming Dependents & Callers

- **VERIFIED_BY** <- [[Files/Scripts/acquire_historical_race.py|main/scripts/acquire_historical_race.py]] (`VERIFIED` — Test module main/backend/tests/test_acquisition_provenance.py imports module)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
