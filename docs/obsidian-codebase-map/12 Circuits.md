---
title: Circuits
tags: [caliber, circuits, geometry]
status: current
related: ["[[10 Frontend]]", "[[11 Data and Lineage]]", "[[09 CALIBRE Core]]"]
---

# Circuits and Track Geometry

**TL;DR** — 11 circuit JSON files in `main/backend/pulse/circuits/data/` with OSM-derived centrelines (MIT `bacinger/f1-circuits`), served by `/api/circuit/{id}`; cars are drawn at a *progress* fraction along the centreline (`TIMING_ESTIMATED`), not at measured GPS positions. Narrative: [11-data-captures-and-circuits](../11-data-captures-and-circuits.md) §5.

## Files

| Path | Role | Key symbols |
|---|---|---|
| `main/backend/pulse/circuits/models.py` | schema | `CircuitGeometry`, `Corner`, `DRSZone`, `PitLaneGeometry`, `SectorBoundary`, `PositionMode` |
| `main/backend/pulse/circuits/catalogue.py` | load, alias, interpolate | `load_all_circuits`, `get_circuit` (aliases e.g. `losail`/`qatar`→`lusail`), `list_circuits`, `interpolate_track_position`, `resolve_driver_position` |
| `main/backend/pulse/circuits/data/README.md` | provenance and accuracy boundary | — |
| `main/backend/pulse/circuits/data/geometry_audit.json` | per-file source id, vertices, cleared features, checksum | — |
| `main/backend/pulse/circuits/data/<id>.json` | 11 geometries | — |
| `main/frontend/src/components/TrackMap.tsx` | client-side arc-length placement + animation | `interpolatePositionFromIndex` |
| `main/backend/pulse/stream/projections.py` | replay progress formula | `apply_event` (`LAP_COMPLETED`) |
| `main/backend/pulse/stream/live_timing.py` | live progress from mini-sectors | `_estimate_progress` |
| `main/calibre_core/circuits/geometry.py` | reference gates/layouts (not used by runtime) | `Gate` |
| `main/scripts/generate_new_circuits.py` | earlier hand-built geometry generator (superseded) | — |

## Circuit table

| id | source id | vertices | corners | direction | length (m) |
|---|---|---|---|---|---|
| albert_park | au-1953 | 145 | 6 | clockwise | 5278 |
| cota | us-2012 | 170 | 7 | anticlockwise | 5513 |
| jeddah | sa-2021 | 151 | 4 | anticlockwise | 6174 |
| las_vegas | us-2023 | 99 | 5 | anticlockwise | 6201 |
| lusail | qa-2004 | 107 | 16 | clockwise | 5380 |
| monaco | mc-1929 | 159 | 19 | clockwise | 3337 |
| red_bull_ring | at-1969 | 80 | 6 | clockwise | 4318 |
| silverstone | gb-1948 | 134 | 18 | clockwise | 5891 |
| spa | be-1925 | 152 | 11 | clockwise | 7004 |
| suzuka | jp-1962 | 171 | 18 | figure-eight | 5807 |
| yas_marina | ae-2009 | 132 | 6 | anticlockwise | 5281 |

Every file: 3 sectors, 0 DRS zones, empty pit-lane path, `view_box` 1000 × 650 [Code: data files].

## Position pipeline

```mermaid
flowchart LR
    LAP["LAP_COMPLETED lap and position"] --> P["progress = lap x 0.17 + (21 - pos) x 0.048, mod 1"]
    LIVE["live mini-sector status"] --> P2["progress = completed segments fraction"]
    P --> TM["TrackMap arc-length interpolation"]
    P2 --> TM
    TM --> SVG["SVG marker, animated"]
```

*How to read:* both replay and live produce a 0–1 progress value; the browser converts it to an (x, y) point on the centreline [Code].

Related: [[10 Frontend]] · [[11 Data and Lineage]]
