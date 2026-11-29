---
file_id: F0684
path: main/sia_core_v3/sia_core/timeclass.py
pre_move_path: sia_core_v3/sia_core/timeclass.py
classification: MAIN
subsystem: SIA Core v3
category: Source
sha256: 2616f3b75bc39979b26e32528308422649018851e127d5a2c084d54c31c2f7ba
git_status: tracked
size_bytes: 3463
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/sia_core_v3/sia_core/timeclass.py`

> **Summary:** Typed time (CAL-DOC-007 §2.2) with reference-gated conversions.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0684` | VERIFIED |
| **Current Path** | `main/sia_core_v3/sia_core/timeclass.py` | VERIFIED |
| **Pre-Move Path** | `sia_core_v3/sia_core/timeclass.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/SIA Core]] (SIA Core v3) | VERIFIED |
| **Size** | 3,463 bytes | VERIFIED |
| **SHA-256** | `2616f3b75bc39979b26e32528308422649018851e127d5a2c084d54c31c2f7ba` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Authoritative stdlib Scoped Integrity Algebra kernel & formal verification suite

## Code Surface & Environment

- **Classes / Types:** `TimeClass`, `TypedTime`, `Resolution`
- **Top-Level Functions / Exports:** `conversion_path`, `resolve_time`
- **External / Stdlib Packages:** `__future__`, `dataclasses`, `enum`, `typing`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/SIA/sia_core/algebra.py|main/sia_core_v3/sia_core/algebra.py]] (`VERIFIED` — from sia_core.algebra import ...)
- **VERIFIED_BY** -> [[Files/SIA/tests/test_core.py|main/sia_core_v3/tests/test_core.py]] (`VERIFIED` — Test module main/sia_core_v3/tests/test_core.py imports module)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/SIA/sia_core/__init__.py|main/sia_core_v3/sia_core/__init__.py]] (`VERIFIED` — from sia_core.timeclass import ...)
- **IMPORTS** <- [[Files/SIA/sia_core/contract.py|main/sia_core_v3/sia_core/contract.py]] (`VERIFIED` — from sia_core.timeclass import ...)
- **IMPORTS** <- [[Files/SIA/sia_core/evaluator.py|main/sia_core_v3/sia_core/evaluator.py]] (`VERIFIED` — from sia_core.timeclass import ...)
- **IMPORTS** <- [[Files/SIA/sia_core/model.py|main/sia_core_v3/sia_core/model.py]] (`VERIFIED` — from sia_core.timeclass import ...)
- **IMPORTS** <- [[Files/SIA/tests/test_core.py|main/sia_core_v3/tests/test_core.py]] (`VERIFIED` — from sia_core.timeclass import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
