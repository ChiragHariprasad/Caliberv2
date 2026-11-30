---
subsystem: Frontend
package: main/frontend/
file_count: 51
tags:
  - subsystem
---

# Frontend

> React 19 + TypeScript 6-view Mission Control Cockpit (`Trackside`, `Live F1 Timing`, `Integrity Board`, `SIA Logic Lab`, `Agents & Pipeline`, `Replay & Audit`) + standalone `f1_ui.py` HTML viewer.

- **Canonical Location:** `main/frontend/` (+ root `f1_ui.py`)
- **Total Mapped Artifacts:** 51 ({'MAIN': 44, 'LEGACY': 7})
- **Navigation:** [[00 - Start Here]] · [[02 - System Architecture]] · [[Canvas/Frontend Component Graph.canvas]]

## Architecture & Known UI Boundaries

- **6 Primary Views:** Managed by `activeView: PulseView` in [[Files/Frontend/src/App.tsx|App.tsx]] (comments in `AppHeader.tsx` still mention `5 views`).
- **Live SignalR Tab (`d418732`):** [[Files/Frontend/src/components/live/LiveTimingView.tsx|LiveTimingView.tsx]] polls `/api/live/{status,state}` and subscribes to `LIVE_TIMING_UPDATED` SSE updates.
- **Auth & Layout Caveats:** `postJson()` in [[Files/Frontend/src/api.ts|api.ts]] does not attach `X-PULSE-API-Key` automatically (requires loopback `PULSE_REQUIRE_CONTROL_AUTH=false` or reverse-proxy injection); `SessionInfo` status union in `types.ts` lacks `'AVAILABLE_LIVE'`; Phase K observed header `#circuit-select` overlap over `Replay & Audit` at `1600x1000`.

## Component Inventory

