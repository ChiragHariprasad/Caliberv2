---
file_id: F0680
path: main/sia_core_v3/sia_core/engine.py
pre_move_path: sia_core_v3/sia_core/engine.py
classification: MAIN
subsystem: SIA Core v3
category: Source
sha256: 3250ce0024bd5d4bc301bb84024d7c8ace3f9582142ebddfca69f1a672e9815d
git_status: tracked
size_bytes: 22068
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/sia_core_v3/sia_core/engine.py`

> **Summary:** IntegrityEngine: stateful facade over the pure evaluator.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0680` | VERIFIED |
| **Current Path** | `main/sia_core_v3/sia_core/engine.py` | VERIFIED |
| **Pre-Move Path** | `sia_core_v3/sia_core/engine.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/SIA Core]] (SIA Core v3) | VERIFIED |
| **Size** | 22,068 bytes | VERIFIED |
| **SHA-256** | `3250ce0024bd5d4bc301bb84024d7c8ace3f9582142ebddfca69f1a672e9815d` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Authoritative stdlib Scoped Integrity Algebra kernel & formal verification suite

## Architectural Role & Verified Behaviour

`engine.py` implements the stateful `SIAEngine` runtime that evaluates facts, atoms, guards, and temporal constraints into bitemporal assessments and verdicts (`449` lines).

- **Phase K Verification Note (`ScopeClass` & Non-SESSION Reference Facts):** Contrary to older historical audit notes (`reports/phase_k_independent_audit/`), `ScopeClass` IS imported at `engine.py:19`. However, `_has_open_target_for_fact()` (`lines 180-194`) still admits non-`SESSION` reference facts whenever any open instance exists without verifying `scope_in`/`scope_covers` containment against the matching target instance.
- **Lifecycle & Pre-Admission Quarantine:** Supports deterministic `export_state()` / `restore_state()` snapshots for checkpoint recovery and routes malformed or un-admissible observation atoms into `sia_quarantine` before state mutation.
- **Links:** [[Subsystems/SIA Core]], [[Files/SIA/sia_core/evaluator.py]], [[Files/SIA/sia_core/wal.py]], [[Files/Backend/pulse/integrity/bridge.py]]

## Code Surface & Environment

- **Classes / Types:** `ContractRejected`, `IntegrityEngine`
- **Top-Level Functions / Exports:** `_hash`, `_reason`
- **External / Stdlib Packages:** `__future__`, `dataclasses`, `pickle`, `typing`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/SIA/sia_core/algebra.py|main/sia_core_v3/sia_core/algebra.py]] (`VERIFIED` — from sia_core.algebra import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/canon.py|main/sia_core_v3/sia_core/canon.py]] (`VERIFIED` — from sia_core.canon import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/contract.py|main/sia_core_v3/sia_core/contract.py]] (`VERIFIED` — from sia_core.contract import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/evaluator.py|main/sia_core_v3/sia_core/evaluator.py]] (`VERIFIED` — from sia_core.evaluator import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/ledger.py|main/sia_core_v3/sia_core/ledger.py]] (`VERIFIED` — from sia_core.ledger import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/model.py|main/sia_core_v3/sia_core/model.py]] (`VERIFIED` — from sia_core.model import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/verdict.py|main/sia_core_v3/sia_core/verdict.py]] (`VERIFIED` — from sia_core.verdict import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/wal.py|main/sia_core_v3/sia_core/wal.py]] (`VERIFIED` — from sia_core.wal import ...)
- **VERIFIED_BY** -> [[Files/CALIBRE/tests/test_agents_and_contracts.py|main/calibre_core/tests/test_agents_and_contracts.py]] (`VERIFIED` — Test module main/calibre_core/tests/test_agents_and_contracts.py imports module)
- **VERIFIED_BY** -> [[Files/CALIBRE/tests/test_historical_scenarios.py|main/calibre_core/tests/test_historical_scenarios.py]] (`VERIFIED` — Test module main/calibre_core/tests/test_historical_scenarios.py imports module)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/CALIBRE/admission.py|main/calibre_core/admission.py]] (`VERIFIED` — from sia_core.engine import ...)
- **IMPORTS** <- [[Files/CALIBRE/tests/test_agents_and_contracts.py|main/calibre_core/tests/test_agents_and_contracts.py]] (`VERIFIED` — from sia_core.engine import ...)
- **IMPORTS** <- [[Files/CALIBRE/tests/test_historical_scenarios.py|main/calibre_core/tests/test_historical_scenarios.py]] (`VERIFIED` — from sia_core.engine import ...)
- **IMPORTS** <- [[Files/SIA/sia_core/__init__.py|main/sia_core_v3/sia_core/__init__.py]] (`VERIFIED` — from sia_core.engine import ...)
- **IMPORTS** <- [[Files/SIA/sia_core/wal.py|main/sia_core_v3/sia_core/wal.py]] (`VERIFIED` — from sia_core.engine import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
