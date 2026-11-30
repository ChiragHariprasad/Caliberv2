---
file_id: F0092
path: main/backend/tests/test_fusion.py
pre_move_path: backend/tests/test_fusion.py
classification: MAIN
subsystem: Verification & Testing
category: Test
sha256: 7cf57c40a74054a377be3ccaeaf441b9ab79663beed546f1f325461610302c04
git_status: tracked
size_bytes: 20647
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/test
---

# `main/backend/tests/test_fusion.py`

> **Summary:** Active backend application, package config, tests, or contract ledger

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0092` | VERIFIED |
| **Current Path** | `main/backend/tests/test_fusion.py` | VERIFIED |
| **Pre-Move Path** | `backend/tests/test_fusion.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Verification & Testing]] (Verification & Testing) | VERIFIED |
| **Size** | 20,647 bytes | VERIFIED |
| **SHA-256** | `7cf57c40a74054a377be3ccaeaf441b9ab79663beed546f1f325461610302c04` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active backend application, package config, tests, or contract ledger

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `test_fusion_engine_provisional_v1_and_superseding_v2`, `test_fusion_handles_none_pace_delta_bounded_buffer_and_sia_conflict_gate`, `_make_strat_finding`, `test_fusion_uncalibrated_prior_cannot_confirm`, `test_fusion_missing_telemetry_blocks_confirmation`, `test_fusion_insufficient_samples_blocks_confirmation`, `test_fusion_conflicting_evidence_blocks_and_contradiction_rejects`, `test_fusion_independently_corroborated_evidence_confirms`, `test_fusion_historical_revision_marks_superseded`, `test_fusion_sia_unknown_suspect_degraded_and_finalized`, `test_driver_label_handles_dict_registry_and_models`
- **External / Stdlib Packages:** `datetime`, `pytest`, `types`, `unittest`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/agents/fusion.py|main/backend/pulse/agents/fusion.py]] (`VERIFIED` — from pulse.agents.fusion import ...)
- **IMPORTS** -> [[Files/Backend/pulse/contracts.py|main/backend/pulse/contracts.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** -> [[Files/Backend/pulse/state/__init__.py|main/backend/pulse/state/__init__.py]] (`VERIFIED` — from pulse.state import ...)

## Incoming Dependents & Callers

- **VERIFIED_BY** <- [[Files/Backend/pulse/agents/fusion.py|main/backend/pulse/agents/fusion.py]] (`VERIFIED` — Test module main/backend/tests/test_fusion.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/contracts.py|main/backend/pulse/contracts.py]] (`VERIFIED` — Test module main/backend/tests/test_fusion.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/state/__init__.py|main/backend/pulse/state/__init__.py]] (`VERIFIED` — Test module main/backend/tests/test_fusion.py imports module)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
