---
file_id: F0311
path: main/frontend/src/App.tsx
pre_move_path: frontend/src/App.tsx
classification: MAIN
subsystem: Frontend Cockpit
category: Source
sha256: 770c5804dd823514760e3cb2a2dccf10d21d5acf39ea4110a70234ae84846b0b
git_status: tracked
size_bytes: 26146
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/frontend/src/App.tsx`

> **Summary:** Active React 19 + TypeScript Mission Control Cockpit

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0311` | VERIFIED |
| **Current Path** | `main/frontend/src/App.tsx` | VERIFIED |
| **Pre-Move Path** | `frontend/src/App.tsx` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Frontend]] (Frontend Cockpit) | VERIFIED |
| **Size** | 26,146 bytes | VERIFIED |
| **SHA-256** | `770c5804dd823514760e3cb2a2dccf10d21d5acf39ea4110a70234ae84846b0b` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active React 19 + TypeScript Mission Control Cockpit

## Architectural Role & Verified Behaviour

`App.tsx` is the root React 19 Mission Control shell coordinating session selection, live/replay mode state, SSE event streaming, and six primary operational views:

1. **Race Control / Command Overview** — `PulseTimeline`, `ImpactCard`, `MomentumChart`, `PitWindowCard`, `EvidenceDrawer`.
2. **Trackside Map (`TrackMap.tsx`)** — Interactive SVG circuit telemetry, driver markers, and `TacticalDrawer`.
3. **Agents Pipeline (`AgentsPipelineView.tsx`)** — Live view of Specialist Agents `01–06` and Fusion `05`.
4. **Integrity Matrix (`IntegrityMatrix.tsx`)** — SIA verdicts, `DecisionInspector`, and `ThresholdMarginGauge`.
5. **SIA Logic Lab (`SiaLogicLabView.tsx`)** — Formal algebraic views (`StateAlgebraTree`, `SuperpositionView`, `ContextualityDag`, `EntanglementGraph`).
6. **Live Timing (`LiveTimingView.tsx`)** — Real-time F1 SignalR ingestion monitor added in commit `d418732` (`/api/live/*`).
   Plus **Replay Audit (`ReplayAuditView.tsx`)** & `ReplayControls.tsx` for deterministic scrub/seek and `AssumptionsBar` displaying active heuristic assumptions.

