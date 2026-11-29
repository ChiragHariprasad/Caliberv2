---
file_id: F0107
path: main/backend/tests/test_phase_j_security.py
pre_move_path: backend/tests/test_phase_j_security.py
classification: MAIN
subsystem: Verification & Testing
category: Test
sha256: 34669dc1c35aaa044e996ee31f7e53819a729dd8de623d24fb9e6bc7dae2ec24
git_status: tracked
size_bytes: 9849
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/test
---

# `main/backend/tests/test_phase_j_security.py`

> **Summary:** Phase J Security Acceptance & Fail-Closed Configuration Tests.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0107` | VERIFIED |
| **Current Path** | `main/backend/tests/test_phase_j_security.py` | VERIFIED |
| **Pre-Move Path** | `backend/tests/test_phase_j_security.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Verification & Testing]] (Verification & Testing) | VERIFIED |
| **Size** | 9,849 bytes | VERIFIED |
| **SHA-256** | `34669dc1c35aaa044e996ee31f7e53819a729dd8de623d24fb9e6bc7dae2ec24` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active backend application, package config, tests, or contract ledger

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `_reset_settings_cache`, `_mem_env`, `test_security_posture_fail_closed_shared_demo_and_external`, `test_control_api_key_enforcement_all_mutations_and_runtime_fail_closed`, `test_cors_allowlist_session_isolation_and_sse_limits`
- **External / Stdlib Packages:** `__future__`, `fastapi`, `pytest`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/config.py|main/backend/pulse/config.py]] (`VERIFIED` — from pulse.config import ...)
- **IMPORTS** -> [[Files/Backend/pulse/main.py|main/backend/pulse/main.py]] (`VERIFIED` — from pulse.main import ...)
- **IMPORTS** -> [[Files/Backend/pulse/state/store.py|main/backend/pulse/state/store.py]] (`VERIFIED` — from pulse.state.store import ...)

## Incoming Dependents & Callers

- **VERIFIED_BY** <- [[Files/Backend/pulse/config.py|main/backend/pulse/config.py]] (`VERIFIED` — Test module main/backend/tests/test_phase_j_security.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/main.py|main/backend/pulse/main.py]] (`VERIFIED` — Test module main/backend/tests/test_phase_j_security.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/state/store.py|main/backend/pulse/state/store.py]] (`VERIFIED` — Test module main/backend/tests/test_phase_j_security.py imports module)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
