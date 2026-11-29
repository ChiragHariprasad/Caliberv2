---
file_id: F0694
path: main/sia_core_v3/tests/test_sia_domain_independence.py
pre_move_path: sia_core_v3/tests/test_sia_domain_independence.py
classification: MAIN
subsystem: SIA Core v3
category: Test
sha256: 1384a98e22be95412b2179efce3e46000c5aa9e71c68521ce7182594439dc05f
git_status: tracked
size_bytes: 5176
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/test
---

# `main/sia_core_v3/tests/test_sia_domain_independence.py`

> **Summary:** Domain-independent SIA Core v3 verification (Phase 2.6).

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0694` | VERIFIED |
| **Current Path** | `main/sia_core_v3/tests/test_sia_domain_independence.py` | VERIFIED |
| **Pre-Move Path** | `sia_core_v3/tests/test_sia_domain_independence.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/SIA Core]] (SIA Core v3) | VERIFIED |
| **Size** | 5,176 bytes | VERIFIED |
| **SHA-256** | `1384a98e22be95412b2179efce3e46000c5aa9e71c68521ce7182594439dc05f` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Authoritative stdlib Scoped Integrity Algebra kernel & formal verification suite

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `_icu_spo2_contract`, `test_sia_domain_independence_clinical_icu_telemetry`
- **External / Stdlib Packages:** `__future__`, `pathlib`, `sys`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/SIA/sia_core/__init__.py|main/sia_core_v3/sia_core/__init__.py]] (`VERIFIED` — from sia_core import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/evaluator.py|main/sia_core_v3/sia_core/evaluator.py]] (`VERIFIED` — from sia_core.evaluator import ...)

## Incoming Dependents & Callers

- **VERIFIED_BY** <- [[Files/SIA/sia_core/__init__.py|main/sia_core_v3/sia_core/__init__.py]] (`VERIFIED` — Test module main/sia_core_v3/tests/test_sia_domain_independence.py imports module)
- **VERIFIED_BY** <- [[Files/SIA/sia_core/evaluator.py|main/sia_core_v3/sia_core/evaluator.py]] (`VERIFIED` — Test module main/sia_core_v3/tests/test_sia_domain_independence.py imports module)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
