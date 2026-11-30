---
file_id: F0045
path: main/backend/pulse/integrity/router.py
pre_move_path: backend/pulse/integrity/router.py
classification: MAIN
subsystem: Integrity Bridge
category: Source
sha256: 52b47bc258f5ebf465a7c719db96189a9a6d62298058b1386c657f8ddb63a69b
git_status: tracked
size_bytes: 6113
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/backend/pulse/integrity/router.py`

> **Summary:** Integrity API routes: /api/integrity/*

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0045` | VERIFIED |
| **Current Path** | `main/backend/pulse/integrity/router.py` | VERIFIED |
| **Pre-Move Path** | `backend/pulse/integrity/router.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Integrity Bridge]] (Integrity Bridge) | VERIFIED |
| **Size** | 6,113 bytes | VERIFIED |
| **SHA-256** | `52b47bc258f5ebf465a7c719db96189a9a6d62298058b1386c657f8ddb63a69b` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active backend application, package config, tests, or contract ledger

## Architectural Role & Verified Behaviour

Exposes FastAPI `/api/integrity/*` endpoints (`get_integrity_summary`, `get_ledger_stats`, `get_contracts`, `get_decisions`, `get_all_verdicts`, `get_verdict`, `get_verdict_history`, `explain_verdict`, `get_verdict_as_of`, `verify_chains`, `get_quarantined`, `execute_lab_scenario`) protected by optional API-key dependency from `pulse/api/security.py`.

- **Links:** [[Subsystems/Integrity Bridge]], [[Files/Backend/pulse/integrity/agent.py]], [[Files/Frontend/src/api/integrity.ts]]

## Code Surface & Environment

- **Classes / Types:** `LabScenarioRequest`
- **Top-Level Functions / Exports:** `_get_agent`, `get_integrity_summary`, `get_ledger_stats`, `get_contracts`, `get_decisions`, `get_all_verdicts`, `get_verdict`, `get_verdict_history`, `explain_verdict`, `get_verdict_as_of`, `verify_chains`, `get_quarantined`, `execute_lab_scenario`
- **External / Stdlib Packages:** `__future__`, `fastapi`, `logging`, `pydantic`, `typing`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/api/security.py|main/backend/pulse/api/security.py]] (`VERIFIED` — from pulse.api.security import ...)
- **IMPORTS** -> [[Files/Backend/pulse/integrity/agent.py|main/backend/pulse/integrity/agent.py]] (`VERIFIED` — from pulse.integrity.agent import ...)
- **IMPORTS** -> [[Files/Backend/pulse/state/store.py|main/backend/pulse/state/store.py]] (`VERIFIED` — from pulse.state.store import ...)

## Incoming Dependents & Callers

- **CALLS_HTTP_API** <- [[Files/Frontend/src/api/integrity.ts|main/frontend/src/api/integrity.ts]] (`VERIFIED` — /api/integrity/* endpoints)
- **IMPORTS** <- [[Files/Backend/pulse/main.py|main/backend/pulse/main.py]] (`VERIFIED` — from pulse.integrity.router import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
