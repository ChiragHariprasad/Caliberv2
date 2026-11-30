---
file_id: F0327
path: main/frontend/src/components/logic_lab/SiaLogicLabView.tsx
pre_move_path: frontend/src/components/logic_lab/SiaLogicLabView.tsx
classification: MAIN
subsystem: Frontend Cockpit
category: Source
sha256: 1dcce583244f5c2f79b69cc09144e5e17033d6fba445c35fce2ac53868ba4da7
git_status: tracked
size_bytes: 10302
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/frontend/src/components/logic_lab/SiaLogicLabView.tsx`

> **Summary:** Active React 19 + TypeScript Mission Control Cockpit

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0327` | VERIFIED |
| **Current Path** | `main/frontend/src/components/logic_lab/SiaLogicLabView.tsx` | VERIFIED |
| **Pre-Move Path** | `frontend/src/components/logic_lab/SiaLogicLabView.tsx` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Frontend]] (Frontend Cockpit) | VERIFIED |
| **Size** | 10,302 bytes | VERIFIED |
| **SHA-256** | `1dcce583244f5c2f79b69cc09144e5e17033d6fba445c35fce2ac53868ba4da7` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active React 19 + TypeScript Mission Control Cockpit

## Architectural Role & Verified Behaviour

`SiaLogicLabView.tsx` hosts interactive formal inspection tabs for SIA state structures: `StateAlgebraTree.tsx`, `SuperpositionView.tsx`, `ContextualityDag.tsx`, and `EntanglementGraph.tsx`.

- **Links:** [[Subsystems/Frontend]], [[Subsystems/SIA Core]], [[Files/SIA/sia_core/algebra.py]], [[Files/SIA/sia_core/engine.py]]

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `SiaLogicLabView`
- **External / Stdlib Packages:** `react`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Frontend/src/components/logic_lab/ContextualityDag.tsx|main/frontend/src/components/logic_lab/ContextualityDag.tsx]] (`VERIFIED` — TS import ./ContextualityDag)
- **IMPORTS** -> [[Files/Frontend/src/components/logic_lab/EntanglementGraph.tsx|main/frontend/src/components/logic_lab/EntanglementGraph.tsx]] (`VERIFIED` — TS import ./EntanglementGraph)
- **IMPORTS** -> [[Files/Frontend/src/components/logic_lab/StateAlgebraTree.tsx|main/frontend/src/components/logic_lab/StateAlgebraTree.tsx]] (`VERIFIED` — TS import ./StateAlgebraTree)
- **IMPORTS** -> [[Files/Frontend/src/components/logic_lab/SuperpositionView.tsx|main/frontend/src/components/logic_lab/SuperpositionView.tsx]] (`VERIFIED` — TS import ./SuperpositionView)
- **IMPORTS** -> [[Files/Frontend/src/components/shared/StateBadge.tsx|main/frontend/src/components/shared/StateBadge.tsx]] (`VERIFIED` — TS import ../shared/StateBadge)
- **IMPORTS** -> [[Files/Frontend/src/types/calibre.ts|main/frontend/src/types/calibre.ts]] (`VERIFIED` — TS import ../../types/calibre)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/Frontend/src/App.tsx|main/frontend/src/App.tsx]] (`VERIFIED` — TS import ./components/logic_lab/SiaLogicLabView)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
