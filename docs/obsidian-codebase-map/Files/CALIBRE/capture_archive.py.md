---
file_id: F0121
path: main/calibre_core/capture_archive.py
pre_move_path: calibre_core/capture_archive.py
classification: MAIN
subsystem: CALIBRE Core
category: Source
sha256: 76037cf9e7c27b2daecd6119c8168b0d9cdb08488beb43a3a81def5921c21974
git_status: tracked
size_bytes: 3056
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/calibre_core/capture_archive.py`

> **Summary:** Explicit migration path from a legacy capture directory to a v4 archive.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0121` | VERIFIED |
| **Current Path** | `main/calibre_core/capture_archive.py` | VERIFIED |
| **Pre-Move Path** | `calibre_core/capture_archive.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/CALIBRE Core]] (CALIBRE Core) | VERIFIED |
| **Size** | 3,056 bytes | VERIFIED |
| **SHA-256** | `76037cf9e7c27b2daecd6119c8168b0d9cdb08488beb43a3a81def5921c21974` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active durable provenance, archive verifier, circuit geometry & A1-A5 contracts

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `archive_legacy_capture`
- **External / Stdlib Packages:** `__future__`, `json`, `pathlib`, `tempfile`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/CALIBRE/archive.py|main/calibre_core/archive.py]] (`VERIFIED` — from calibre_core.archive import ...)
- **IMPORTS** -> [[Files/CALIBRE/durable.py|main/calibre_core/durable.py]] (`VERIFIED` — from calibre_core.durable import ...)
- **IMPORTS** -> [[Files/CALIBRE/source_pack.py|main/calibre_core/source_pack.py]] (`VERIFIED` — from calibre_core.source_pack import ...)
- **VERIFIED_BY** -> [[Files/CALIBRE/tests/test_durable_platform.py|main/calibre_core/tests/test_durable_platform.py]] (`VERIFIED` — Test module main/calibre_core/tests/test_durable_platform.py imports module)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/CALIBRE/__init__.py|main/calibre_core/__init__.py]] (`VERIFIED` — from calibre_core.capture_archive import ...)
- **IMPORTS** <- [[Files/CALIBRE/tests/test_durable_platform.py|main/calibre_core/tests/test_durable_platform.py]] (`VERIFIED` — from calibre_core.capture_archive import ...)
- **IMPORTS** <- [[Files/Scripts/archive_capture.py|main/scripts/archive_capture.py]] (`VERIFIED` — from calibre_core.capture_archive import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
