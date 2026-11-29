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

- Authoritative session registry catalogue (`13` sessions incl. `f1-live-current`)

## Purpose & Provenance Governance

- Registers `13` sessions across `REPLAY`, `SIMULATED`, `NO_DATA` preview, and `LIVE` modes (`f1-2026-monaco-sim`, `f1-2023-silverstone-race`, `f1-2026-suzuka-race`, `7` 2021–2024 historical controversy captures, `2` empty preview sessions `f1-2026-suzuka-preview`/`f1-unloaded-preview`, and `f1-live-current` `AVAILABLE_LIVE` added in `d418732`).
- `_apply_honest_session_provenance()` enforces truthful labels (`SYNTHETIC`, `LAB`, `PUBLIC`, `PREVIEW_GEOMETRY_CATALOGUE`) across API & UI responses.
- **Related Diagrams:** [[Canvas/Replay Architecture.canvas]] · [[Canvas/Complete Data Lifecycle.canvas]] · [[Canvas/PULSE Backend Dependency Graph.canvas]]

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
