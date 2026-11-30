---
file_id: F0317
path: main/frontend/src/components/icons.tsx
pre_move_path: frontend/src/components/icons.tsx
classification: MAIN
subsystem: Frontend Cockpit
category: Source
sha256: dfbc684fe69a63314f52aba93736b01a5225fa0a234917d981b4d7b6ddc27a6d
git_status: tracked
size_bytes: 16600
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/frontend/src/components/icons.tsx`

> **Summary:** Active React 19 + TypeScript Mission Control Cockpit

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0317` | VERIFIED |
| **Current Path** | `main/frontend/src/components/icons.tsx` | VERIFIED |
| **Pre-Move Path** | `frontend/src/components/icons.tsx` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Frontend]] (Frontend Cockpit) | VERIFIED |
| **Size** | 16,600 bytes | VERIFIED |
| **SHA-256** | `dfbc684fe69a63314f52aba93736b01a5225fa0a234917d981b4d7b6ddc27a6d` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active React 19 + TypeScript Mission Control Cockpit

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `PlayIcon`, `PauseIcon`, `ResetIcon`, `SpeedIcon`, `FlagIcon`, `ShieldIcon`, `CloudRainIcon`, `CarIcon`, `CircleDotIcon`, `BrainIcon`, `ClockIcon`, `ZapIcon`, `MapPinIcon`, `RefreshIcon`, `AlertTriangleIcon`, `ScaleIcon`, `ChartLineIcon`, `BarChartIcon`, `FlaskIcon`, `LightbulbIcon`
- **External / Stdlib Packages:** `react`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- None recorded by static/runtime verification.

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/Frontend/src/App.tsx|main/frontend/src/App.tsx]] (`VERIFIED` — TS import ./components/icons)
- **IMPORTS** <- [[Files/Frontend/src/components/DriverTelemetryModal.tsx|main/frontend/src/components/DriverTelemetryModal.tsx]] (`VERIFIED` — TS import ./icons)
- **IMPORTS** <- [[Files/Frontend/src/components/EvidenceDrawer.tsx|main/frontend/src/components/EvidenceDrawer.tsx]] (`VERIFIED` — TS import ./icons)
- **IMPORTS** <- [[Files/Frontend/src/components/ImpactCard.tsx|main/frontend/src/components/ImpactCard.tsx]] (`VERIFIED` — TS import ./icons)
- **IMPORTS** <- [[Files/Frontend/src/components/PipelineLabView.tsx|main/frontend/src/components/PipelineLabView.tsx]] (`VERIFIED` — TS import ./icons)
- **IMPORTS** <- [[Files/Frontend/src/components/PitWindowCard.tsx|main/frontend/src/components/PitWindowCard.tsx]] (`VERIFIED` — TS import ./icons)
- **IMPORTS** <- [[Files/Frontend/src/components/ReplayControls.tsx|main/frontend/src/components/ReplayControls.tsx]] (`VERIFIED` — TS import ./icons)
- **IMPORTS** <- [[Files/Frontend/src/components/TrackMap.tsx|main/frontend/src/components/TrackMap.tsx]] (`VERIFIED` — TS import ./icons)
- **IMPORTS** <- [[Files/Frontend/src/components/agents/AgentsPipelineView.tsx|main/frontend/src/components/agents/AgentsPipelineView.tsx]] (`VERIFIED` — TS import ../icons)
- **IMPORTS** <- [[Files/Frontend/src/components/integrity/DecisionInspector.tsx|main/frontend/src/components/integrity/DecisionInspector.tsx]] (`VERIFIED` — TS import ../icons)
- **IMPORTS** <- [[Files/Frontend/src/components/integrity/IntegrityMatrix.tsx|main/frontend/src/components/integrity/IntegrityMatrix.tsx]] (`VERIFIED` — TS import ../icons)
- **IMPORTS** <- [[Files/Frontend/src/components/logic_lab/ContextualityDag.tsx|main/frontend/src/components/logic_lab/ContextualityDag.tsx]] (`VERIFIED` — TS import ../icons)
- **IMPORTS** <- [[Files/Frontend/src/components/logic_lab/EntanglementGraph.tsx|main/frontend/src/components/logic_lab/EntanglementGraph.tsx]] (`VERIFIED` — TS import ../icons)
- **IMPORTS** <- [[Files/Frontend/src/components/logic_lab/StateAlgebraTree.tsx|main/frontend/src/components/logic_lab/StateAlgebraTree.tsx]] (`VERIFIED` — TS import ../icons)
- **IMPORTS** <- [[Files/Frontend/src/components/logic_lab/SuperpositionView.tsx|main/frontend/src/components/logic_lab/SuperpositionView.tsx]] (`VERIFIED` — TS import ../icons)
- **IMPORTS** <- [[Files/Frontend/src/components/replay/ReplayAuditView.tsx|main/frontend/src/components/replay/ReplayAuditView.tsx]] (`VERIFIED` — TS import ../icons)
- **IMPORTS** <- [[Files/Frontend/src/components/shared/StateBadge.tsx|main/frontend/src/components/shared/StateBadge.tsx]] (`VERIFIED` — TS import ../icons)
- **IMPORTS** <- [[Files/Frontend/src/components/shell/AppHeader.tsx|main/frontend/src/components/shell/AppHeader.tsx]] (`VERIFIED` — TS import ../icons)
- **IMPORTS** <- [[Files/Frontend/src/components/shell/AssumptionsBar.tsx|main/frontend/src/components/shell/AssumptionsBar.tsx]] (`VERIFIED` — TS import ../icons)
- **IMPORTS** <- [[Files/Frontend/src/components/trackside/ParticipantShelf.tsx|main/frontend/src/components/trackside/ParticipantShelf.tsx]] (`VERIFIED` — TS import ../icons)
- **IMPORTS** <- [[Files/Frontend/src/components/trackside/TacticalDrawer.tsx|main/frontend/src/components/trackside/TacticalDrawer.tsx]] (`VERIFIED` — TS import ../icons)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
