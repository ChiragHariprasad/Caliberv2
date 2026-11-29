---
file_id: F0309
path: main/frontend/src/api/integrity.ts
pre_move_path: frontend/src/api/integrity.ts
classification: MAIN
subsystem: Frontend Cockpit
category: Source
sha256: f708eaa86ec90df83ccf4be9718c9d3cdb7c518fa70b6bbf85a0d53aa02909bb
git_status: tracked
size_bytes: 5029
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/frontend/src/api/integrity.ts`

> **Summary:** Active React 19 + TypeScript Mission Control Cockpit

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0309` | VERIFIED |
| **Current Path** | `main/frontend/src/api/integrity.ts` | VERIFIED |
| **Pre-Move Path** | `frontend/src/api/integrity.ts` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Frontend]] (Frontend Cockpit) | VERIFIED |
| **Size** | 5,029 bytes | VERIFIED |
| **SHA-256** | `f708eaa86ec90df83ccf4be9718c9d3cdb7c518fa70b6bbf85a0d53aa02909bb` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active React 19 + TypeScript Mission Control Cockpit

## Architectural Role & Verified Behaviour

`api/integrity.ts` provides typed `fetch` helpers for `/api/integrity/*` endpoints (`fetchIntegritySummary`, `fetchLedgerStats`, `fetchContracts`, `fetchDecisions`, `fetchAllVerdicts`, `fetchVerdictHistory`, `fetchVerdictExplanation`, `fetchVerdictAsOf`, `verifyHashChains`, `fetchQuarantinedEvidence`, `runLabScenario`). Note that like `api.ts`, it omits `X-API-Key` / `Authorization` headers when backend auth is enabled.

- **Links:** [[Subsystems/Frontend]], [[Subsystems/Integrity Bridge]], [[Files/Backend/pulse/integrity/router.py]], [[Files/Frontend/src/components/replay/ReplayAuditView.tsx]]

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `fetchIntegritySummary`, `fetchLedgerStats`, `fetchContracts`, `fetchDecisions`, `fetchAllVerdicts`, `fetchVerdict`, `fetchVerdictHistory`, `fetchVerdictExplanation`, `fetchVerdictAsOf`, `verifyHashChains`, `fetchQuarantinedEvidence`, `runLabScenario`
- **External / Stdlib Packages:** None
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **CALLS_HTTP_API** -> [[Files/Backend/pulse/integrity/router.py|main/backend/pulse/integrity/router.py]] (`VERIFIED` — /api/integrity/* endpoints)
- **IMPORTS** -> [[Files/Frontend/src/types/calibre.ts|main/frontend/src/types/calibre.ts]] (`VERIFIED` — TS import ../types/calibre)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/Frontend/src/components/replay/ReplayAuditView.tsx|main/frontend/src/components/replay/ReplayAuditView.tsx]] (`VERIFIED` — TS import ../../api/integrity)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
