# 10 — Frontend: the React Cockpit

> **Terms.** *React* is a JavaScript UI library; *Vite* is the development server/bundler; *TypeScript* adds static types. A *view* is a top-level screen; a *component* is a reusable piece of UI.

---

## 1. What it is and why it exists

`main/frontend/` is a single-page application that visualises race state, agent findings, fused assessments and integrity verdicts, and drives replay and live controls [Code: `main/frontend/src/App.tsx`]. Stack: React ^19, Vite ^6, TypeScript ^5.7 in strict mode, with **no other runtime dependencies** — no chart or map library; every graphic is hand-drawn SVG, and styling is a single 7,077-line `styles.css` [Code: `package.json`, `src/`]. The development server runs on port 5173 and proxies `/api` to `http://127.0.0.1:8000` [Code: `vite.config.ts`].

---

## 2. Data flow into the browser

```mermaid
flowchart LR
    API["REST - /api/snapshot and slices"] --> APP["App.tsx state"]
    SSE["SSE - /api/stream typed events"] --> APP
    POLL2["Poll every 2 s - replay status and snapshot"] --> APP
    POLL5["Poll every 5 s - contracts, decisions, verdicts"] --> APP
    GEO["GET /api/circuit/id"] --> APP
    FALL["data.ts fallbackSnapshot"] --> APP
    APP --> V1["Trackside"]
    APP --> V2["Live F1 Timing"]
    APP --> V3["Integrity Board"]
    APP --> V4["SIA Logic Lab"]
    APP --> V5["Agents and Pipeline"]
    APP --> V6["Replay and Audit"]
```

*Figure 1 — Where the UI's data comes from.* **How to read it:** the top-level `App` component merges four inputs — an initial snapshot (or, if the backend is unreachable, a hard-coded fallback grid of 20 drivers), the SSE stream, and two polling loops — and passes slices to six views.

Key behaviours [Code: `src/App.tsx`, `src/api.ts`]:

- `loadSnapshot()` tries `/api/snapshot`; if that fails it fetches individual slices; if all fail it shows `fallbackSnapshot` and marks the connection as down.
- `connectEventStream()` opens `EventSource('/api/stream')`, registers a listener per typed event, and on error reconnects after 2 s, passing the last seen event ID as `?last_event_id=`.
- Requests time out after 15 s, except seek (120 s, introduced after cold seeks exceeded the previous 45 s limit) [Code; Doc: PULSE-ADR-017].
- POST requests do **not** include an API key ([09](09-api-and-security.md) §4.3).

---

## 3. The six views

| View (`PulseView`) | Main components | Backend data | Screenshot |
|---|---|---|---|
| `TRACKSIDE` | `TrackMap`, `ParticipantShelf`, `TacticalDrawer` + `PitWindowCard`, `ImpactCard` feed → `EvidenceDrawer`, `MomentumChart`, `PulseTimeline`, `DriverTelemetryModal`, `AssumptionsBar`, `ReplayControls` | snapshot, SSE driver/session/telemetry/assessment events, `/api/telemetry/{n}`, `/api/circuit/{id}` | [01](screenshots/01_trackside_mission_control.png), [02](screenshots/02_trackside_tactical_drawer.png), [03](screenshots/03_trackside_consequence_feed.png), [04](screenshots/04_driver_telemetry_modal.png), [05](screenshots/05_tactical_evidence_drawer.png) |
| `LIVE_TIMING` | `LiveTimingView` (timing tower, race control, raw streams, start/stop) | `/api/live/*`, SSE `LIVE_TIMING_UPDATED` | — |
| `INTEGRITY_BOARD` | `IntegrityMatrix` (driver × contract grid), `DecisionInspector` (+ `ThresholdMarginGauge`, `StateBadge`) | `/api/integrity/contracts, decisions, verdicts, verdicts/{id}/history, explain` | [06](screenshots/06_integrity_board_matrix.png), [07](screenshots/07_decision_inspector_atoms.png), [08](screenshots/08_decision_inspector_crypto_revisions.png) |
| `SIA_LOGIC_LAB` | `SiaLogicLabView` with tabs Envelope (`SuperpositionView`), Provenance (`EntanglementGraph`), Contextuality (`ContextualityDag`), Evaluator (`StateAlgebraTree`) | verdicts, decisions, contracts | [09](screenshots/09_sia_logic_lab_superposition.png), [10](screenshots/10_sia_logic_lab_entanglement_graph.png), [11](screenshots/11_sia_logic_lab_contextuality_dag.png), [12](screenshots/12_sia_logic_lab_state_algebra_tree.png) |
| `AGENTS_PIPELINE` | `AgentsPipelineView` tabs Runtime, Target Archetypes, Topology, Pipeline Lab (`PipelineLabView`) | `/api/agents/metrics`, `/api/findings`, `/api/pipeline/*` | [13](screenshots/13_agents_pipeline_runtime.png), [14](screenshots/14_agents_pipeline_findings_drawer.png), [15](screenshots/15_agents_pipeline_target_archetypes.png), [16](screenshots/16_agents_pipeline_topology.png) |
| `REPLAY_AUDIT` | `ReplayAuditView` tabs Verifier (hash-chain verification, `MonoHash`), As-of Query, Lab Scenarios | `/api/integrity/verify, verdicts/{id}/history, verdicts/{id}/as-of, lab-scenario` | [17](screenshots/17_replay_audit_verifier.png), [18](screenshots/18_replay_audit_as_of_query.png), [19](screenshots/19_replay_audit_scenarios_lab.png) |

