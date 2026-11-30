---
file_id: F0025
path: main/backend/pulse/circuits/catalogue.py
pre_move_path: backend/pulse/circuits/catalogue.py
classification: MAIN
subsystem: Circuits & Geometry
category: Source
sha256: 82da0f411796457de3ea7380d3dadd4b9f8619643151970132aa38f99e5424bf
git_status: tracked
size_bytes: 5027
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/backend/pulse/circuits/catalogue.py`

> **Summary:** Active backend application, package config, tests, or contract ledger

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0025` | VERIFIED |
| **Current Path** | `main/backend/pulse/circuits/catalogue.py` | VERIFIED |
| **Pre-Move Path** | `backend/pulse/circuits/catalogue.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Circuits & Track Geometry]] (Circuits & Geometry) | VERIFIED |
| **Size** | 5,027 bytes | VERIFIED |
| **SHA-256** | `82da0f411796457de3ea7380d3dadd4b9f8619643151970132aa38f99e5424bf` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active circuit catalogue loader & arc-length track coordinate interpolator (`11` circuits incl. `lusail.json`)

## Purpose & Responsibilities

- Scans `circuits/data/*.json` (skipping `geometry_audit.json`) into `CircuitGeometry` models across **`11` circuits** (adding `lusail` in `d418732` with aliases `"lusail"`, `"losail"`, `"qatar"`, `"qa-2004"`).
- Implements `interpolate_track_position()` and `resolve_driver_position()` along cumulative `LOCAL_NORMALIZED_1000` centreline Euclidean arc length.
- **Related Diagrams:** [[Canvas/PULSE Backend Dependency Graph.canvas]] · [[Canvas/Complete Data Lifecycle.canvas]]

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `load_all_circuits`, `get_circuit`, `list_circuits`, `interpolate_track_position`, `resolve_driver_position`
- **External / Stdlib Packages:** `__future__`, `json`, `logging`, `math`, `pathlib`, `typing`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/circuits/models.py|main/backend/pulse/circuits/models.py]] (`VERIFIED` — from pulse.circuits.models import ...)
- **LOADS_CIRCUIT_JSON** -> [[Files/Backend/pulse/circuits/data/albert_park.json|main/backend/pulse/circuits/data/albert_park.json]] (`VERIFIED` — Dynamic _DATA_DIR/*.json scan)
- **LOADS_CIRCUIT_JSON** -> [[Files/Backend/pulse/circuits/data/cota.json|main/backend/pulse/circuits/data/cota.json]] (`VERIFIED` — Dynamic _DATA_DIR/*.json scan)
- **LOADS_CIRCUIT_JSON** -> [[Files/Backend/pulse/circuits/data/jeddah.json|main/backend/pulse/circuits/data/jeddah.json]] (`VERIFIED` — Dynamic _DATA_DIR/*.json scan)
- **LOADS_CIRCUIT_JSON** -> [[Files/Backend/pulse/circuits/data/las_vegas.json|main/backend/pulse/circuits/data/las_vegas.json]] (`VERIFIED` — Dynamic _DATA_DIR/*.json scan)
- **LOADS_CIRCUIT_JSON** -> [[Files/Backend/pulse/circuits/data/lusail.json|main/backend/pulse/circuits/data/lusail.json]] (`VERIFIED` — Dynamic _DATA_DIR/*.json scan, added d418732)
- **LOADS_CIRCUIT_JSON** -> [[Files/Backend/pulse/circuits/data/monaco.json|main/backend/pulse/circuits/data/monaco.json]] (`VERIFIED` — Dynamic _DATA_DIR/*.json scan)
- **LOADS_CIRCUIT_JSON** -> [[Files/Backend/pulse/circuits/data/red_bull_ring.json|main/backend/pulse/circuits/data/red_bull_ring.json]] (`VERIFIED` — Dynamic _DATA_DIR/*.json scan)
- **LOADS_CIRCUIT_JSON** -> [[Files/Backend/pulse/circuits/data/silverstone.json|main/backend/pulse/circuits/data/silverstone.json]] (`VERIFIED` — Dynamic _DATA_DIR/*.json scan)
- **LOADS_CIRCUIT_JSON** -> [[Files/Backend/pulse/circuits/data/spa.json|main/backend/pulse/circuits/data/spa.json]] (`VERIFIED` — Dynamic _DATA_DIR/*.json scan)
- **LOADS_CIRCUIT_JSON** -> [[Files/Backend/pulse/circuits/data/suzuka.json|main/backend/pulse/circuits/data/suzuka.json]] (`VERIFIED` — Dynamic _DATA_DIR/*.json scan)
- **LOADS_CIRCUIT_JSON** -> [[Files/Backend/pulse/circuits/data/yas_marina.json|main/backend/pulse/circuits/data/yas_marina.json]] (`VERIFIED` — Dynamic _DATA_DIR/*.json scan)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/Backend/pulse/circuits/__init__.py|main/backend/pulse/circuits/__init__.py]] (`VERIFIED` — from pulse.circuits.catalogue import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
