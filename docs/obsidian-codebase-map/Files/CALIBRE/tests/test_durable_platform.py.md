---
file_id: F0138
path: main/calibre_core/tests/test_durable_platform.py
pre_move_path: calibre_core/tests/test_durable_platform.py
classification: MAIN
subsystem: CALIBRE Core
category: Test
sha256: e7b02be80b07fbbb68e9c56003f086dad35db82939542af6bfb35082a086abe3
git_status: tracked
size_bytes: 6187
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/test
---

# `main/calibre_core/tests/test_durable_platform.py`

> **Summary:** Active durable provenance, archive verifier, circuit geometry & A1-A5 contracts

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0138` | VERIFIED |
| **Current Path** | `main/calibre_core/tests/test_durable_platform.py` | VERIFIED |
| **Pre-Move Path** | `calibre_core/tests/test_durable_platform.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/CALIBRE Core]] (CALIBRE Core) | VERIFIED |
| **Size** | 6,187 bytes | VERIFIED |
| **SHA-256** | `e7b02be80b07fbbb68e9c56003f086dad35db82939542af6bfb35082a086abe3` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active durable provenance, archive verifier, circuit geometry & A1-A5 contracts

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `pack`, `test_digests_are_algorithm_tagged_and_legacy_is_explicit`, `test_guard_band_is_policy_neutral`, `test_effective_references_select_by_date_and_reject_ambiguity`, `test_bundle_verifies_without_project_dependencies`, `test_bundle_detects_payload_tampering`, `test_batch_profile_replay_is_deterministic_and_checks_the_archive`, `test_source_pack_makes_shared_public_lineage_non_independent`, `test_legacy_capture_archive_defaults_to_lab_and_is_replayable`
- **External / Stdlib Packages:** `__future__`, `datetime`, `pytest`, `subprocess`, `sys`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/CALIBRE/archive.py|main/calibre_core/archive.py]] (`VERIFIED` — from calibre_core.archive import ...)
- **IMPORTS** -> [[Files/CALIBRE/batch.py|main/calibre_core/batch.py]] (`VERIFIED` — from calibre_core.batch import ...)
- **IMPORTS** -> [[Files/CALIBRE/capture_archive.py|main/calibre_core/capture_archive.py]] (`VERIFIED` — from calibre_core.capture_archive import ...)
- **IMPORTS** -> [[Files/CALIBRE/durable.py|main/calibre_core/durable.py]] (`VERIFIED` — from calibre_core.durable import ...)
- **IMPORTS** -> [[Files/CALIBRE/references.py|main/calibre_core/references.py]] (`VERIFIED` — from calibre_core.references import ...)
- **IMPORTS** -> [[Files/CALIBRE/source_pack.py|main/calibre_core/source_pack.py]] (`VERIFIED` — from calibre_core.source_pack import ...)

## Incoming Dependents & Callers

- **VERIFIED_BY** <- [[Files/CALIBRE/archive.py|main/calibre_core/archive.py]] (`VERIFIED` — Test module main/calibre_core/tests/test_durable_platform.py imports module)
- **VERIFIED_BY** <- [[Files/CALIBRE/batch.py|main/calibre_core/batch.py]] (`VERIFIED` — Test module main/calibre_core/tests/test_durable_platform.py imports module)
- **VERIFIED_BY** <- [[Files/CALIBRE/capture_archive.py|main/calibre_core/capture_archive.py]] (`VERIFIED` — Test module main/calibre_core/tests/test_durable_platform.py imports module)
- **VERIFIED_BY** <- [[Files/CALIBRE/durable.py|main/calibre_core/durable.py]] (`VERIFIED` — Test module main/calibre_core/tests/test_durable_platform.py imports module)
- **VERIFIED_BY** <- [[Files/CALIBRE/references.py|main/calibre_core/references.py]] (`VERIFIED` — Test module main/calibre_core/tests/test_durable_platform.py imports module)
- **VERIFIED_BY** <- [[Files/CALIBRE/source_pack.py|main/calibre_core/source_pack.py]] (`VERIFIED` — Test module main/calibre_core/tests/test_durable_platform.py imports module)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
