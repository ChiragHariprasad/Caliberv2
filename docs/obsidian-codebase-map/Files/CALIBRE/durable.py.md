---
file_id: F0125
path: main/calibre_core/durable.py
pre_move_path: calibre_core/durable.py
classification: MAIN
subsystem: CALIBRE Core
category: Source
sha256: 4692cb5db49122c1ed33689522e8fbbf8e1501b3c84a6bd833047733a5c541c8
git_status: tracked
size_bytes: 5180
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/calibre_core/durable.py`

> **Summary:** Stable, dependency-free primitives for CALIBRE v4 archives and packs.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0125` | VERIFIED |
| **Current Path** | `main/calibre_core/durable.py` | VERIFIED |
| **Pre-Move Path** | `calibre_core/durable.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/CALIBRE Core]] (CALIBRE Core) | VERIFIED |
| **Size** | 5,180 bytes | VERIFIED |
| **SHA-256** | `4692cb5db49122c1ed33689522e8fbbf8e1501b3c84a6bd833047733a5c541c8` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active durable provenance, archive verifier, circuit geometry & A1-A5 contracts

## Architectural Role & Verified Behaviour

`durable.py` provides the companion CALIBRE v4 durable execution log and provenance helpers for standalone CALIBRE pipelines and verification tests.

- **Runtime Boundary with PULSE:** `main/calibre_core/` is preserved as an actively tested companion package (`23` collected tests) rather than being imported by `main/backend/pulse/` FastAPI routes at runtime. Both `pulse` and `calibre_core` insert `main/sia_core_v3` onto `sys.path` independently.
- **Links:** [[Subsystems/CALIBRE Core]], [[Files/CALIBRE/archive.py]], [[Files/CALIBRE/source_pack.py]]

## Code Surface & Environment

- **Classes / Types:** `DataRegime`, `TimeScale`, `TimeScaleReference`, `ThresholdWitness`, `DomainPack`
- **Top-Level Functions / Exports:** `canonical_json`, `digest_bytes`, `digest_json`, `validate_digest`, `threshold_witness`
- **External / Stdlib Packages:** `__future__`, `dataclasses`, `enum`, `hashlib`, `json`, `math`, `re`, `typing`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **VERIFIED_BY** -> [[Files/CALIBRE/tests/test_durable_platform.py|main/calibre_core/tests/test_durable_platform.py]] (`VERIFIED` — Test module main/calibre_core/tests/test_durable_platform.py imports module)
- **VERIFIED_BY** -> [[Files/CALIBRE/tests/test_historical_scenarios.py|main/calibre_core/tests/test_historical_scenarios.py]] (`VERIFIED` — Test module main/calibre_core/tests/test_historical_scenarios.py imports module)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/CALIBRE/__init__.py|main/calibre_core/__init__.py]] (`VERIFIED` — from calibre_core.durable import ...)
- **IMPORTS** <- [[Files/CALIBRE/admission.py|main/calibre_core/admission.py]] (`VERIFIED` — from calibre_core.durable import ...)
- **IMPORTS** <- [[Files/CALIBRE/archive.py|main/calibre_core/archive.py]] (`VERIFIED` — from calibre_core.durable import ...)
- **IMPORTS** <- [[Files/CALIBRE/batch.py|main/calibre_core/batch.py]] (`VERIFIED` — from calibre_core.durable import ...)
- **IMPORTS** <- [[Files/CALIBRE/capture_archive.py|main/calibre_core/capture_archive.py]] (`VERIFIED` — from calibre_core.durable import ...)
- **IMPORTS** <- [[Files/CALIBRE/references.py|main/calibre_core/references.py]] (`VERIFIED` — from calibre_core.durable import ...)
- **IMPORTS** <- [[Files/CALIBRE/source_pack.py|main/calibre_core/source_pack.py]] (`VERIFIED` — from calibre_core.durable import ...)
- **IMPORTS** <- [[Files/CALIBRE/tests/test_durable_platform.py|main/calibre_core/tests/test_durable_platform.py]] (`VERIFIED` — from calibre_core.durable import ...)
- **IMPORTS** <- [[Files/CALIBRE/tests/test_historical_scenarios.py|main/calibre_core/tests/test_historical_scenarios.py]] (`VERIFIED` — from calibre_core.durable import ...)
- **IMPORTS** <- [[Files/Scripts/archive_capture.py|main/scripts/archive_capture.py]] (`VERIFIED` — from calibre_core.durable import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
