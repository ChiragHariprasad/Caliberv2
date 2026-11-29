---
file_id: F0109
path: main/backend/tests/test_simulator.py
pre_move_path: backend/tests/test_simulator.py
classification: MAIN
subsystem: Verification & Testing
category: Test
sha256: d11eb7b5cd8430198ea8d5abafa13e341caf9d4ac8b04b63466592459d1f1cbe
git_status: tracked
size_bytes: 1108
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/test
---

# `main/backend/tests/test_simulator.py`

> **Summary:** Active backend application, package config, tests, or contract ledger

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0109` | VERIFIED |
| **Current Path** | `main/backend/tests/test_simulator.py` | VERIFIED |
| **Pre-Move Path** | `backend/tests/test_simulator.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Verification & Testing]] (Verification & Testing) | VERIFIED |
| **Size** | 1,108 bytes | VERIFIED |
| **SHA-256** | `d11eb7b5cd8430198ea8d5abafa13e341caf9d4ac8b04b63466592459d1f1cbe` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active backend application, package config, tests, or contract ledger

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `test_build_vsc_scenario`, `test_scenario_runner_lifecycle`
- **External / Stdlib Packages:** None
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/contracts.py|main/backend/pulse/contracts.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** -> [[Files/Backend/pulse/simulator/runner.py|main/backend/pulse/simulator/runner.py]] (`VERIFIED` — from pulse.simulator.runner import ...)
- **IMPORTS** -> [[Files/Backend/pulse/simulator/scenarios.py|main/backend/pulse/simulator/scenarios.py]] (`VERIFIED` — from pulse.simulator.scenarios import ...)

## Incoming Dependents & Callers

- **VERIFIED_BY** <- [[Files/Backend/pulse/contracts.py|main/backend/pulse/contracts.py]] (`VERIFIED` — Test module main/backend/tests/test_simulator.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/simulator/runner.py|main/backend/pulse/simulator/runner.py]] (`VERIFIED` — Test module main/backend/tests/test_simulator.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/simulator/scenarios.py|main/backend/pulse/simulator/scenarios.py]] (`VERIFIED` — Test module main/backend/tests/test_simulator.py imports module)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
