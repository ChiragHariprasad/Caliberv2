# Frontend: Cockpit State, API Boundary, and Evidence Presentation

The frontend is a React/Vite cockpit under `main/frontend/src/`. Its job is to present the current PULSE projection and audit/integrity views, not to recompute the pipeline. The authoritative operational state remains on the backend; the browser holds view state and applies REST/SSE payloads. [A-FE-01, A-PULSE-06]

## Component architecture

`App.tsx` is the composition point. It owns the current snapshot, backend-connection state, active view, selected circuit/session/driver, replay/live status, and SIA contract/decision/verdict inspection state. It renders shared shell controls and switches among major views such as trackside, replay audit, agents/pipeline, integrity/decision inspector, SIA logic lab, and live timing. [A-FE-01, A-FE-02]

| Layer | Representative components | Responsibility |
|---|---|---|
| Shell | `AppHeader`, `AssumptionsBar` | Session/view context, status, caveats and shared navigation. |
| Trackside | `TrackMap`, `ParticipantShelf`, `TacticalDrawer`, impact/timeline/chart cards | Current race-oriented operational presentation. |
| Replay | `ReplayControls`, `ReplayAuditView` | Start/pause/reset/seek/speed and audit inspection. |
| Agent operations | `AgentsPipelineView` | Agent metrics, findings/topology/diagnostics. |
| Integrity | `IntegrityMatrix`, `DecisionInspector`, `SiaLogicLabView` | Contracts, decision state/history/witness explanation and controlled scenarios. |
| Live | `LiveTimingView` | Live-source status/presentation. |
| Client boundary | `api.ts`, `types.ts`, `types/calibre.ts` | Typed fetch/post/SSE translation and data shapes. |

## Initial load, fallback, and continuous updates

`loadSnapshot()` first requests `/api/snapshot`. If it receives a usable snapshot with drivers, it uses it. Otherwise it fetches focused session/driver/timeline/assessment/strategy/track/race-control slices in parallel. If neither path establishes a connection, it returns `fallbackSnapshot` and `connected: false`. This is a presentation-resilience feature, not permission to treat fallback values as real session evidence. [A-FE-01]

`connectEventStream()` opens `/api/stream` and dispatches typed event handlers. `App` merges snapshot, session, driver, telemetry, track, race-control, replay-status, live-status, finding, and impact-assessment updates into state. It separately polls SIA contracts/decisions/verdicts at a five-second interval. The client therefore mixes push delivery for operational changes with periodic pull for integrity inspection. [A-FE-01]

```mermaid
flowchart LR
  UI[React views] -->|GET/POST| API[FastAPI /api]
  API --> Store[StateStore read models]
  Store -->|SSE typed updates| UI
  UI -->|poll 5s| Integrity[Integrity routes]
  Integrity --> SIA[SIA engine/index]
```

## Control path and security caveat

The client exposes helpers for session selection; replay start/pause/resume/reset/seek/speed; live start/stop; and other focused reads. `postJson()` only sends JSON/Accept headers. Backend mutation routes can require the control API key, but the client has no full end-user sign-in/token management flow visible in this code. A deployment that enables control authentication must account for that configuration/UI relationship rather than assuming an interactive user is authenticated. [A-FE-01, A-PULSE-10]

## Evidence presentation rules

The frontend displays values that have different epistemic meanings:

- a raw/source-aware observation from a projection;
- a specialist finding with uncertainty/status;
- a fused PULSE assessment;
- an SIA integrity assessment with witnesses/revision history;
- fallback or no-data UI state.

Do not make them look identical. A developer changing a component should preserve source/quality/uncertainty where the API supplies it, avoid calling a provisional SIA status “verified truth,” and make no-session/offline state visible. The code already maintains concepts like connection state, assumptions bar, and dedicated evidence/inspector views that support this discipline. [A-FE-01, A-PULSE-02, A-PULSE-08]

## Failure and recovery behaviour

Fetch helpers use an `AbortController` timeout and return `null` on failed HTTP/parse/abort. The UI can fall back, mark reconnection status, and react to subsequent SSE events. This avoids a client crash but can make stale data a UX risk: use `connected`, last-updated indicators, session IDs, and status views before acting on an apparent value. The code does not establish a complete offline cache/conflict-resolution architecture. [A-FE-01, E-OPEN-02]

## Worked example: from assessment to impact card

When SSE delivers an impact assessment, `App` removes the same assessment ID from its prior list, interprets summary/conflict/range fields for display orientation, maps it into frontend card shape, and updates snapshot state. The assessment is therefore presented by the client but originated in PULSE fusion. If a developer needs to change the apparent impact, they should first inspect the server-side `Assessment` payload, fusion conditions, and uncertainty fields—not patch the browser's presentation heuristic without documenting that it is display logic. [A-FE-01, A-PULSE-02, A-PULSE-07]

## What to test when editing the frontend

Test initial snapshot success, focused-endpoint fallback, null/error response, session switch, replay controls, SSE reconnection/typed update handling, no-session empty state, integrity polling/display, and the optional control-auth deployment condition. Browser-validation evidence and frontend build records are retained in the repository, but treat them as dated test evidence, not a substitute for inspecting the live API contract. [B-E2E-01]

**After this chapter, an owner should be able to explain which state belongs in the browser, which belongs in `StateStore`, and why a dashboard card is never stronger evidence than the API payload and its upstream provenance.**
