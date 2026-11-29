---
file_id: F0023
path: main/backend/pulse/api/security.py
pre_move_path: backend/pulse/api/security.py
classification: MAIN
subsystem: Backend API & App
category: Source
sha256: 3fb16e537e712e47d689b0a4308020c2682ab6a243c8f1b1bf83967747d50a5a
git_status: tracked
size_bytes: 1428
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/backend/pulse/api/security.py`

> **Summary:** Lightweight deployment-boundary security controls for PULSE REST API.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0023` | VERIFIED |
| **Current Path** | `main/backend/pulse/api/security.py` | VERIFIED |
| **Pre-Move Path** | `backend/pulse/api/security.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/PULSE Backend]] (Backend API & App) | VERIFIED |
| **Size** | 1,428 bytes | VERIFIED |
| **SHA-256** | `3fb16e537e712e47d689b0a4308020c2682ab6a243c8f1b1bf83967747d50a5a` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active backend application, package config, tests, or contract ledger

## Purpose, Auth Enforcement & Caveats

- **Purpose:** FastAPI dependency `require_control_api_key` enforcing constant-time (`secrets.compare_digest`) validation against `X-PULSE-API-Key` or `Authorization: Bearer` headers on all POST mutator endpoints.
- **Fail-Closed Behavior:** Returns HTTP `503` if auth is required with empty `PULSE_API_KEY`; returns HTTP `401` on invalid/missing tokens; skips checks only when `require_control_auth=False`.
- **Caveat:** Frontend `postJson()` does not currently send API keys automatically, requiring loopback auth relaxation or proxy header injection during browser control.
- **Related Diagrams:** [[Canvas/PULSE Backend Dependency Graph.canvas]] · [[Canvas/Infrastructure and Execution.canvas]]

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `require_control_api_key`
- **External / Stdlib Packages:** `__future__`, `fastapi`, `secrets`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/config.py|main/backend/pulse/config.py]] (`VERIFIED` — from pulse.config import ...)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/Backend/pulse/api/router.py|main/backend/pulse/api/router.py]] (`VERIFIED` — from pulse.api.security import ...)
- **IMPORTS** <- [[Files/Backend/pulse/integrity/router.py|main/backend/pulse/integrity/router.py]] (`VERIFIED` — from pulse.api.security import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
