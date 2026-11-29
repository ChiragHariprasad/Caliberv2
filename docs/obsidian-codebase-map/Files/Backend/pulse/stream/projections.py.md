---
file_id: F0068
path: main/backend/pulse/stream/projections.py
pre_move_path: backend/pulse/stream/projections.py
classification: MAIN
subsystem: Kafka & Flink Streaming
category: Source
sha256: 78f871645a24289128bfeb37d0b5767d95f25bd62e02242f6401555df32c5597
git_status: tracked
size_bytes: 44782
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/backend/pulse/stream/projections.py`

> **Summary:** Active backend application, package config, tests, or contract ledger

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0068` | VERIFIED |
| **Current Path** | `main/backend/pulse/stream/projections.py` | VERIFIED |
| **Pre-Move Path** | `backend/pulse/stream/projections.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Kafka Pipeline]] (Kafka & Flink Streaming) | VERIFIED |
| **Size** | 44,782 bytes | VERIFIED |
| **SHA-256** | `78f871645a24289128bfeb37d0b5767d95f25bd62e02242f6401555df32c5597` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active backend application, package config, tests, or contract ledger

## Architectural Role & Verified Behaviour

`projections.py` implements `RaceStateProjector` (`44,782` bytes), which consumes normalized `EventEnvelope` records to project driver towers, track status transitions, stints, lap deltas, and historical telemetry series into `StateStore` (`_generate_synthetic_telemetry_history` fallback where needed).

- **Links:** [[Subsystems/Kafka Pipeline]], [[Files/Backend/pulse/state/store.py]], [[Files/Backend/pulse/contracts.py]]

## Code Surface & Environment

- **Classes / Types:** `RaceStateProjector`
- **Top-Level Functions / Exports:** `_generate_synthetic_telemetry_history`
- **External / Stdlib Packages:** `__future__`, `datetime`, `logging`, `typing`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/contracts.py|main/backend/pulse/contracts.py]] (`VERIFIED` — from pulse.contracts import ...)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_phase4_part_a_session_entry.py|main/backend/tests/test_phase4_part_a_session_entry.py]] (`VERIFIED` — Test module main/backend/tests/test_phase4_part_a_session_entry.py imports module)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/Backend/pulse/state/store.py|main/backend/pulse/state/store.py]] (`VERIFIED` — from pulse.stream.projections import ...)
- **IMPORTS** <- [[Files/Backend/pulse/stream/__init__.py|main/backend/pulse/stream/__init__.py]] (`VERIFIED` — from pulse.stream.projections import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_phase4_part_a_session_entry.py|main/backend/tests/test_phase4_part_a_session_entry.py]] (`VERIFIED` — from pulse.stream.projections import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
