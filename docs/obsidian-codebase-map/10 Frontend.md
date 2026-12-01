---
title: Frontend
tags: [caliber, frontend, react, ui]
status: current
related: ["[[05 PULSE Backend]]", "[[12 Circuits]]", "[[08 SIA Engine]]"]
---

# Frontend (`main/frontend/`)

**TL;DR** — React 19 + Vite 6 + TypeScript (strict), no other runtime dependencies; `App.tsx` merges an initial snapshot, the SSE stream and two polling loops and renders six views. Narrative and screenshots: [10-frontend](../10-frontend.md).

## Files

| Path | Role | Backend endpoints used |
|---|---|---|
| `src/main.tsx` | mount | — |
| `src/App.tsx` | state, SSE callbacks, 2 s and 5 s polling, view switch, session change | `/snapshot`, `/replay/*`, `/live/state`, `/sessions/select`, `/circuit/{id}`, `/integrity/*` |
| `src/api.ts` | REST + SSE client (15 s timeout, seek 120 s; no API key) | most `/api/*`, `/api/stream` |
| `src/api/integrity.ts` | integrity client | `/api/integrity/*` |
| `src/data.ts` | offline fallback snapshot (hard-coded 20 drivers) | — |
| `src/types.ts`, `src/types/calibre.ts` | types (`PulseSnapshot`, `PulseView`, `SIAAssessment`, `HashAlgorithm`) | — |
| `src/components/TrackMap.tsx` | SVG circuit, cars by progress, 60 fps | `/circuit/{id}` |
| `src/components/trackside/ParticipantShelf.tsx`, `TacticalDrawer.tsx` | driver list, strategy drawer | snapshot |
| `src/components/ImpactCard.tsx`, `EvidenceDrawer.tsx`, `PitWindowCard.tsx`, `MomentumChart.tsx`, `PulseTimeline.tsx` | trackside panels | snapshot, SSE |
| `src/components/DriverTelemetryModal.tsx` | per-driver channels | `/telemetry/{n}` |
| `src/components/ReplayControls.tsx` | play/pause/reset/speed/seek | `/replay/*` |
| `src/components/live/LiveTimingView.tsx` | live timing tower | `/live/*`, SSE `LIVE_TIMING_UPDATED` |
| `src/components/integrity/IntegrityMatrix.tsx` | driver × contract grid; "ALL 13" reference catalogue (hard-coded) | `/integrity/verdicts`, `/contracts` |
| `src/components/integrity/DecisionInspector.tsx`, `ThresholdMarginGauge.tsx` | verdict detail, revisions, atoms | `/integrity/verdicts/{id}/history`, `/explain` |
| `src/components/logic_lab/SiaLogicLabView.tsx` + `SuperpositionView`, `EntanglementGraph`, `ContextualityDag`, `StateAlgebraTree` | SIA visualisations | verdicts, decisions, contracts |
| `src/components/agents/AgentsPipelineView.tsx`, `PipelineLabView.tsx` | runtime metrics, reference archetypes, topology, pipeline lab | `/agents/metrics`, `/findings`, `/pipeline/*` |
| `src/components/replay/ReplayAuditView.tsx` | chain verifier, as-of query, lab scenarios | `/integrity/verify`, `/as-of`, `/lab-scenario` |
| `src/components/shell/AppHeader.tsx`, `AssumptionsBar.tsx` | header, 13 session options, regime pill | `/sessions/select` |
| `src/components/shared/MonoHash.tsx`, `RegimePill.tsx`, `StateBadge.tsx`, `icons.tsx` | shared | — |
| `src/styles.css` | all styles (7,077 lines) | — |
| `vite.config.ts` | port 5173; proxy `/api` → `127.0.0.1:8000` | — |

## View routing

```mermaid
flowchart LR
    H["AppHeader tabs"] --> T["TRACKSIDE"]
    H --> L["LIVE_TIMING"]
    H --> I["INTEGRITY_BOARD"]
    H --> S["SIA_LOGIC_LAB"]
    H --> A["AGENTS_PIPELINE"]
    H --> R["REPLAY_AUDIT"]
```

*How to read:* `activeView` in `App.tsx` selects exactly one of six subtrees [Code].

## Known UI caveats

- Controls cannot authenticate (no API key header).
- LAB captures labelled "[Historical]"; "Live CAN-Bus" and "never synthetic" copy on synthetic data (DEF-09).
- Car positions are illustrative on replays → [[12 Circuits]].
- No component tests; Playwright scripts in `main/scripts/` → [[13 Tests and Validation]].
