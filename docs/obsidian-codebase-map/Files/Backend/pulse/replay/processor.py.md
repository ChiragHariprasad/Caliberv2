---
file_id: F0051
path: main/backend/pulse/replay/processor.py
pre_move_path: backend/pulse/replay/processor.py
classification: MAIN
subsystem: Replay & State
category: Source
sha256: 167a21740ecc448c83ff713bb075db9ebce930ebbcdaa9c0b3d77c65d8245d1e
git_status: tracked
size_bytes: 1888
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/backend/pulse/replay/processor.py`

> **Summary:** Canonical event processor shared by replay playback and reconstruction.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0051` | VERIFIED |
| **Current Path** | `main/backend/pulse/replay/processor.py` | VERIFIED |
| **Pre-Move Path** | `backend/pulse/replay/processor.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Replay Architecture]] (Replay & State) | VERIFIED |
| **Size** | 1,888 bytes | VERIFIED |
| **SHA-256** | `167a21740ecc448c83ff713bb075db9ebce930ebbcdaa9c0b3d77c65d8245d1e` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active backend application, package config, tests, or contract ledger

## Architectural Role & Verified Behaviour

`replay/processor.py` implements `ReplayEventProcessor`, the canonical ordered event transformation and normalization pipeline shared across deterministic replay playback and cold-seek state reconstruction.

- **Links:** [[Subsystems/Replay Architecture]], [[Files/Backend/pulse/replay/controller.py]], [[Files/Backend/pulse/contracts.py]]

## Code Surface & Environment

- **Classes / Types:** `_NormalizerProtocol`, `ReplayProcessingError`, `ReplayEventProcessor`
- **Top-Level Functions / Exports:** None
- **External / Stdlib Packages:** `__future__`, `collections`, `typing`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/contracts.py|main/backend/pulse/contracts.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** -> [[Files/Backend/pulse/topics.py|main/backend/pulse/topics.py]] (`VERIFIED` — from pulse.topics import ...)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_replay_processing.py|main/backend/tests/test_replay_processing.py]] (`VERIFIED` — Test module main/backend/tests/test_replay_processing.py imports module)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/Backend/pulse/main.py|main/backend/pulse/main.py]] (`VERIFIED` — from pulse.replay.processor import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_replay_processing.py|main/backend/tests/test_replay_processing.py]] (`VERIFIED` — from pulse.replay.processor import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
