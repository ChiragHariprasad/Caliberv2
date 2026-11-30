---
file_id: F0128
path: main/calibre_core/source_pack.py
pre_move_path: calibre_core/source_pack.py
classification: MAIN
subsystem: CALIBRE Core
category: Source
sha256: 1fbbb64c28f0188229e726f57a663d9dfa275a9db47de81751f62659e10fff68
git_status: tracked
size_bytes: 4409
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/calibre_core/source_pack.py`

> **Summary:** Source lineage and claim limits owned by a domain pack, not the kernel.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0128` | VERIFIED |
| **Current Path** | `main/calibre_core/source_pack.py` | VERIFIED |
| **Pre-Move Path** | `calibre_core/source_pack.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/CALIBRE Core]] (CALIBRE Core) | VERIFIED |
| **Size** | 4,409 bytes | VERIFIED |
| **SHA-256** | `1fbbb64c28f0188229e726f57a663d9dfa275a9db47de81751f62659e10fff68` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active durable provenance, archive verifier, circuit geometry & A1-A5 contracts

## Architectural Role & Verified Behaviour

`source_pack.py` packages raw session source artifacts, circuit definitions, and SHA-256 digests into reproducible CALIBRE source packs.

- **Runtime Boundary with PULSE:** Used by standalone CALIBRE workflows and tests rather than PULSE's `EventEnvelope` / `StateStore` runtime path.
- **Links:** [[Subsystems/CALIBRE Core]], [[Files/CALIBRE/admission.py]], [[Files/CALIBRE/contracts/catalogue.py]]

## Code Surface & Environment

- **Classes / Types:** `SourceOrigin`, `SourcePack`
- **Top-Level Functions / Exports:** `f1_reference_source_pack`
- **External / Stdlib Packages:** `__future__`, `dataclasses`, `typing`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/CALIBRE/durable.py|main/calibre_core/durable.py]] (`VERIFIED` — from calibre_core.durable import ...)
- **VERIFIED_BY** -> [[Files/CALIBRE/tests/test_durable_platform.py|main/calibre_core/tests/test_durable_platform.py]] (`VERIFIED` — Test module main/calibre_core/tests/test_durable_platform.py imports module)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/CALIBRE/__init__.py|main/calibre_core/__init__.py]] (`VERIFIED` — from calibre_core.source_pack import ...)
- **IMPORTS** <- [[Files/CALIBRE/capture_archive.py|main/calibre_core/capture_archive.py]] (`VERIFIED` — from calibre_core.source_pack import ...)
- **IMPORTS** <- [[Files/CALIBRE/tests/test_durable_platform.py|main/calibre_core/tests/test_durable_platform.py]] (`VERIFIED` — from calibre_core.source_pack import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
