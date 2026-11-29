---
file_id: F0086
path: main/backend/tests/test_api.py
pre_move_path: backend/tests/test_api.py
classification: MAIN
subsystem: Verification & Testing
category: Test
sha256: 925783d862865712492cb054ec3db0b1932276019a7871a697c55df535a7d9d2
git_status: tracked
size_bytes: 5800
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/test
---

# `main/backend/tests/test_api.py`

> **Summary:** Active backend application, package config, tests, or contract ledger

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0086` | VERIFIED |
| **Current Path** | `main/backend/tests/test_api.py` | VERIFIED |
| **Pre-Move Path** | `backend/tests/test_api.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Verification & Testing]] (Verification & Testing) | VERIFIED |
| **Size** | 5,800 bytes | VERIFIED |
| **SHA-256** | `925783d862865712492cb054ec3db0b1932276019a7871a697c55df535a7d9d2` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active backend application, package config, tests, or contract ledger

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `test_api_root`, `test_api_health`, `test_api_session`, `test_api_drivers`, `test_api_timeline`, `test_api_assessments`, `test_api_strategy`, `test_api_track`, `test_api_operations`, `test_api_snapshot`, `test_api_replay_controls`, `test_api_findings_and_agents_transparency`, `test_api_security_cors_and_optional_control_key`
- **External / Stdlib Packages:** `fastapi`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/config.py|main/backend/pulse/config.py]] (`VERIFIED` — import pulse.config)
- **IMPORTS** -> [[Files/Backend/pulse/main.py|main/backend/pulse/main.py]] (`VERIFIED` — from pulse.main import ...)

## Incoming Dependents & Callers

- **VERIFIED_BY** <- [[Files/Backend/pulse/config.py|main/backend/pulse/config.py]] (`VERIFIED` — Test module main/backend/tests/test_api.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/main.py|main/backend/pulse/main.py]] (`VERIFIED` — Test module main/backend/tests/test_api.py imports module)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
