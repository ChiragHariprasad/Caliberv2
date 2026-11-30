---
file_id: F0346
path: main/frontend/src/data.ts
pre_move_path: frontend/src/data.ts
classification: MAIN
subsystem: Frontend Cockpit
category: Source
sha256: 27f6c53c93328ab6faff737e276daddb19e27460df100bf6f073ae2bde702b78
git_status: tracked
size_bytes: 18141
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/frontend/src/data.ts`

> **Summary:** Active React 19 + TypeScript Mission Control Cockpit

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0346` | VERIFIED |
| **Current Path** | `main/frontend/src/data.ts` | VERIFIED |
| **Pre-Move Path** | `frontend/src/data.ts` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Frontend]] (Frontend Cockpit) | VERIFIED |
| **Size** | 18,141 bytes | VERIFIED |
| **SHA-256** | `27f6c53c93328ab6faff737e276daddb19e27460df100bf6f073ae2bde702b78` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active React 19 + TypeScript Mission Control Cockpit

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `fallbackSnapshot`
- **External / Stdlib Packages:** None
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Frontend/src/types.ts|main/frontend/src/types.ts]] (`VERIFIED` — TS import ./types)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/Frontend/src/App.tsx|main/frontend/src/App.tsx]] (`VERIFIED` — TS import ./data)
- **IMPORTS** <- [[Files/Frontend/src/api.ts|main/frontend/src/api.ts]] (`VERIFIED` — TS import ./data)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
