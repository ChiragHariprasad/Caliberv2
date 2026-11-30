---
file_id: F0641
path: main/scripts/acquire_historical_race.py
pre_move_path: scripts/acquire_historical_race.py
classification: MAIN
subsystem: Operational Scripts
category: Script
sha256: 37f8089b12dce321338198957aa6abb0fcce42facfebbe0b871e11cf8a5da443
git_status: tracked
size_bytes: 28714
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/script
---

# `main/scripts/acquire_historical_race.py`

> **Summary:** Acquires and builds the immutable historical capture for 2023 British Grand Prix (Round 10, Silverstone).

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0641` | VERIFIED |
| **Current Path** | `main/scripts/acquire_historical_race.py` | VERIFIED |
| **Pre-Move Path** | `scripts/acquire_historical_race.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Verification & Testing]] (Operational Scripts) | VERIFIED |
| **Size** | 28,714 bytes | VERIFIED |
| **SHA-256** | `37f8089b12dce321338198957aa6abb0fcce42facfebbe0b871e11cf8a5da443` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active benchmark, acquisition, documentation guard, or validation script

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `fetch_json`, `parse_lap_time`, `compute_sha256`, `main`
- **External / Stdlib Packages:** `__future__`, `datetime`, `hashlib`, `json`, `logging`, `pathlib`, `typing`, `urllib`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/contracts.py|main/backend/pulse/contracts.py]] (`VERIFIED` — from pulse.contracts import ...)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_acquisition_provenance.py|main/backend/tests/test_acquisition_provenance.py]] (`VERIFIED` — Test module main/backend/tests/test_acquisition_provenance.py imports module)

## Incoming Dependents & Callers

- **AUDITS_SCRIPT** <- [[Files/Backend/tests/test_acquisition_provenance.py|main/backend/tests/test_acquisition_provenance.py]] (`VERIFIED` — Path reference matching acquire_historical_race\.py)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