| File Note | Classification | Category | Size |
|---|---|---|---|
| [[Files/Frontend/index.html|main/frontend/index.html]] | `MAIN` | Config | 778 B |
| [[Files/Frontend/package-lock.json|main/frontend/package-lock.json]] | `MAIN` | Config | 61,254 B |
| [[Files/Frontend/package.json|main/frontend/package.json]] | `MAIN` | Config | 524 B |
| [[Files/Frontend/src/api/integrity.ts|main/frontend/src/api/integrity.ts]] | `MAIN` | Source | 5,029 B |
| [[Files/Frontend/src/api.ts|main/frontend/src/api.ts]] | `MAIN` | Source | 13,074 B |
| [[Files/Frontend/src/App.tsx|main/frontend/src/App.tsx]] | `MAIN` | Source | 26,146 B |
| [[Files/Legacy/historical_code/frontend_v1_components/AgentOperationsView.tsx|legacy/historical_code/frontend_v1_components/AgentOperationsView.tsx]] | `LEGACY` | Legacy UI Component | 10,950 B |
| [[Files/Frontend/src/components/agents/AgentsPipelineView.tsx|main/frontend/src/components/agents/AgentsPipelineView.tsx]] | `MAIN` | Source | 57,931 B |
| [[Files/Legacy/historical_code/frontend_v1_components/BroadcastBanner.tsx|legacy/historical_code/frontend_v1_components/BroadcastBanner.tsx]] | `LEGACY` | Legacy UI Component | 5,981 B |
| [[Files/Frontend/src/components/DriverTelemetryModal.tsx|main/frontend/src/components/DriverTelemetryModal.tsx]] | `MAIN` | Source | 10,225 B |
| [[Files/Frontend/src/components/EvidenceDrawer.tsx|main/frontend/src/components/EvidenceDrawer.tsx]] | `MAIN` | Source | 4,634 B |
| [[Files/Frontend/src/components/icons.tsx|main/frontend/src/components/icons.tsx]] | `MAIN` | Source | 16,600 B |
| [[Files/Frontend/src/components/ImpactCard.tsx|main/frontend/src/components/ImpactCard.tsx]] | `MAIN` | Source | 2,322 B |
| [[Files/Legacy/historical_code/frontend_v1_components/AtomViewer.tsx|legacy/historical_code/frontend_v1_components/AtomViewer.tsx]] | `LEGACY` | Legacy UI Component | 6,798 B |
| [[Files/Frontend/src/components/integrity/DecisionInspector.tsx|main/frontend/src/components/integrity/DecisionInspector.tsx]] | `MAIN` | Source | 23,204 B |
| [[Files/Frontend/src/components/integrity/IntegrityMatrix.tsx|main/frontend/src/components/integrity/IntegrityMatrix.tsx]] | `MAIN` | Source | 29,426 B |
| [[Files/Legacy/historical_code/frontend_v1_components/RequirementsTree.tsx|legacy/historical_code/frontend_v1_components/RequirementsTree.tsx]] | `LEGACY` | Legacy UI Component | 4,580 B |
| [[Files/Frontend/src/components/integrity/ThresholdMarginGauge.tsx|main/frontend/src/components/integrity/ThresholdMarginGauge.tsx]] | `MAIN` | Source | 4,075 B |
| [[Files/Frontend/src/components/live/LiveTimingView.tsx|main/frontend/src/components/live/LiveTimingView.tsx]] | `MAIN` | Source | 13,321 B |
| [[Files/Legacy/historical_code/frontend_v1_components/LeaderboardTable.tsx|legacy/historical_code/frontend_v1_components/LeaderboardTable.tsx]] | `LEGACY` | Legacy UI Component | 7,748 B |
| [[Files/Root/f1_ui.py|f1_ui.py]] | `MAIN` | Root Standalone Viewer (:8000) | 16,373 B |
| [[Files/Frontend/src/components/logic_lab/ContextualityDag.tsx|main/frontend/src/components/logic_lab/ContextualityDag.tsx]] | `MAIN` | Source | 12,933 B |
| [[Files/Frontend/src/components/logic_lab/EntanglementGraph.tsx|main/frontend/src/components/logic_lab/EntanglementGraph.tsx]] | `MAIN` | Source | 19,007 B |
| [[Files/Frontend/src/components/logic_lab/SiaLogicLabView.tsx|main/frontend/src/components/logic_lab/SiaLogicLabView.tsx]] | `MAIN` | Source | 10,302 B |
| [[Files/Frontend/src/components/logic_lab/StateAlgebraTree.tsx|main/frontend/src/components/logic_lab/StateAlgebraTree.tsx]] | `MAIN` | Source | 17,461 B |
| [[Files/Frontend/src/components/logic_lab/SuperpositionView.tsx|main/frontend/src/components/logic_lab/SuperpositionView.tsx]] | `MAIN` | Source | 12,521 B |
| [[Files/Frontend/src/components/MomentumChart.tsx|main/frontend/src/components/MomentumChart.tsx]] | `MAIN` | Source | 4,673 B |
| [[Files/Frontend/src/components/PipelineLabView.tsx|main/frontend/src/components/PipelineLabView.tsx]] | `MAIN` | Source | 12,920 B |
| [[Files/Frontend/src/components/PitWindowCard.tsx|main/frontend/src/components/PitWindowCard.tsx]] | `MAIN` | Source | 5,086 B |
| [[Files/Frontend/src/components/PulseTimeline.tsx|main/frontend/src/components/PulseTimeline.tsx]] | `MAIN` | Source | 1,129 B |
| [[Files/Legacy/historical_code/frontend_v1_components/RaceControlView.tsx|legacy/historical_code/frontend_v1_components/RaceControlView.tsx]] | `LEGACY` | Legacy UI Component | 7,933 B |
| [[Files/Frontend/src/components/replay/ReplayAuditView.tsx|main/frontend/src/components/replay/ReplayAuditView.tsx]] | `MAIN` | Source | 46,262 B |
| [[Files/Frontend/src/components/ReplayControls.tsx|main/frontend/src/components/ReplayControls.tsx]] | `MAIN` | Source | 7,029 B |
| [[Files/Frontend/src/components/shared/MonoHash.tsx|main/frontend/src/components/shared/MonoHash.tsx]] | `MAIN` | Source | 2,237 B |
| [[Files/Frontend/src/components/shared/RegimePill.tsx|main/frontend/src/components/shared/RegimePill.tsx]] | `MAIN` | Source | 2,326 B |
| [[Files/Frontend/src/components/shared/StateBadge.tsx|main/frontend/src/components/shared/StateBadge.tsx]] | `MAIN` | Source | 2,508 B |
| [[Files/Legacy/historical_code/frontend_v1_components/TelemetryBar.tsx|legacy/historical_code/frontend_v1_components/TelemetryBar.tsx]] | `LEGACY` | Legacy UI Component | 1,028 B |
| [[Files/Frontend/src/components/shell/AppHeader.tsx|main/frontend/src/components/shell/AppHeader.tsx]] | `MAIN` | Source | 8,473 B |
| [[Files/Frontend/src/components/shell/AssumptionsBar.tsx|main/frontend/src/components/shell/AssumptionsBar.tsx]] | `MAIN` | Source | 1,641 B |
| [[Files/Frontend/src/components/TrackMap.tsx|main/frontend/src/components/TrackMap.tsx]] | `MAIN` | Source | 31,941 B |
| [[Files/Frontend/src/components/trackside/ParticipantShelf.tsx|main/frontend/src/components/trackside/ParticipantShelf.tsx]] | `MAIN` | Source | 8,552 B |
| [[Files/Frontend/src/components/trackside/TacticalDrawer.tsx|main/frontend/src/components/trackside/TacticalDrawer.tsx]] | `MAIN` | Source | 2,853 B |
| [[Files/Frontend/src/data.ts|main/frontend/src/data.ts]] | `MAIN` | Source | 18,141 B |
| [[Files/Frontend/src/main.tsx|main/frontend/src/main.tsx]] | `MAIN` | Source | 232 B |
| [[Files/Frontend/src/styles.css|main/frontend/src/styles.css]] | `MAIN` | Stylesheet | 128,736 B |
| [[Files/Frontend/src/types/calibre.ts|main/frontend/src/types/calibre.ts]] | `MAIN` | Source | 10,043 B |
| [[Files/Frontend/src/types.ts|main/frontend/src/types.ts]] | `MAIN` | Source | 8,222 B |
| [[Files/Frontend/tsconfig.app.json|main/frontend/tsconfig.app.json]] | `MAIN` | Config | 638 B |
| [[Files/Frontend/tsconfig.json|main/frontend/tsconfig.json]] | `MAIN` | Config | 119 B |
| [[Files/Frontend/tsconfig.node.json|main/frontend/tsconfig.node.json]] | `MAIN` | Config | 393 B |
| [[Files/Frontend/vite.config.ts|main/frontend/vite.config.ts]] | `MAIN` | Config | 431 B |
