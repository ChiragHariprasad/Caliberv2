---
file_id: F0093
path: main/backend/tests/test_integrity.py
pre_move_path: backend/tests/test_integrity.py
classification: MAIN
subsystem: Verification & Testing
category: Test
sha256: 189d7d4f2c904cfc34e66a693d8fdb56a5566cc65d2f2b03fcf6ef1b97d68624
git_status: tracked
size_bytes: 10917
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/test
---

# `main/backend/tests/test_integrity.py`

> **Summary:** Tests for SIA Core v3 Integration into PULSE as Agent 6 (IntegrityAgent).

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0093` | VERIFIED |
| **Current Path** | `main/backend/tests/test_integrity.py` | VERIFIED |
| **Pre-Move Path** | `backend/tests/test_integrity.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Verification & Testing]] (Verification & Testing) | VERIFIED |
| **Size** | 10,917 bytes | VERIFIED |
| **SHA-256** | `189d7d4f2c904cfc34e66a693d8fdb56a5566cc65d2f2b03fcf6ef1b97d68624` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active backend application, package config, tests, or contract ledger

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `make_test_envelope`, `test_contracts_loading_and_validation`, `test_bridge_extract_scope`, `test_bridge_envelope_to_atom`, `test_bridge_quality_to_grade`, `test_integrity_agent_initialization`, `test_integrity_agent_on_event_e2e`, `test_api_integrity_summary`, `test_api_integrity_contracts`, `test_api_integrity_ledger`, `test_api_integrity_verify`, `test_api_integrity_decisions_and_verdicts`, `test_statestore_integrity_sse`
- **External / Stdlib Packages:** `__future__`, `datetime`, `fastapi`, `pytest`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/contracts.py|main/backend/pulse/contracts.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** -> [[Files/Backend/pulse/integrity/agent.py|main/backend/pulse/integrity/agent.py]] (`VERIFIED` — from pulse.integrity.agent import ...)
- **IMPORTS** -> [[Files/Backend/pulse/integrity/bridge.py|main/backend/pulse/integrity/bridge.py]] (`VERIFIED` — from pulse.integrity.bridge import ...)
- **IMPORTS** -> [[Files/Backend/pulse/integrity/contracts.py|main/backend/pulse/integrity/contracts.py]] (`VERIFIED` — from pulse.integrity.contracts import ...)
- **IMPORTS** -> [[Files/Backend/pulse/main.py|main/backend/pulse/main.py]] (`VERIFIED` — from pulse.main import ...)
- **IMPORTS** -> [[Files/Backend/pulse/state/store.py|main/backend/pulse/state/store.py]] (`VERIFIED` — from pulse.state.store import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/__init__.py|main/sia_core_v3/sia_core/__init__.py]] (`VERIFIED` — from sia_core import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/contract.py|main/sia_core_v3/sia_core/contract.py]] (`VERIFIED` — from sia_core.contract import ...)

## Incoming Dependents & Callers

- **VERIFIED_BY** <- [[Files/Backend/pulse/contracts.py|main/backend/pulse/contracts.py]] (`VERIFIED` — Test module main/backend/tests/test_integrity.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/integrity/agent.py|main/backend/pulse/integrity/agent.py]] (`VERIFIED` — Test module main/backend/tests/test_integrity.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/integrity/bridge.py|main/backend/pulse/integrity/bridge.py]] (`VERIFIED` — Test module main/backend/tests/test_integrity.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/integrity/contracts.py|main/backend/pulse/integrity/contracts.py]] (`VERIFIED` — Test module main/backend/tests/test_integrity.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/main.py|main/backend/pulse/main.py]] (`VERIFIED` — Test module main/backend/tests/test_integrity.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/state/store.py|main/backend/pulse/state/store.py]] (`VERIFIED` — Test module main/backend/tests/test_integrity.py imports module)
- **VERIFIED_BY** <- [[Files/SIA/sia_core/__init__.py|main/sia_core_v3/sia_core/__init__.py]] (`VERIFIED` — Test module main/backend/tests/test_integrity.py imports module)
- **VERIFIED_BY** <- [[Files/SIA/sia_core/contract.py|main/sia_core_v3/sia_core/contract.py]] (`VERIFIED` — Test module main/backend/tests/test_integrity.py imports module)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
