---
file_id: F0336
path: main/frontend/src/components/ReplayControls.tsx
pre_move_path: frontend/src/components/ReplayControls.tsx
classification: MAIN
subsystem: Frontend Cockpit
category: Source
sha256: 1f7ec6414aae3125e42ceb16697a31029a4a6aa24be42c99693f7bfb81585000
git_status: tracked
size_bytes: 7029
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/frontend/src/components/ReplayControls.tsx`

> **Summary:** Active React 19 + TypeScript Mission Control Cockpit

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0336` | VERIFIED |
| **Current Path** | `main/frontend/src/components/ReplayControls.tsx` | VERIFIED |
| **Pre-Move Path** | `frontend/src/components/ReplayControls.tsx` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Frontend]] (Frontend Cockpit) | VERIFIED |
| **Size** | 7,029 bytes | VERIFIED |
| **SHA-256** | `1f7ec6414aae3125e42ceb16697a31029a4a6aa24be42c99693f7bfb81585000` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active React 19 + TypeScript Mission Control Cockpit

## Architectural Role & Verified Behaviour

`ReplayControls.tsx` renders interactive transport controls (play/pause, speed multiplier, lap/tick scrub slider, reset) wired through `App.tsx` to `POST /api/replay/{start,pause,resume,seek,reset}` (`api.ts`).

- **Links:** [[Subsystems/Frontend]], [[Subsystems/Replay Architecture]], [[Files/Frontend/src/App.tsx]], [[Files/Backend/pulse/replay/controller.py]]

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `ReplayControls`
- **External / Stdlib Packages:** `react`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Frontend/src/components/icons.tsx|main/frontend/src/components/icons.tsx]] (`VERIFIED` — TS import ./icons)
- **IMPORTS** -> [[Files/Frontend/src/types.ts|main/frontend/src/types.ts]] (`VERIFIED` — TS import ../types)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/Frontend/src/App.tsx|main/frontend/src/App.tsx]] (`VERIFIED` — TS import ./components/ReplayControls)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
