---
file_id: F0349
path: main/frontend/src/types/calibre.ts
pre_move_path: frontend/src/types/calibre.ts
classification: MAIN
subsystem: Frontend Cockpit
category: Source
sha256: 31318133b3abb5e6be8c791a8d9d2877e6c0e574cd1d891f455b740c2d141196
git_status: tracked
size_bytes: 10043
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/frontend/src/types/calibre.ts`

> **Summary:** Active React 19 + TypeScript Mission Control Cockpit

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0349` | VERIFIED |
| **Current Path** | `main/frontend/src/types/calibre.ts` | VERIFIED |
| **Pre-Move Path** | `frontend/src/types/calibre.ts` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Frontend]] (Frontend Cockpit) | VERIFIED |
| **Size** | 10,043 bytes | VERIFIED |
| **SHA-256** | `31318133b3abb5e6be8c791a8d9d2877e6c0e574cd1d891f455b740c2d141196` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active React 19 + TypeScript Mission Control Cockpit

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `parseTaggedHash`
- **External / Stdlib Packages:** None
- **Environment Variable Keys:** None

## Outgoing Dependencies

- None recorded by static/runtime verification.

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/Frontend/src/App.tsx|main/frontend/src/App.tsx]] (`VERIFIED` — TS import ./types/calibre)
- **IMPORTS** <- [[Files/Frontend/src/api/integrity.ts|main/frontend/src/api/integrity.ts]] (`VERIFIED` — TS import ../types/calibre)
- **IMPORTS** <- [[Files/Frontend/src/components/integrity/DecisionInspector.tsx|main/frontend/src/components/integrity/DecisionInspector.tsx]] (`VERIFIED` — TS import ../../types/calibre)
- **IMPORTS** <- [[Files/Frontend/src/components/integrity/IntegrityMatrix.tsx|main/frontend/src/components/integrity/IntegrityMatrix.tsx]] (`VERIFIED` — TS import ../../types/calibre)
- **IMPORTS** <- [[Files/Frontend/src/components/logic_lab/ContextualityDag.tsx|main/frontend/src/components/logic_lab/ContextualityDag.tsx]] (`VERIFIED` — TS import ../../types/calibre)
- **IMPORTS** <- [[Files/Frontend/src/components/logic_lab/EntanglementGraph.tsx|main/frontend/src/components/logic_lab/EntanglementGraph.tsx]] (`VERIFIED` — TS import ../../types/calibre)
- **IMPORTS** <- [[Files/Frontend/src/components/logic_lab/SiaLogicLabView.tsx|main/frontend/src/components/logic_lab/SiaLogicLabView.tsx]] (`VERIFIED` — TS import ../../types/calibre)
- **IMPORTS** <- [[Files/Frontend/src/components/logic_lab/StateAlgebraTree.tsx|main/frontend/src/components/logic_lab/StateAlgebraTree.tsx]] (`VERIFIED` — TS import ../../types/calibre)
- **IMPORTS** <- [[Files/Frontend/src/components/logic_lab/SuperpositionView.tsx|main/frontend/src/components/logic_lab/SuperpositionView.tsx]] (`VERIFIED` — TS import ../../types/calibre)
- **IMPORTS** <- [[Files/Frontend/src/components/shared/MonoHash.tsx|main/frontend/src/components/shared/MonoHash.tsx]] (`VERIFIED` — TS import ../../types/calibre)
- **IMPORTS** <- [[Files/Frontend/src/components/shared/StateBadge.tsx|main/frontend/src/components/shared/StateBadge.tsx]] (`VERIFIED` — TS import ../../types/calibre)
- **IMPORTS** <- [[Files/Frontend/src/components/shell/AppHeader.tsx|main/frontend/src/components/shell/AppHeader.tsx]] (`VERIFIED` — TS import ../../types/calibre)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