Other screenshots: [20 Abu Dhabi session](screenshots/20_historical_abu_dhabi_controversy.png), [21 Silverstone replay](screenshots/21_historical_silverstone_replay.png), [22 Suzuka preview empty state](screenshots/22_preview_suzuka_empty_state.png). Screenshots were captured during earlier validation runs and may differ slightly from the current code.

### 3.1 How the track map places cars

`TrackMap` builds an arc-length index of the circuit centreline and places each car at its `progress` value (fraction of a lap), animating at 60 frames per second with `requestAnimationFrame`. If `progress` is missing it uses `1 − (position − 1) × 0.045` [Code: `TrackMap.tsx`]. On replay sessions `progress` itself is computed by the backend from lap number and position with a fixed formula, so the map shows an **illustrative ordering**, not measured car locations ([11](11-data-captures-and-circuits.md) §5).

### 3.2 What the integrity visualisations show

The Logic Lab components draw real fields of a verdict: the envelope (lower/upper/alternatives), the origin dependency graph and corroboration depth, the formula tree folded over role states, and witness/timeline context [Code: component props are `SIAAssessment`, `DecisionInstance`, `ContractDefinition`]. The names ("superposition", "entanglement", "contextuality") are metaphors; the engine's own docstring describes the semantics as classical and deterministic [Code: `sia_core/algebra.py`].

### 3.3 Reference content shown in the UI

- The Integrity Board's "ALL 13" mode lists CALIBRE's C01–C13 library contracts from a hard-coded array; only five contracts run at runtime [Code: `IntegrityMatrix.tsx`].
- The Agents "Target Archetypes" tab describes CALIBRE's A1–A5 reference agents, which do not run in PULSE [Code: `AgentsPipelineView.tsx`].
- The session selector labels the eight LAB captures "[Historical]" although the backend classifies them as lab/synthetic [Code: `shell/AppHeader.tsx` vs `sessions/registry.py`].
- `ParticipantShelf` says "Live CAN-Bus & Transponder Streams" and the telemetry modal says channels are "strictly never synthetic", even on synthetic and lab sessions (Phase K DEF-09, still present) [Code].

---

## 4. Design decisions and alternatives

- **No UI libraries** (charts, maps, state management): keeps the bundle small and avoids dependency drift, at the cost of a very large hand-written CSS file and custom SVG code [Inferred: `package.json` has only React].
- **SSE plus polling**: SSE delivers granular updates; polling every 2 s and 5 s protects against missed events or stalled streams [Code]. Alternative: rely on SSE resume alone, or WebSockets.
- **Fallback snapshot**: the UI never renders empty, but an offline UI can look like live data — the connection indicator is the only cue [Code: `data.ts`, `App.tsx`].

## 5. Evidence

Browser automation scripts (Playwright) under `main/scripts/` (`verify_cockpit_browser.py`, `verify_e2e_streaming_browser.py`, `run_browser_system_validation.py`, `capture_ui_screenshots.py`, `verify_subsecond_smoothness.py`, `verify_suzuka_and_realtime_movement.py`); a test checks that captured screenshots exist and that the frontend contains no emoji [Code: `tests/test_browser_cockpit.py`, `test_phase4_2_streaming.py::test_19_zero_emojis_in_frontend`]. There are no unit tests for React components. The Phase K audit records a layout overlap at 1600×1000 (DEF-09) [Doc].

## 6. Limitations

No API-key support; no component tests; provenance wording inconsistencies; large monolithic CSS; positions are illustrative on non-live sessions; the fallback grid can mislead when the backend is down.
