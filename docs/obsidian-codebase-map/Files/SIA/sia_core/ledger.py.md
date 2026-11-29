---
file_id: F0682
path: main/sia_core_v3/sia_core/ledger.py
pre_move_path: sia_core_v3/sia_core/ledger.py
classification: MAIN
subsystem: SIA Core v3
category: Source
sha256: 818708285f3ba0b11152612c6226e42775d6c402f31d17f3c3817039d431f8ba
git_status: tracked
size_bytes: 8844
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/sia_core_v3/sia_core/ledger.py`

> **Summary:** Append-only evidence ledger with fail-closed admission.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0682` | VERIFIED |
| **Current Path** | `main/sia_core_v3/sia_core/ledger.py` | VERIFIED |
| **Pre-Move Path** | `sia_core_v3/sia_core/ledger.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/SIA Core]] (SIA Core v3) | VERIFIED |
| **Size** | 8,844 bytes | VERIFIED |
| **SHA-256** | `818708285f3ba0b11152612c6226e42775d6c402f31d17f3c3817039d431f8ba` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Authoritative stdlib Scoped Integrity Algebra kernel & formal verification suite

## Code Surface & Environment

- **Classes / Types:** `AtomRec`, `FactRec`, `GuardRec`, `Admission`, `Ledger`
- **Top-Level Functions / Exports:** None
- **External / Stdlib Packages:** `__future__`, `dataclasses`, `typing`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/SIA/sia_core/canon.py|main/sia_core_v3/sia_core/canon.py]] (`VERIFIED` — from sia_core.canon import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/model.py|main/sia_core_v3/sia_core/model.py]] (`VERIFIED` — from sia_core.model import ...)
- **VERIFIED_BY** -> [[Files/SIA/tests/test_sia_durability_and_hardening.py|main/sia_core_v3/tests/test_sia_durability_and_hardening.py]] (`VERIFIED` — Test module main/sia_core_v3/tests/test_sia_durability_and_hardening.py imports module)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/SIA/sia_core/engine.py|main/sia_core_v3/sia_core/engine.py]] (`VERIFIED` — from sia_core.ledger import ...)
- **IMPORTS** <- [[Files/SIA/sia_core/evaluator.py|main/sia_core_v3/sia_core/evaluator.py]] (`VERIFIED` — from sia_core.ledger import ...)
- **IMPORTS** <- [[Files/SIA/tests/test_sia_durability_and_hardening.py|main/sia_core_v3/tests/test_sia_durability_and_hardening.py]] (`VERIFIED` — from sia_core.ledger import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
