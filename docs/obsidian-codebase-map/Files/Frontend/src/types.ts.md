---
file_id: F0350
path: main/frontend/src/types.ts
pre_move_path: frontend/src/types.ts
classification: MAIN
subsystem: Frontend Cockpit
category: Source
sha256: 74cb964d3d0f635d6fab268e11e9d81ac202e9522e744c1ce9a55d9d2101fa99
git_status: tracked
size_bytes: 8222
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/frontend/src/types.ts`

> **Summary:** Active React 19 + TypeScript Mission Control Cockpit

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0350` | VERIFIED |
| **Current Path** | `main/frontend/src/types.ts` | VERIFIED |
| **Pre-Move Path** | `frontend/src/types.ts` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Frontend]] (Frontend Cockpit) | VERIFIED |
| **Size** | 8,222 bytes | VERIFIED |
| **SHA-256** | `74cb964d3d0f635d6fab268e11e9d81ac202e9522e744c1ce9a55d9d2101fa99` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active React 19 + TypeScript Mission Control Cockpit

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** None
- **External / Stdlib Packages:** None
- **Environment Variable Keys:** None

## Outgoing Dependencies

- None recorded by static/runtime verification.

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/Frontend/src/App.tsx|main/frontend/src/App.tsx]] (`VERIFIED` — TS import ./types)
- **IMPORTS** <- [[Files/Frontend/src/api.ts|main/frontend/src/api.ts]] (`VERIFIED` — TS import ./types)
- **IMPORTS** <- [[Files/Frontend/src/components/EvidenceDrawer.tsx|main/frontend/src/components/EvidenceDrawer.tsx]] (`VERIFIED` — TS import ../types)
- **IMPORTS** <- [[Files/Frontend/src/components/ImpactCard.tsx|main/frontend/src/components/ImpactCard.tsx]] (`VERIFIED` — TS import ../types)
- **IMPORTS** <- [[Files/Frontend/src/components/MomentumChart.tsx|main/frontend/src/components/MomentumChart.tsx]] (`VERIFIED` — TS import ../types)
- **IMPORTS** <- [[Files/Frontend/src/components/PipelineLabView.tsx|main/frontend/src/components/PipelineLabView.tsx]] (`VERIFIED` — TS import ../types)
- **IMPORTS** <- [[Files/Frontend/src/components/PitWindowCard.tsx|main/frontend/src/components/PitWindowCard.tsx]] (`VERIFIED` — TS import ../types)
- **IMPORTS** <- [[Files/Frontend/src/components/PulseTimeline.tsx|main/frontend/src/components/PulseTimeline.tsx]] (`VERIFIED` — TS import ../types)
- **IMPORTS** <- [[Files/Frontend/src/components/ReplayControls.tsx|main/frontend/src/components/ReplayControls.tsx]] (`VERIFIED` — TS import ../types)
- **IMPORTS** <- [[Files/Frontend/src/components/TrackMap.tsx|main/frontend/src/components/TrackMap.tsx]] (`VERIFIED` — TS import ../types)
- **IMPORTS** <- [[Files/Frontend/src/components/agents/AgentsPipelineView.tsx|main/frontend/src/components/agents/AgentsPipelineView.tsx]] (`VERIFIED` — TS import ../../types)
- **IMPORTS** <- [[Files/Frontend/src/components/integrity/IntegrityMatrix.tsx|main/frontend/src/components/integrity/IntegrityMatrix.tsx]] (`VERIFIED` — TS import ../../types)
- **IMPORTS** <- [[Files/Frontend/src/components/replay/ReplayAuditView.tsx|main/frontend/src/components/replay/ReplayAuditView.tsx]] (`VERIFIED` — TS import ../../types)
- **IMPORTS** <- [[Files/Frontend/src/components/trackside/ParticipantShelf.tsx|main/frontend/src/components/trackside/ParticipantShelf.tsx]] (`VERIFIED` — TS import ../../types)
- **IMPORTS** <- [[Files/Frontend/src/components/trackside/TacticalDrawer.tsx|main/frontend/src/components/trackside/TacticalDrawer.tsx]] (`VERIFIED` — TS import ../../types)
- **IMPORTS** <- [[Files/Frontend/src/data.ts|main/frontend/src/data.ts]] (`VERIFIED` — TS import ./types)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
