---
file_id: F0090
path: main/backend/tests/test_contracts.py
pre_move_path: backend/tests/test_contracts.py
classification: MAIN
subsystem: Verification & Testing
category: Test
sha256: b48c1bd2a060ab4e0bb73252a13ef80594f69647adaafaf93888c9ef9b9cb60f
git_status: tracked
size_bytes: 3453
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/test
---

# `main/backend/tests/test_contracts.py`

> **Summary:** Active backend application, package config, tests, or contract ledger

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0090` | VERIFIED |
| **Current Path** | `main/backend/tests/test_contracts.py` | VERIFIED |
| **Pre-Move Path** | `backend/tests/test_contracts.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Verification & Testing]] (Verification & Testing) | VERIFIED |
| **Size** | 3,453 bytes | VERIFIED |
| **SHA-256** | `b48c1bd2a060ab4e0bb73252a13ef80594f69647adaafaf93888c9ef9b9cb60f` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active backend application, package config, tests, or contract ledger

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `test_event_envelope_valid`, `test_timestamp_requires_timezone`, `test_finding_contract`, `test_assessment_contract_with_revisions`
- **External / Stdlib Packages:** `datetime`, `pydantic`, `pytest`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/contracts.py|main/backend/pulse/contracts.py]] (`VERIFIED` — from pulse.contracts import ...)

## Incoming Dependents & Callers

- **VERIFIED_BY** <- [[Files/Backend/pulse/contracts.py|main/backend/pulse/contracts.py]] (`VERIFIED` — Test module main/backend/tests/test_contracts.py imports module)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
