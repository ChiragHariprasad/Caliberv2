---
file_id: F0679
path: main/sia_core_v3/sia_core/contract.py
pre_move_path: sia_core_v3/sia_core/contract.py
classification: MAIN
subsystem: SIA Core v3
category: Source
sha256: 2b1b777ff94fbc4947cb8cb22df2a4abe1a73a3989181a96bd9cafeb3c0d6121
git_status: tracked
size_bytes: 17627
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/sia_core_v3/sia_core/contract.py`

> **Summary:** Decision Evidence Contracts (DEC): what evidence a decision needs, and how it is judged.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0679` | VERIFIED |
| **Current Path** | `main/sia_core_v3/sia_core/contract.py` | VERIFIED |
| **Pre-Move Path** | `sia_core_v3/sia_core/contract.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/SIA Core]] (SIA Core v3) | VERIFIED |
| **Size** | 17,627 bytes | VERIFIED |
| **SHA-256** | `2b1b777ff94fbc4947cb8cb22df2a4abe1a73a3989181a96bd9cafeb3c0d6121` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Authoritative stdlib Scoped Integrity Algebra kernel & formal verification suite

## Purpose & Contract Grammar

- Parses and validates Decision Evidence Contracts (`Contract`, `RoleSpec`, `ConstraintSpec`, `FaultModel`, formula AST `Leaf`/`Op`) enforcing admissible source origins, typed time classes, freshness/slot horizons, and feasibility of `MANDATORY` corroboration against `OriginRegistry`.
- **Related Diagrams:** [[Canvas/SIA Verification Architecture.canvas]] · [[Canvas/SIA Core v3 Dependency Graph.canvas]]

## Code Surface & Environment

- **Classes / Types:** `ContractError`, `AgreementSpec`, `FreshnessSpec`, `SlotSpec`, `CorroborationSpec`, `RoleSpec`, `ConstraintSpec`, `FaultModel`, `Leaf`, `Op`, `Contract`, `Validation`
- **Top-Level Functions / Exports:** `fold`, `roles_of`, `parse_formula`, `_dec`, `_dec`, `_dec`, `_as_op_str`, `_opt_us`, `parse_contract`, `load_contract_yaml`, `load_contract_file`, `_check_ops`, `validate_contract`
- **External / Stdlib Packages:** `__future__`, `dataclasses`, `decimal`, `json`, `pathlib`, `re`, `typing`, `yaml`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/SIA/sia_core/canon.py|main/sia_core_v3/sia_core/canon.py]] (`VERIFIED` — from sia_core.canon import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/model.py|main/sia_core_v3/sia_core/model.py]] (`VERIFIED` — from sia_core.model import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/timeclass.py|main/sia_core_v3/sia_core/timeclass.py]] (`VERIFIED` — from sia_core.timeclass import ...)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_integrity.py|main/backend/tests/test_integrity.py]] (`VERIFIED` — Test module main/backend/tests/test_integrity.py imports module)
- **VERIFIED_BY** -> [[Files/SIA/tests/test_properties.py|main/sia_core_v3/tests/test_properties.py]] (`VERIFIED` — Test module main/sia_core_v3/tests/test_properties.py imports module)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/Backend/tests/test_integrity.py|main/backend/tests/test_integrity.py]] (`VERIFIED` — from sia_core.contract import ...)
- **IMPORTS** <- [[Files/SIA/sia_core/__init__.py|main/sia_core_v3/sia_core/__init__.py]] (`VERIFIED` — from sia_core.contract import ...)
- **IMPORTS** <- [[Files/SIA/sia_core/engine.py|main/sia_core_v3/sia_core/engine.py]] (`VERIFIED` — from sia_core.contract import ...)
- **IMPORTS** <- [[Files/SIA/sia_core/evaluator.py|main/sia_core_v3/sia_core/evaluator.py]] (`VERIFIED` — from sia_core.contract import ...)
- **IMPORTS** <- [[Files/SIA/tests/test_properties.py|main/sia_core_v3/tests/test_properties.py]] (`VERIFIED` — from sia_core.contract import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
