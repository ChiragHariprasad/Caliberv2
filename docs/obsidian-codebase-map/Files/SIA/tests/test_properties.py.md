---
file_id: F0693
path: main/sia_core_v3/tests/test_properties.py
pre_move_path: sia_core_v3/tests/test_properties.py
classification: MAIN
subsystem: SIA Core v3
category: Test
sha256: ec6ea8304435969cea606d65d183e0a6cc84d696fce4151133d3ed3d2b71692d
git_status: tracked
size_bytes: 10557
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/test
---

# `main/sia_core_v3/tests/test_properties.py`

> **Summary:** Property / adversarial tests for the claims the SIA design makes (Phase 4 of the roadmap).

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0693` | VERIFIED |
| **Current Path** | `main/sia_core_v3/tests/test_properties.py` | VERIFIED |
| **Pre-Move Path** | `sia_core_v3/tests/test_properties.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/SIA Core]] (SIA Core v3) | VERIFIED |
| **Size** | 10,557 bytes | VERIFIED |
| **SHA-256** | `ec6ea8304435969cea606d65d183e0a6cc84d696fce4151133d3ed3d2b71692d` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Authoritative stdlib Scoped Integrity Algebra kernel & formal verification suite

## Code Surface & Environment

- **Classes / Types:** `TestDeterminism`, `TestFailClosed`, `TestEnvelopeSoundness`, `TestEndToEndChainAcrossManyDecisions`
- **Top-Level Functions / Exports:** `_admit_item`, `build`
- **External / Stdlib Packages:** `__future__`, `pathlib`, `pytest`, `random`, `sys`, `typing`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/SIA/sia_core/__init__.py|main/sia_core_v3/sia_core/__init__.py]] (`VERIFIED` — from sia_core import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/contract.py|main/sia_core_v3/sia_core/contract.py]] (`VERIFIED` — from sia_core.contract import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/model.py|main/sia_core_v3/sia_core/model.py]] (`VERIFIED` — from sia_core.model import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/verdict.py|main/sia_core_v3/sia_core/verdict.py]] (`VERIFIED` — from sia_core.verdict import ...)
- **IMPORTS** -> [[Files/SIA/tests/helpers.py|main/sia_core_v3/tests/helpers.py]] (`VERIFIED` — from sia_core_v3.tests.helpers import ...)

## Incoming Dependents & Callers

- **VERIFIED_BY** <- [[Files/SIA/sia_core/__init__.py|main/sia_core_v3/sia_core/__init__.py]] (`VERIFIED` — Test module main/sia_core_v3/tests/test_properties.py imports module)
- **VERIFIED_BY** <- [[Files/SIA/sia_core/contract.py|main/sia_core_v3/sia_core/contract.py]] (`VERIFIED` — Test module main/sia_core_v3/tests/test_properties.py imports module)
- **VERIFIED_BY** <- [[Files/SIA/sia_core/model.py|main/sia_core_v3/sia_core/model.py]] (`VERIFIED` — Test module main/sia_core_v3/tests/test_properties.py imports module)
- **VERIFIED_BY** <- [[Files/SIA/sia_core/verdict.py|main/sia_core_v3/sia_core/verdict.py]] (`VERIFIED` — Test module main/sia_core_v3/tests/test_properties.py imports module)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
