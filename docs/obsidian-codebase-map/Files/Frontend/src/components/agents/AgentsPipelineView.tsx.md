---
file_id: F0313
path: main/frontend/src/components/agents/AgentsPipelineView.tsx
pre_move_path: frontend/src/components/agents/AgentsPipelineView.tsx
classification: MAIN
subsystem: Frontend Cockpit
category: Source
sha256: a8bc8da1703f90c5124d5f3da8312828a345fac0530fb8988236480d3f075e7a
git_status: tracked
size_bytes: 57931
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/frontend/src/components/agents/AgentsPipelineView.tsx`

> **Summary:** Active React 19 + TypeScript Mission Control Cockpit

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0313` | VERIFIED |
| **Current Path** | `main/frontend/src/components/agents/AgentsPipelineView.tsx` | VERIFIED |
| **Pre-Move Path** | `frontend/src/components/agents/AgentsPipelineView.tsx` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Frontend]] (Frontend Cockpit) | VERIFIED |
| **Size** | 57,931 bytes | VERIFIED |
| **SHA-256** | `a8bc8da1703f90c5124d5f3da8312828a345fac0530fb8988236480d3f075e7a` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active React 19 + TypeScript Mission Control Cockpit

## Architectural Role & Verified Behaviour

`AgentsPipelineView.tsx` visualizes PULSE's specialist pipeline (`EventControlAgent` `01`, `TrackStateAgent` `02`, `VehicleResponseAgent` `03`, `TyreStrategyAgent` `04`, `IntegrityAgent` `06`, and `FusionAgent` `05`) along with per-agent verdict summaries and confidences.

- **Links:** [[Subsystems/Frontend]], [[Subsystems/Multi Agent System]], [[Files/Backend/pulse/agents/fusion.py]]

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `AgentsPipelineView`
- **External / Stdlib Packages:** `react`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Frontend/src/api.ts|main/frontend/src/api.ts]] (`VERIFIED` — TS import ../../api)
- **IMPORTS** -> [[Files/Frontend/src/components/PipelineLabView.tsx|main/frontend/src/components/PipelineLabView.tsx]] (`VERIFIED` — TS import ../PipelineLabView)
- **IMPORTS** -> [[Files/Frontend/src/components/icons.tsx|main/frontend/src/components/icons.tsx]] (`VERIFIED` — TS import ../icons)
- **IMPORTS** -> [[Files/Frontend/src/types.ts|main/frontend/src/types.ts]] (`VERIFIED` — TS import ../../types)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/Frontend/src/App.tsx|main/frontend/src/App.tsx]] (`VERIFIED` — TS import ./components/agents/AgentsPipelineView)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
