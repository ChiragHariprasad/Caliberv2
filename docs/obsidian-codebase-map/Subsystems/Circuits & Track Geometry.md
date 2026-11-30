---
subsystem: Circuits & Track Geometry
package: main/backend/pulse/circuits/
file_count: 16
tags:
  - subsystem
---

# Circuits & Track Geometry

> **11** OSM/geodetic Planar SVG track maps (`LOCAL_NORMALIZED_1000`, incl. `lusail.json` added in `d418732`) & circuit catalogue/geometry models.

- **Canonical Location:** `main/backend/pulse/circuits/`
- **Total Mapped Artifacts:** 16 ({'MAIN': 16})
- **Navigation:** [[00 - Start Here]] · [[02 - System Architecture]] · [[Canvas/Master Architecture.canvas]] · [[Canvas/PULSE Backend Dependency Graph.canvas]]

## Architecture & Geometry Boundary

- Loads all JSON circuit maps from `circuits/data/` (skipping `geometry_audit.json`) with fuzzy aliases (`"losail"` / `"qatar"` -> `"lusail"`, `"abu dhabi"` -> `"yas_marina"`, etc.).
- Per [[Files/Backend/pulse/circuits/data/README.md|circuits/data/README.md]], centrelines derive from `bacinger/f1-circuits` OSM `LineString` GeoJSONs; `inner_boundary`, `outer_boundary`, `pit_lane.path`, and `drs_zones` are cleared and apex pins are progress-remapped (not independent FIA surveys).

## Component Inventory

| File Note | Classification | Category | Size |
|---|---|---|---|
| [[Files/Backend/pulse/circuits/__init__.py|main/backend/pulse/circuits/__init__.py]] | `MAIN` | Source | 567 B |
| [[Files/Backend/pulse/circuits/catalogue.py|main/backend/pulse/circuits/catalogue.py]] | `MAIN` | Source | 5,027 B |
| [[Files/Backend/pulse/circuits/data/albert_park.json|main/backend/pulse/circuits/data/albert_park.json]] | `MAIN` | Config | 9,722 B |
| [[Files/Backend/pulse/circuits/data/cota.json|main/backend/pulse/circuits/data/cota.json]] | `MAIN` | Config | 11,021 B |
| [[Files/Backend/pulse/circuits/data/geometry_audit.json|main/backend/pulse/circuits/data/geometry_audit.json]] | `MAIN` | Config | 3,944 B |
| [[Files/Backend/pulse/circuits/data/jeddah.json|main/backend/pulse/circuits/data/jeddah.json]] | `MAIN` | Config | 9,647 B |
| [[Files/Backend/pulse/circuits/data/las_vegas.json|main/backend/pulse/circuits/data/las_vegas.json]] | `MAIN` | Config | 7,680 B |
| [[Files/Backend/pulse/circuits/data/lusail.json|main/backend/pulse/circuits/data/lusail.json]] | `MAIN` | Config | 10,000 B |
| [[Files/Backend/pulse/circuits/data/monaco.json|main/backend/pulse/circuits/data/monaco.json]] | `MAIN` | Config | 12,796 B |
| [[Files/Backend/pulse/circuits/data/README.md|main/backend/pulse/circuits/data/README.md]] | `MAIN` | Source | 2,129 B |
| [[Files/Backend/pulse/circuits/data/red_bull_ring.json|main/backend/pulse/circuits/data/red_bull_ring.json]] | `MAIN` | Config | 7,037 B |
| [[Files/Backend/pulse/circuits/data/silverstone.json|main/backend/pulse/circuits/data/silverstone.json]] | `MAIN` | Config | 11,420 B |
| [[Files/Backend/pulse/circuits/data/spa.json|main/backend/pulse/circuits/data/spa.json]] | `MAIN` | Config | 10,913 B |
| [[Files/Backend/pulse/circuits/data/suzuka.json|main/backend/pulse/circuits/data/suzuka.json]] | `MAIN` | Config | 13,011 B |
| [[Files/Backend/pulse/circuits/data/yas_marina.json|main/backend/pulse/circuits/data/yas_marina.json]] | `MAIN` | Config | 9,227 B |
| [[Files/Backend/pulse/circuits/models.py|main/backend/pulse/circuits/models.py]] | `MAIN` | Source | 2,302 B |
