---
file_id: F0320
path: main/frontend/src/components/integrity/DecisionInspector.tsx
pre_move_path: frontend/src/components/integrity/DecisionInspector.tsx
classification: MAIN
subsystem: Frontend Cockpit
category: Source
sha256: 658566afc9a597fefc588c7fcad16f97708eb26bb6fa0c483e35133462ff9478
git_status: tracked
size_bytes: 23204
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/frontend/src/components/integrity/DecisionInspector.tsx`

> **Summary:** Active React 19 + TypeScript Mission Control Cockpit

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0320` | VERIFIED |
| **Current Path** | `main/frontend/src/components/integrity/DecisionInspector.tsx` | VERIFIED |
| **Pre-Move Path** | `frontend/src/components/integrity/DecisionInspector.tsx` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Frontend]] (Frontend Cockpit) | VERIFIED |
| **Size** | 23,204 bytes | VERIFIED |
| **SHA-256** | `658566afc9a597fefc588c7fcad16f97708eb26bb6fa0c483e35133462ff9478` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active React 19 + TypeScript Mission Control Cockpit

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `DecisionInspector`
- **External / Stdlib Packages:** `react`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Frontend/src/api.ts|main/frontend/src/api.ts]] (`VERIFIED` — TS import ../../api)
- **IMPORTS** -> [[Files/Frontend/src/components/icons.tsx|main/frontend/src/components/icons.tsx]] (`VERIFIED` — TS import ../icons)
- **IMPORTS** -> [[Files/Frontend/src/components/integrity/ThresholdMarginGauge.tsx|main/frontend/src/components/integrity/ThresholdMarginGauge.tsx]] (`VERIFIED` — TS import ./ThresholdMarginGauge)
- **IMPORTS** -> [[Files/Frontend/src/components/shared/StateBadge.tsx|main/frontend/src/components/shared/StateBadge.tsx]] (`VERIFIED` — TS import ../shared/StateBadge)
- **IMPORTS** -> [[Files/Frontend/src/types/calibre.ts|main/frontend/src/types/calibre.ts]] (`VERIFIED` — TS import ../../types/calibre)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/Frontend/src/App.tsx|main/frontend/src/App.tsx]] (`VERIFIED` — TS import ./components/integrity/DecisionInspector)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
