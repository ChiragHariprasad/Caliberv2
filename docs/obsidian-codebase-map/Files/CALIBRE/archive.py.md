---
file_id: F0119
path: main/calibre_core/archive.py
pre_move_path: calibre_core/archive.py
classification: MAIN
subsystem: CALIBRE Core
category: Source
sha256: bdbbdee01eb657a030178037f3b93758929f16eb4f83950fcaab13eab886acea
git_status: tracked
size_bytes: 5138
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/calibre_core/archive.py`

> **Summary:** Portable CALIBRE archive bundles; object storage is the record, not Kafka.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0119` | VERIFIED |
| **Current Path** | `main/calibre_core/archive.py` | VERIFIED |
| **Pre-Move Path** | `calibre_core/archive.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/CALIBRE Core]] (CALIBRE Core) | VERIFIED |
| **Size** | 5,138 bytes | VERIFIED |
| **SHA-256** | `bdbbdee01eb657a030178037f3b93758929f16eb4f83950fcaab13eab886acea` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active durable provenance, archive verifier, circuit geometry & A1-A5 contracts

## Architectural Role & Verified Behaviour

`archive.py` implements companion CALIBRE archive sealing, manifest hashing, and offline integrity verification utilities.

- **Runtime Boundary with PULSE:** Exercised by `calibre_core` verification suites and `standalone_verifier.py`; NOT invoked during live or replay HTTP requests inside `main/backend/pulse/`.
- **Links:** [[Subsystems/CALIBRE Core]], [[Files/CALIBRE/durable.py]], [[Files/CALIBRE/source_pack.py]]

## Code Surface & Environment

- **Classes / Types:** `ArchiveEntry`
- **Top-Level Functions / Exports:** `_safe_relative`, `create_bundle`, `verify_manifest`
- **External / Stdlib Packages:** `__future__`, `dataclasses`, `datetime`, `json`, `pathlib`, `shutil`, `typing`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **BUNDLES_VERIFIER** -> [[Files/CALIBRE/standalone_verifier.py|main/calibre_core/standalone_verifier.py]] (`VERIFIED` — Path reference matching standalone_verifier\.py)
- **IMPORTS** -> [[Files/CALIBRE/durable.py|main/calibre_core/durable.py]] (`VERIFIED` — from calibre_core.durable import ...)
- **VERIFIED_BY** -> [[Files/CALIBRE/tests/test_durable_platform.py|main/calibre_core/tests/test_durable_platform.py]] (`VERIFIED` — Test module main/calibre_core/tests/test_durable_platform.py imports module)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/CALIBRE/__init__.py|main/calibre_core/__init__.py]] (`VERIFIED` — from calibre_core.archive import ...)
- **IMPORTS** <- [[Files/CALIBRE/batch.py|main/calibre_core/batch.py]] (`VERIFIED` — from calibre_core.archive import ...)
- **IMPORTS** <- [[Files/CALIBRE/capture_archive.py|main/calibre_core/capture_archive.py]] (`VERIFIED` — from calibre_core.archive import ...)
- **IMPORTS** <- [[Files/CALIBRE/tests/test_durable_platform.py|main/calibre_core/tests/test_durable_platform.py]] (`VERIFIED` — from calibre_core.archive import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
