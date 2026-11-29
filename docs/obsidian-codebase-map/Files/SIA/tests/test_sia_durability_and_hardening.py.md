---
file_id: F0695
path: main/sia_core_v3/tests/test_sia_durability_and_hardening.py
pre_move_path: sia_core_v3/tests/test_sia_durability_and_hardening.py
classification: MAIN
subsystem: SIA Core v3
category: Test
sha256: d8533e7d5b9f76942c30fe99de2198203eeddd85d0234e4397cef85dd06bac1b
git_status: tracked
size_bytes: 9228
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/test
---

# `main/sia_core_v3/tests/test_sia_durability_and_hardening.py`

> **Summary:** Formal verification of SIA Core v3 durability, schema consistency, finality quarantine, and clock determinism.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0695` | VERIFIED |
| **Current Path** | `main/sia_core_v3/tests/test_sia_durability_and_hardening.py` | VERIFIED |
| **Pre-Move Path** | `sia_core_v3/tests/test_sia_durability_and_hardening.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/SIA Core]] (SIA Core v3) | VERIFIED |
| **Size** | 9,228 bytes | VERIFIED |
| **SHA-256** | `d8533e7d5b9f76942c30fe99de2198203eeddd85d0234e4397cef85dd06bac1b` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Authoritative stdlib Scoped Integrity Algebra kernel & formal verification suite

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `_reg`, `_require_contract`, `test_void_decision_matches_standard_v3_assessment_schema`, `test_pre_admission_finality_quarantine_does_not_mutate_ledger`, `test_supersession_guards_against_cycles_and_cross_origin_hijack`, `test_sqlite_wal_durability_recovery_and_tamper_detection`, `test_historical_event_with_omitted_ingest_time_never_leaks_wall_clock`
- **External / Stdlib Packages:** `__future__`, `datetime`, `json`, `pathlib`, `pytest`, `sqlite3`, `sys`, `typing`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/contracts.py|main/backend/pulse/contracts.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** -> [[Files/Backend/pulse/integrity/agent.py|main/backend/pulse/integrity/agent.py]] (`VERIFIED` — from pulse.integrity.agent import ...)
- **IMPORTS** -> [[Files/Backend/pulse/integrity/contracts.py|main/backend/pulse/integrity/contracts.py]] (`VERIFIED` — from pulse.integrity.contracts import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/__init__.py|main/sia_core_v3/sia_core/__init__.py]] (`VERIFIED` — from sia_core import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/evaluator.py|main/sia_core_v3/sia_core/evaluator.py]] (`VERIFIED` — from sia_core.evaluator import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/ledger.py|main/sia_core_v3/sia_core/ledger.py]] (`VERIFIED` — from sia_core.ledger import ...)

## Incoming Dependents & Callers

- **VERIFIED_BY** <- [[Files/Backend/pulse/contracts.py|main/backend/pulse/contracts.py]] (`VERIFIED` — Test module main/sia_core_v3/tests/test_sia_durability_and_hardening.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/integrity/agent.py|main/backend/pulse/integrity/agent.py]] (`VERIFIED` — Test module main/sia_core_v3/tests/test_sia_durability_and_hardening.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/integrity/contracts.py|main/backend/pulse/integrity/contracts.py]] (`VERIFIED` — Test module main/sia_core_v3/tests/test_sia_durability_and_hardening.py imports module)
- **VERIFIED_BY** <- [[Files/SIA/sia_core/__init__.py|main/sia_core_v3/sia_core/__init__.py]] (`VERIFIED` — Test module main/sia_core_v3/tests/test_sia_durability_and_hardening.py imports module)
- **VERIFIED_BY** <- [[Files/SIA/sia_core/evaluator.py|main/sia_core_v3/sia_core/evaluator.py]] (`VERIFIED` — Test module main/sia_core_v3/tests/test_sia_durability_and_hardening.py imports module)
- **VERIFIED_BY** <- [[Files/SIA/sia_core/ledger.py|main/sia_core_v3/sia_core/ledger.py]] (`VERIFIED` — Test module main/sia_core_v3/tests/test_sia_durability_and_hardening.py imports module)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