- **Links:** [[Subsystems/Frontend]], [[Files/Frontend/src/api.ts]], [[Files/Frontend/src/components/live/LiveTimingView.tsx]]

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** None
- **External / Stdlib Packages:** `react`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Frontend/src/api.ts|main/frontend/src/api.ts]] (`VERIFIED` — TS import ./api)
- **IMPORTS** -> [[Files/Frontend/src/components/DriverTelemetryModal.tsx|main/frontend/src/components/DriverTelemetryModal.tsx]] (`VERIFIED` — TS import ./components/DriverTelemetryModal)
- **IMPORTS** -> [[Files/Frontend/src/components/EvidenceDrawer.tsx|main/frontend/src/components/EvidenceDrawer.tsx]] (`VERIFIED` — TS import ./components/EvidenceDrawer)
- **IMPORTS** -> [[Files/Frontend/src/components/ImpactCard.tsx|main/frontend/src/components/ImpactCard.tsx]] (`VERIFIED` — TS import ./components/ImpactCard)
- **IMPORTS** -> [[Files/Frontend/src/components/MomentumChart.tsx|main/frontend/src/components/MomentumChart.tsx]] (`VERIFIED` — TS import ./components/MomentumChart)
- **IMPORTS** -> [[Files/Frontend/src/components/PulseTimeline.tsx|main/frontend/src/components/PulseTimeline.tsx]] (`VERIFIED` — TS import ./components/PulseTimeline)
- **IMPORTS** -> [[Files/Frontend/src/components/ReplayControls.tsx|main/frontend/src/components/ReplayControls.tsx]] (`VERIFIED` — TS import ./components/ReplayControls)
- **IMPORTS** -> [[Files/Frontend/src/components/TrackMap.tsx|main/frontend/src/components/TrackMap.tsx]] (`VERIFIED` — TS import ./components/TrackMap)
- **IMPORTS** -> [[Files/Frontend/src/components/agents/AgentsPipelineView.tsx|main/frontend/src/components/agents/AgentsPipelineView.tsx]] (`VERIFIED` — TS import ./components/agents/AgentsPipelineView)
- **IMPORTS** -> [[Files/Frontend/src/components/icons.tsx|main/frontend/src/components/icons.tsx]] (`VERIFIED` — TS import ./components/icons)
- **IMPORTS** -> [[Files/Frontend/src/components/integrity/DecisionInspector.tsx|main/frontend/src/components/integrity/DecisionInspector.tsx]] (`VERIFIED` — TS import ./components/integrity/DecisionInspector)
- **IMPORTS** -> [[Files/Frontend/src/components/integrity/IntegrityMatrix.tsx|main/frontend/src/components/integrity/IntegrityMatrix.tsx]] (`VERIFIED` — TS import ./components/integrity/IntegrityMatrix)
- **IMPORTS** -> [[Files/Frontend/src/components/logic_lab/SiaLogicLabView.tsx|main/frontend/src/components/logic_lab/SiaLogicLabView.tsx]] (`VERIFIED` — TS import ./components/logic_lab/SiaLogicLabView)
- **IMPORTS** -> [[Files/Frontend/src/components/replay/ReplayAuditView.tsx|main/frontend/src/components/replay/ReplayAuditView.tsx]] (`VERIFIED` — TS import ./components/replay/ReplayAuditView)
- **IMPORTS** -> [[Files/Frontend/src/components/shell/AppHeader.tsx|main/frontend/src/components/shell/AppHeader.tsx]] (`VERIFIED` — TS import ./components/shell/AppHeader)
- **IMPORTS** -> [[Files/Frontend/src/components/shell/AssumptionsBar.tsx|main/frontend/src/components/shell/AssumptionsBar.tsx]] (`VERIFIED` — TS import ./components/shell/AssumptionsBar)
- **IMPORTS** -> [[Files/Frontend/src/components/trackside/ParticipantShelf.tsx|main/frontend/src/components/trackside/ParticipantShelf.tsx]] (`VERIFIED` — TS import ./components/trackside/ParticipantShelf)
- **IMPORTS** -> [[Files/Frontend/src/components/trackside/TacticalDrawer.tsx|main/frontend/src/components/trackside/TacticalDrawer.tsx]] (`VERIFIED` — TS import ./components/trackside/TacticalDrawer)
- **IMPORTS** -> [[Files/Frontend/src/data.ts|main/frontend/src/data.ts]] (`VERIFIED` — TS import ./data)
- **IMPORTS** -> [[Files/Frontend/src/types.ts|main/frontend/src/types.ts]] (`VERIFIED` — TS import ./types)
- **IMPORTS** -> [[Files/Frontend/src/types/calibre.ts|main/frontend/src/types/calibre.ts]] (`VERIFIED` — TS import ./types/calibre)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/Frontend/src/main.tsx|main/frontend/src/main.tsx]] (`VERIFIED` — TS import ./App)
- **SUPERSEDED_BY** <- [[Files/Legacy/historical_code/frontend_v1_components/AgentOperationsView.tsx|legacy/historical_code/frontend_v1_components/AgentOperationsView.tsx]] (`VERIFIED` — Zero importers; superseded by v2 cockpit views)
- **SUPERSEDED_BY** <- [[Files/Legacy/historical_code/frontend_v1_components/AtomViewer.tsx|legacy/historical_code/frontend_v1_components/AtomViewer.tsx]] (`VERIFIED` — Zero importers; superseded by v2 cockpit views)
- **SUPERSEDED_BY** <- [[Files/Legacy/historical_code/frontend_v1_components/BroadcastBanner.tsx|legacy/historical_code/frontend_v1_components/BroadcastBanner.tsx]] (`VERIFIED` — Zero importers; superseded by v2 cockpit views)
- **SUPERSEDED_BY** <- [[Files/Legacy/historical_code/frontend_v1_components/LeaderboardTable.tsx|legacy/historical_code/frontend_v1_components/LeaderboardTable.tsx]] (`VERIFIED` — Zero importers; superseded by v2 cockpit views)
- **SUPERSEDED_BY** <- [[Files/Legacy/historical_code/frontend_v1_components/RaceControlView.tsx|legacy/historical_code/frontend_v1_components/RaceControlView.tsx]] (`VERIFIED` — Zero importers; superseded by v2 cockpit views)
- **SUPERSEDED_BY** <- [[Files/Legacy/historical_code/frontend_v1_components/RequirementsTree.tsx|legacy/historical_code/frontend_v1_components/RequirementsTree.tsx]] (`VERIFIED` — Zero importers; superseded by v2 cockpit views)
- **SUPERSEDED_BY** <- [[Files/Legacy/historical_code/frontend_v1_components/TelemetryBar.tsx|legacy/historical_code/frontend_v1_components/TelemetryBar.tsx]] (`VERIFIED` — Zero importers; superseded by v2 cockpit views)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
