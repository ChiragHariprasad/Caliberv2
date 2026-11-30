---
file_id: F0321
path: main/frontend/src/components/integrity/IntegrityMatrix.tsx
pre_move_path: frontend/src/components/integrity/IntegrityMatrix.tsx
classification: MAIN
subsystem: Frontend Cockpit
category: Source
sha256: 19f6c62c589264bace7ed7c4f3a880192465a455081edb704dc548a43a374570
git_status: tracked
size_bytes: 29426
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/frontend/src/components/integrity/IntegrityMatrix.tsx`

> **Summary:** Active React 19 + TypeScript Mission Control Cockpit

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0321` | VERIFIED |
| **Current Path** | `main/frontend/src/components/integrity/IntegrityMatrix.tsx` | VERIFIED |
| **Pre-Move Path** | `frontend/src/components/integrity/IntegrityMatrix.tsx` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Frontend]] (Frontend Cockpit) | VERIFIED |
| **Size** | 29,426 bytes | VERIFIED |
| **SHA-256** | `19f6c62c589264bace7ed7c4f3a880192465a455081edb704dc548a43a374570` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active React 19 + TypeScript Mission Control Cockpit

## Architectural Role & Verified Behaviour

`IntegrityMatrix.tsx` displays live and replayed SIA contract evaluation matrices across sessions, drivers, and sectors, integrating `DecisionInspector.tsx` and `ThresholdMarginGauge.tsx`.

- **Links:** [[Subsystems/Frontend]], [[Subsystems/Integrity Bridge]], [[Files/Backend/pulse/integrity/agent.py]], [[Files/SIA/sia_core/verdict.py]]

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `IntegrityMatrix`
- **External / Stdlib Packages:** `react`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Frontend/src/components/icons.tsx|main/frontend/src/components/icons.tsx]] (`VERIFIED` — TS import ../icons)
- **IMPORTS** -> [[Files/Frontend/src/components/shared/StateBadge.tsx|main/frontend/src/components/shared/StateBadge.tsx]] (`VERIFIED` — TS import ../shared/StateBadge)
- **IMPORTS** -> [[Files/Frontend/src/types.ts|main/frontend/src/types.ts]] (`VERIFIED` — TS import ../../types)
- **IMPORTS** -> [[Files/Frontend/src/types/calibre.ts|main/frontend/src/types/calibre.ts]] (`VERIFIED` — TS import ../../types/calibre)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/Frontend/src/App.tsx|main/frontend/src/App.tsx]] (`VERIFIED` — TS import ./components/integrity/IntegrityMatrix)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
