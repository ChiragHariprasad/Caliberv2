---
file_id: F0097
path: main/backend/tests/test_phase10_audit_regressions.py
pre_move_path: backend/tests/test_phase10_audit_regressions.py
classification: MAIN
subsystem: Verification & Testing
category: Test
sha256: dd9efe13209a058ed2fcb71ebeee38684b25626cc9fa5b8c523e2bc274ac12e3
git_status: tracked
size_bytes: 5035
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/test
---

# `main/backend/tests/test_phase10_audit_regressions.py`

> **Summary:** Phase X Regression Tests for Confirmed Audit Defects.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0097` | VERIFIED |
| **Current Path** | `main/backend/tests/test_phase10_audit_regressions.py` | VERIFIED |
| **Pre-Move Path** | `backend/tests/test_phase10_audit_regressions.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Verification & Testing]] (Verification & Testing) | VERIFIED |
| **Size** | 5,035 bytes | VERIFIED |
| **SHA-256** | `dd9efe13209a058ed2fcb71ebeee38684b25626cc9fa5b8c523e2bc274ac12e3` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active backend application, package config, tests, or contract ledger

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `_make_envelope`, `test_statestore_deduplicates_event_ids_and_findings_without_double_sse`, `test_projector_ignores_stale_out_of_order_lap_completed`, `test_base_agent_uses_empirical_latency_percentiles`, `test_api_routes_deduplicated_and_validation_enforced`, `test_replay_controller_does_not_double_record_when_processor_wired`
- **External / Stdlib Packages:** `__future__`, `datetime`, `fastapi`, `pytest`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/agents/base.py|main/backend/pulse/agents/base.py]] (`VERIFIED` — from pulse.agents.base import ...)
- **IMPORTS** -> [[Files/Backend/pulse/contracts.py|main/backend/pulse/contracts.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** -> [[Files/Backend/pulse/main.py|main/backend/pulse/main.py]] (`VERIFIED` — from pulse.main import ...)
- **IMPORTS** -> [[Files/Backend/pulse/replay/controller.py|main/backend/pulse/replay/controller.py]] (`VERIFIED` — from pulse.replay.controller import ...)
- **IMPORTS** -> [[Files/Backend/pulse/state/store.py|main/backend/pulse/state/store.py]] (`VERIFIED` — from pulse.state.store import ...)

## Incoming Dependents & Callers

- **VERIFIED_BY** <- [[Files/Backend/pulse/agents/base.py|main/backend/pulse/agents/base.py]] (`VERIFIED` — Test module main/backend/tests/test_phase10_audit_regressions.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/contracts.py|main/backend/pulse/contracts.py]] (`VERIFIED` — Test module main/backend/tests/test_phase10_audit_regressions.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/main.py|main/backend/pulse/main.py]] (`VERIFIED` — Test module main/backend/tests/test_phase10_audit_regressions.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/replay/controller.py|main/backend/pulse/replay/controller.py]] (`VERIFIED` — Test module main/backend/tests/test_phase10_audit_regressions.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/state/store.py|main/backend/pulse/state/store.py]] (`VERIFIED` — Test module main/backend/tests/test_phase10_audit_regressions.py imports module)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
