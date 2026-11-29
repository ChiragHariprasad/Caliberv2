---
file_id: F0339
path: main/frontend/src/components/shared/StateBadge.tsx
pre_move_path: frontend/src/components/shared/StateBadge.tsx
classification: MAIN
subsystem: Frontend Cockpit
category: Source
sha256: 7c6cbb52cdb1e7e580f986c0389fb7849895a10f4bc87d1a71629eb76610a24a
git_status: tracked
size_bytes: 2508
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/frontend/src/components/shared/StateBadge.tsx`

> **Summary:** Active React 19 + TypeScript Mission Control Cockpit

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0339` | VERIFIED |
| **Current Path** | `main/frontend/src/components/shared/StateBadge.tsx` | VERIFIED |
| **Pre-Move Path** | `frontend/src/components/shared/StateBadge.tsx` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Frontend]] (Frontend Cockpit) | VERIFIED |
| **Size** | 2,508 bytes | VERIFIED |
| **SHA-256** | `7c6cbb52cdb1e7e580f986c0389fb7849895a10f4bc87d1a71629eb76610a24a` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active React 19 + TypeScript Mission Control Cockpit

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `StateBadge`
- **External / Stdlib Packages:** `react`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Frontend/src/components/icons.tsx|main/frontend/src/components/icons.tsx]] (`VERIFIED` — TS import ../icons)
- **IMPORTS** -> [[Files/Frontend/src/types/calibre.ts|main/frontend/src/types/calibre.ts]] (`VERIFIED` — TS import ../../types/calibre)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/Frontend/src/components/integrity/DecisionInspector.tsx|main/frontend/src/components/integrity/DecisionInspector.tsx]] (`VERIFIED` — TS import ../shared/StateBadge)
- **IMPORTS** <- [[Files/Frontend/src/components/integrity/IntegrityMatrix.tsx|main/frontend/src/components/integrity/IntegrityMatrix.tsx]] (`VERIFIED` — TS import ../shared/StateBadge)
- **IMPORTS** <- [[Files/Frontend/src/components/logic_lab/ContextualityDag.tsx|main/frontend/src/components/logic_lab/ContextualityDag.tsx]] (`VERIFIED` — TS import ../shared/StateBadge)
- **IMPORTS** <- [[Files/Frontend/src/components/logic_lab/SiaLogicLabView.tsx|main/frontend/src/components/logic_lab/SiaLogicLabView.tsx]] (`VERIFIED` — TS import ../shared/StateBadge)
- **IMPORTS** <- [[Files/Frontend/src/components/logic_lab/StateAlgebraTree.tsx|main/frontend/src/components/logic_lab/StateAlgebraTree.tsx]] (`VERIFIED` — TS import ../shared/StateBadge)
- **IMPORTS** <- [[Files/Frontend/src/components/logic_lab/SuperpositionView.tsx|main/frontend/src/components/logic_lab/SuperpositionView.tsx]] (`VERIFIED` — TS import ../shared/StateBadge)
- **IMPORTS** <- [[Files/Frontend/src/components/replay/ReplayAuditView.tsx|main/frontend/src/components/replay/ReplayAuditView.tsx]] (`VERIFIED` — TS import ../shared/StateBadge)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
