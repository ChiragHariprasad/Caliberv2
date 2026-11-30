---
file_id: F0127
path: main/calibre_core/references.py
pre_move_path: calibre_core/references.py
classification: MAIN
subsystem: CALIBRE Core
category: Source
sha256: 926748e50465490040f4599f2e6d22ee4ae342ecc23ef5830a27c794f2d40a05
git_status: tracked
size_bytes: 2527
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/calibre_core/references.py`

> **Summary:** Effective-dated references for rule regimes, layouts, and calibrations.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0127` | VERIFIED |
| **Current Path** | `main/calibre_core/references.py` | VERIFIED |
| **Pre-Move Path** | `calibre_core/references.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/CALIBRE Core]] (CALIBRE Core) | VERIFIED |
| **Size** | 2,527 bytes | VERIFIED |
| **SHA-256** | `926748e50465490040f4599f2e6d22ee4ae342ecc23ef5830a27c794f2d40a05` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active durable provenance, archive verifier, circuit geometry & A1-A5 contracts

## Code Surface & Environment

- **Classes / Types:** `EffectiveReference`, `ReferenceRegistry`
- **Top-Level Functions / Exports:** `_utc`
- **External / Stdlib Packages:** `__future__`, `dataclasses`, `datetime`, `typing`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/CALIBRE/durable.py|main/calibre_core/durable.py]] (`VERIFIED` — from calibre_core.durable import ...)
- **VERIFIED_BY** -> [[Files/CALIBRE/tests/test_durable_platform.py|main/calibre_core/tests/test_durable_platform.py]] (`VERIFIED` — Test module main/calibre_core/tests/test_durable_platform.py imports module)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/CALIBRE/tests/test_durable_platform.py|main/calibre_core/tests/test_durable_platform.py]] (`VERIFIED` — from calibre_core.references import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
