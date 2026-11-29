---
file_id: F0335
path: main/frontend/src/components/replay/ReplayAuditView.tsx
pre_move_path: frontend/src/components/replay/ReplayAuditView.tsx
classification: MAIN
subsystem: Frontend Cockpit
category: Source
sha256: 7cdfe10e7b80b047024ad0ad333e2476eed1fe2c1ea764b5032bd8e472809455
git_status: tracked
size_bytes: 46262
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/frontend/src/components/replay/ReplayAuditView.tsx`

> **Summary:** Active React 19 + TypeScript Mission Control Cockpit

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0335` | VERIFIED |
| **Current Path** | `main/frontend/src/components/replay/ReplayAuditView.tsx` | VERIFIED |
| **Pre-Move Path** | `frontend/src/components/replay/ReplayAuditView.tsx` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Frontend]] (Frontend Cockpit) | VERIFIED |
| **Size** | 46,262 bytes | VERIFIED |
| **SHA-256** | `7cdfe10e7b80b047024ad0ad333e2476eed1fe2c1ea764b5032bd8e472809455` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active React 19 + TypeScript Mission Control Cockpit

## Architectural Role & Verified Behaviour

`ReplayAuditView.tsx` pairs replay timeline scrubbing (`ReplayControls.tsx`) with SIA verdict / WAL audit trails so operators can inspect exact historical state reconstructions per lap/tick across all `13` catalogued sessions.

- **Links:** [[Subsystems/Frontend]], [[Subsystems/Replay Architecture]], [[Files/Backend/pulse/replay/controller.py]]

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `ReplayAuditView`
- **External / Stdlib Packages:** `react`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Frontend/src/api/integrity.ts|main/frontend/src/api/integrity.ts]] (`VERIFIED` — TS import ../../api/integrity)
- **IMPORTS** -> [[Files/Frontend/src/components/icons.tsx|main/frontend/src/components/icons.tsx]] (`VERIFIED` — TS import ../icons)
- **IMPORTS** -> [[Files/Frontend/src/components/shared/MonoHash.tsx|main/frontend/src/components/shared/MonoHash.tsx]] (`VERIFIED` — TS import ../shared/MonoHash)
- **IMPORTS** -> [[Files/Frontend/src/components/shared/StateBadge.tsx|main/frontend/src/components/shared/StateBadge.tsx]] (`VERIFIED` — TS import ../shared/StateBadge)
- **IMPORTS** -> [[Files/Frontend/src/types.ts|main/frontend/src/types.ts]] (`VERIFIED` — TS import ../../types)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/Frontend/src/App.tsx|main/frontend/src/App.tsx]] (`VERIFIED` — TS import ./components/replay/ReplayAuditView)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
