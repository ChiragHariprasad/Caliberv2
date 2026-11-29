---
file_id: F0120
path: main/calibre_core/batch.py
pre_move_path: calibre_core/batch.py
classification: MAIN
subsystem: CALIBRE Core
category: Source
sha256: abc9840c1b591baf1f4c346c773473ccf6d7a2cde0a745ecc421938292138d6e
git_status: tracked
size_bytes: 3038
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/calibre_core/batch.py`

> **Summary:** Mandatory deterministic batch execution profile for archive replays.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0120` | VERIFIED |
| **Current Path** | `main/calibre_core/batch.py` | VERIFIED |
| **Pre-Move Path** | `calibre_core/batch.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/CALIBRE Core]] (CALIBRE Core) | VERIFIED |
| **Size** | 3,038 bytes | VERIFIED |
| **SHA-256** | `abc9840c1b591baf1f4c346c773473ccf6d7a2cde0a745ecc421938292138d6e` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active durable provenance, archive verifier, circuit geometry & A1-A5 contracts

## Code Surface & Environment

- **Classes / Types:** `ArchiveVerificationError`, `BatchReplayResult`, `BatchProfile`
- **Top-Level Functions / Exports:** None
- **External / Stdlib Packages:** `__future__`, `dataclasses`, `json`, `pathlib`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/CALIBRE/archive.py|main/calibre_core/archive.py]] (`VERIFIED` — from calibre_core.archive import ...)
- **IMPORTS** -> [[Files/CALIBRE/durable.py|main/calibre_core/durable.py]] (`VERIFIED` — from calibre_core.durable import ...)
- **VERIFIED_BY** -> [[Files/CALIBRE/tests/test_durable_platform.py|main/calibre_core/tests/test_durable_platform.py]] (`VERIFIED` — Test module main/calibre_core/tests/test_durable_platform.py imports module)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/CALIBRE/__init__.py|main/calibre_core/__init__.py]] (`VERIFIED` — from calibre_core.batch import ...)
- **IMPORTS** <- [[Files/CALIBRE/tests/test_durable_platform.py|main/calibre_core/tests/test_durable_platform.py]] (`VERIFIED` — from calibre_core.batch import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
