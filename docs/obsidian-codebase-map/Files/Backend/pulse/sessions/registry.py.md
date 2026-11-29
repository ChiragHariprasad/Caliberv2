---
file_id: F0053
path: main/backend/pulse/sessions/registry.py
pre_move_path: backend/pulse/sessions/registry.py
classification: MAIN
subsystem: Replay & State
category: Source
sha256: a58e4ff84b419efa378c29b445996e54e0647afaa51dc24d2d473673ff28a3c5
git_status: tracked
size_bytes: 13564
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/backend/pulse/sessions/registry.py`

> **Summary:** Active backend application, package config, tests, or contract ledger

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0053` | VERIFIED |
| **Current Path** | `main/backend/pulse/sessions/registry.py` | VERIFIED |
| **Pre-Move Path** | `backend/pulse/sessions/registry.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Replay Architecture]] (Replay & State) | VERIFIED |
| **Size** | 13,564 bytes | VERIFIED |
| **SHA-256** | `a58e4ff84b419efa378c29b445996e54e0647afaa51dc24d2d473673ff28a3c5` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active backend application, package config, tests, or contract ledger

## Code Surface & Environment

- **Classes / Types:** `SessionMetadata`
- **Top-Level Functions / Exports:** `_apply_honest_session_provenance`, `list_sessions`, `get_session_by_id`, `get_default_session_for_circuit`
- **External / Stdlib Packages:** `__future__`, `pydantic`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **VERIFIED_BY** -> [[Files/Backend/tests/test_phase4_2_streaming.py|main/backend/tests/test_phase4_2_streaming.py]] (`VERIFIED` — Test module main/backend/tests/test_phase4_2_streaming.py imports module)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/Backend/pulse/api/router.py|main/backend/pulse/api/router.py]] (`VERIFIED` — from pulse.sessions.registry import ...)
- **IMPORTS** <- [[Files/Backend/pulse/replay/controller.py|main/backend/pulse/replay/controller.py]] (`VERIFIED` — from pulse.sessions.registry import ...)
- **IMPORTS** <- [[Files/Backend/pulse/sessions/__init__.py|main/backend/pulse/sessions/__init__.py]] (`VERIFIED` — from pulse.sessions.registry import ...)
- **IMPORTS** <- [[Files/Backend/pulse/state/store.py|main/backend/pulse/state/store.py]] (`VERIFIED` — from pulse.sessions.registry import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_phase4_2_streaming.py|main/backend/tests/test_phase4_2_streaming.py]] (`VERIFIED` — from pulse.sessions.registry import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
