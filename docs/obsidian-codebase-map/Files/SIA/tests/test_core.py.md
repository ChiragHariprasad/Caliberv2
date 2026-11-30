---
file_id: F0690
path: main/sia_core_v3/tests/test_core.py
pre_move_path: sia_core_v3/tests/test_core.py
classification: MAIN
subsystem: SIA Core v3
category: Test
sha256: 46a1404876efaf45e219946caaf36dda09deef5bf14ce04ce9fa4449f8a8ab0c
git_status: tracked
size_bytes: 34550
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/test
---

# `main/sia_core_v3/tests/test_core.py`

> **Summary:** Unit + scenario tests. Each scenario maps to a failure class from the review of the old engine.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0690` | VERIFIED |
| **Current Path** | `main/sia_core_v3/tests/test_core.py` | VERIFIED |
| **Pre-Move Path** | `sia_core_v3/tests/test_core.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/SIA Core]] (SIA Core v3) | VERIFIED |
| **Size** | 34,550 bytes | VERIFIED |
| **SHA-256** | `46a1404876efaf45e219946caaf36dda09deef5bf14ce04ce9fa4449f8a8ab0c` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Authoritative stdlib Scoped Integrity Algebra kernel & formal verification suite

## Code Surface & Environment

- **Classes / Types:** `TestCanon`, `TestAlgebra`, `TestTypedTime`, `TestContractValidation`, `TestLedger`, `TestScenarioHealthyAndSilent`, `TestScenarioStaleAndStationaryWatermark`, `TestScenarioTypedTimeAndReferences`, `TestScenarioCorroborationAndCommonCause`, `TestScenarioConflictDiagnosis`, `TestScenarioMonacoAndSystemicFaults`, `TestScenarioIntervalConstraint`, `TestScenarioLocalityGuardsAndBounds`, `TestScenarioFinalityAndAudit`
- **Top-Level Functions / Exports:** `codes`
- **External / Stdlib Packages:** `__future__`, `copy`, `dataclasses`, `pathlib`, `pytest`, `sys`, `yaml`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/SIA/sia_core/__init__.py|main/sia_core_v3/sia_core/__init__.py]] (`VERIFIED` — from sia_core import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/algebra.py|main/sia_core_v3/sia_core/algebra.py]] (`VERIFIED` — from sia_core.algebra import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/timeclass.py|main/sia_core_v3/sia_core/timeclass.py]] (`VERIFIED` — from sia_core.timeclass import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/verdict.py|main/sia_core_v3/sia_core/verdict.py]] (`VERIFIED` — from sia_core.verdict import ...)
- **IMPORTS** -> [[Files/SIA/tests/helpers.py|main/sia_core_v3/tests/helpers.py]] (`VERIFIED` — from sia_core_v3.tests.helpers import ...)

## Incoming Dependents & Callers

- **VERIFIED_BY** <- [[Files/SIA/sia_core/__init__.py|main/sia_core_v3/sia_core/__init__.py]] (`VERIFIED` — Test module main/sia_core_v3/tests/test_core.py imports module)
- **VERIFIED_BY** <- [[Files/SIA/sia_core/algebra.py|main/sia_core_v3/sia_core/algebra.py]] (`VERIFIED` — Test module main/sia_core_v3/tests/test_core.py imports module)
- **VERIFIED_BY** <- [[Files/SIA/sia_core/timeclass.py|main/sia_core_v3/sia_core/timeclass.py]] (`VERIFIED` — Test module main/sia_core_v3/tests/test_core.py imports module)
- **VERIFIED_BY** <- [[Files/SIA/sia_core/verdict.py|main/sia_core_v3/sia_core/verdict.py]] (`VERIFIED` — Test module main/sia_core_v3/tests/test_core.py imports module)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
