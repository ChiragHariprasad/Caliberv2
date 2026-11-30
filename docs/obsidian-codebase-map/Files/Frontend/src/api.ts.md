---
file_id: F0310
path: main/frontend/src/api.ts
pre_move_path: frontend/src/api.ts
classification: MAIN
subsystem: Frontend Cockpit
category: Source
sha256: 567b193cfbe7c5e02d948c1ade6e288dc1a76d659124668eff4cbc62b63f3a23
git_status: tracked
size_bytes: 13074
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/frontend/src/api.ts`

> **Summary:** Active React 19 + TypeScript Mission Control Cockpit

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0310` | VERIFIED |
| **Current Path** | `main/frontend/src/api.ts` | VERIFIED |
| **Pre-Move Path** | `frontend/src/api.ts` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Frontend]] (Frontend Cockpit) | VERIFIED |
| **Size** | 13,074 bytes | VERIFIED |
| **SHA-256** | `567b193cfbe7c5e02d948c1ade6e288dc1a76d659124668eff4cbc62b63f3a23` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active React 19 + TypeScript Mission Control Cockpit

## Architectural Role & Verified Behaviour

`api.ts` implements the typed `fetch` / `EventSource` client communicating with the FastAPI backend via Vite's `/api` dev proxy (to `http://localhost:8000`) or direct `VITE_API_BASE`.

- **Operational & Security Caveats:**
  - **Authentication Omission:** `api.ts` does NOT attach bearer tokens or `X-API-Key` headers by default; enabling `PULSE_API_KEY` on the backend without adding matching client headers causes `401 Unauthorized` responses from the SPA.
  - **Seek Timeout:** Replay seek requests use a `120s` timeout budget to accommodate full specialist recomputation over dense historical sessions.
- **Links:** [[Subsystems/Frontend]], [[Files/Frontend/src/App.tsx]], [[Files/Backend/pulse/api/router.py]], [[Files/Backend/pulse/api/security.py]]

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `loadSnapshot`, `fetchSessions`, `selectSession`, `fetchReplayStatus`, `startReplay`, `pauseReplay`, `resumeReplay`, `resetReplay`, `seekReplay`, `setReplaySpeed`, `requestReplayControl`, `fetchCircuitsList`, `fetchCircuit`, `fetchDriverTelemetry`, `fetchRaceControlNotices`, `fetchAgentsMetrics`, `fetchFindings`, `fetchPipelineStatus`, `fetchVerificationRuns`, `fetchVerificationRunDetail`
- **External / Stdlib Packages:** None
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **CALLS_HTTP_API** -> [[Files/Backend/pulse/api/router.py|main/backend/pulse/api/router.py]] (`VERIFIED` — /api/* fetch & EventSource endpoints)
- **IMPORTS** -> [[Files/Frontend/src/data.ts|main/frontend/src/data.ts]] (`VERIFIED` — TS import ./data)
- **IMPORTS** -> [[Files/Frontend/src/types.ts|main/frontend/src/types.ts]] (`VERIFIED` — TS import ./types)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/Frontend/src/App.tsx|main/frontend/src/App.tsx]] (`VERIFIED` — TS import ./api)
- **IMPORTS** <- [[Files/Frontend/src/components/DriverTelemetryModal.tsx|main/frontend/src/components/DriverTelemetryModal.tsx]] (`VERIFIED` — TS import ../api)
- **IMPORTS** <- [[Files/Frontend/src/components/PipelineLabView.tsx|main/frontend/src/components/PipelineLabView.tsx]] (`VERIFIED` — TS import ../api)
- **IMPORTS** <- [[Files/Frontend/src/components/agents/AgentsPipelineView.tsx|main/frontend/src/components/agents/AgentsPipelineView.tsx]] (`VERIFIED` — TS import ../../api)
- **IMPORTS** <- [[Files/Frontend/src/components/integrity/DecisionInspector.tsx|main/frontend/src/components/integrity/DecisionInspector.tsx]] (`VERIFIED` — TS import ../../api)
- **VALIDATES_API** <- [[Files/Root/CHANGELOG.md|CHANGELOG.md]] (`VERIFIED` — Path reference matching frontend/src/api\.ts)
- **VALIDATES_API** <- [[Files/Documentation/decisions/DECISION_LOG.md|docs/decisions/DECISION_LOG.md]] (`VERIFIED` — Path reference matching frontend/src/api\.ts)
- **VALIDATES_API** <- [[Files/Documentation/validation/VALIDATION_AND_BENCHMARKS.md|docs/validation/VALIDATION_AND_BENCHMARKS.md]] (`VERIFIED` — Path reference matching frontend/src/api\.ts)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
