---
file_id: F0343
path: main/frontend/src/components/TrackMap.tsx
pre_move_path: frontend/src/components/TrackMap.tsx
classification: MAIN
subsystem: Frontend Cockpit
category: Source
sha256: 5a401c41053cd63f7b6e3b28adfd1df95dc092ec35ac33c366758ec907807d4d
git_status: tracked
size_bytes: 31941
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/frontend/src/components/TrackMap.tsx`

> **Summary:** Active React 19 + TypeScript Mission Control Cockpit

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0343` | VERIFIED |
| **Current Path** | `main/frontend/src/components/TrackMap.tsx` | VERIFIED |
| **Pre-Move Path** | `frontend/src/components/TrackMap.tsx` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Frontend]] (Frontend Cockpit) | VERIFIED |
| **Size** | 31,941 bytes | VERIFIED |
| **SHA-256** | `5a401c41053cd63f7b6e3b28adfd1df95dc092ec35ac33c366758ec907807d4d` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active React 19 + TypeScript Mission Control Cockpit

## Architectural Role & Verified Behaviour

`TrackMap.tsx` renders an interactive ~60 FPS SVG track visualization using Catmull-Rom / arc-length parameterized circuit splines supplied by `pulse/circuits/catalogue.py` (`11` circuits, now including `lusail.json`).

- **Implementation Detail:** Note that React Error Boundaries and stale animation state must guard empty track coordinate arrays carefully; car progress interpolation falls back cleanly across cleared sector boundaries.
- **Links:** [[Subsystems/Frontend]], [[Subsystems/Circuits & Track Geometry]], [[Files/Backend/pulse/circuits/catalogue.py]], [[Files/Backend/pulse/circuits/data/lusail.json]]

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `TrackMap`
- **External / Stdlib Packages:** `react`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Frontend/src/components/icons.tsx|main/frontend/src/components/icons.tsx]] (`VERIFIED` — TS import ./icons)
- **IMPORTS** -> [[Files/Frontend/src/types.ts|main/frontend/src/types.ts]] (`VERIFIED` — TS import ../types)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/Frontend/src/App.tsx|main/frontend/src/App.tsx]] (`VERIFIED` — TS import ./components/TrackMap)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
