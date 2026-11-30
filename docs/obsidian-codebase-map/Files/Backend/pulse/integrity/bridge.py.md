---
file_id: F0043
path: main/backend/pulse/integrity/bridge.py
pre_move_path: backend/pulse/integrity/bridge.py
classification: MAIN
subsystem: Integrity Bridge
category: Source
sha256: db86b9b4f743a5e2a222bfff33cbf87f7caddc5b78cb4de4dec85e0e8bc36db9
git_status: tracked
size_bytes: 18794
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/backend/pulse/integrity/bridge.py`

> **Summary:** Bridge between PULSE's Pydantic event model and SIA Core v3's content-addressed domain model.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0043` | VERIFIED |
| **Current Path** | `main/backend/pulse/integrity/bridge.py` | VERIFIED |
| **Pre-Move Path** | `backend/pulse/integrity/bridge.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Integrity Bridge]] (Integrity Bridge) | VERIFIED |
| **Size** | 18,794 bytes | VERIFIED |
| **SHA-256** | `db86b9b4f743a5e2a222bfff33cbf87f7caddc5b78cb4de4dec85e0e8bc36db9` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active adapter converting Pydantic PULSE envelopes/findings into SIA Core v3 primitives

## Purpose & Responsibilities

- Maps provider/source tags into `OriginRegistry` closures (`DEFAULT_ORIGINS`, incl. `F1_LIVE_TIMING -> F1_FOM_TIMING` added in `d418732`), projects F1 scopes (`SESSION`, `DRIVER_SESSION`, `DRIVER_LAP`, `SECTOR`, `ZONE`), constructs content-addressed `EvidenceAtom`s, and formats deterministic `sia_assessment_to_dict()` / `sia_explain()` outputs for `/api/integrity/*` and the UI Logic Lab / Inspector.
- **Related Diagrams:** [[Canvas/SIA Verification Architecture.canvas]] · [[Canvas/Multi-Agent Architecture.canvas]]

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `build_origin_registry`, `map_event_to_roles`, `role_to_contract`, `_interpretation_to_grade`, `_completeness_to_grade`, `_quality_grade`, `extract_scope`, `build_scope_for_contract`, `_parse_time_str`, `_extract_value`, `_provider_to_origin`, `envelope_to_atom`, `finding_to_atom`, `_role_evidence_details`, `sia_assessment_to_dict`, `sia_explain`
- **External / Stdlib Packages:** `__future__`, `logging`, `typing`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/contracts.py|main/backend/pulse/contracts.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/__init__.py|main/sia_core_v3/sia_core/__init__.py]] (`VERIFIED` — from sia_core import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/verdict.py|main/sia_core_v3/sia_core/verdict.py]] (`VERIFIED` — from sia_core.verdict import ...)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_integrity.py|main/backend/tests/test_integrity.py]] (`VERIFIED` — Test module main/backend/tests/test_integrity.py imports module)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/Backend/pulse/integrity/agent.py|main/backend/pulse/integrity/agent.py]] (`VERIFIED` — from pulse.integrity.bridge import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_integrity.py|main/backend/tests/test_integrity.py]] (`VERIFIED` — from pulse.integrity.bridge import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
