---
file_id: F0702
path: main/backend/pulse/circuits/data/lusail.json
pre_move_path: null
classification: MAIN
subsystem: Circuits & Track Geometry
category: Config
sha256: 0286c418e1f0e2d8da0ead424475590894a5b73dd83a95aa0091a40ce57bde80
git_status: tracked
size_bytes: 10000
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/config
---

# `main/backend/pulse/circuits/data/lusail.json`

> **Summary:** 11th circuit map in PULSE (`Lusail International Circuit`, Qatar, `5,380 m`, `qa-2004` OSM centreline in `LOCAL_NORMALIZED_1000`).

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0702` | VERIFIED |
| **Current Path** | `main/backend/pulse/circuits/data/lusail.json` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`, added commit `d418732`) | VERIFIED |
| **Subsystem** | [[Subsystems/Circuits & Track Geometry]] | VERIFIED |
| **Size** | 10,000 bytes | VERIFIED |

## Purpose & Responsibilities

- Provides planar 2D `LOCAL_NORMALIZED_1000` circuit centreline (`lusail-qa2004-v1`, `5,380.0 m`, clockwise) derived from MIT-licensed `bacinger/f1-circuits` (`circuits/qa-2004.geojson`).
- Supports alias lookup (`"lusail"`, `"losail"`, `"qatar"`, `"qa-2004"`) in `catalogue.py` and automatic resolution from live SignalR `SessionInfo` metadata (`resolve_circuit_from_session_info`).

## Dependencies & Dependents

- **LOADED_BY** -> [[Files/Backend/pulse/circuits/catalogue.py|main/backend/pulse/circuits/catalogue.py]] · [[Files/Backend/pulse/stream/live_timing.py|main/backend/pulse/stream/live_timing.py]]
- **VERIFIED_BY** -> [[Files/Backend/tests/test_live_timing_ingestion.py|main/backend/tests/test_live_timing_ingestion.py]]

## Caveats

- Follows the `circuits/data/README.md` accuracy boundary (`centreline` sourced from OSM; track edges, pit-lane SVG, and DRS markers not FIA-surveyed).

## Related Diagrams

- [[Canvas/PULSE Backend Dependency Graph.canvas]] · [[Canvas/Complete Data Lifecycle.canvas]]

## Importance

Enables live track rendering for Qatar Grand Prix sessions during `f1-live-current` SignalR streaming and API `/api/circuit/lusail` queries.

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
