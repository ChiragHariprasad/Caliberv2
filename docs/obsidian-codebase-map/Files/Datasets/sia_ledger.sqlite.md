---
file_id: F0260
path: data/sia_ledger.sqlite
pre_move_path: data/sia_ledger.sqlite
classification: MAIN
subsystem: Databases & Ledgers
category: Database
sha256: c15e6a9630d8fd11cc0dd7cd06e75e209c3800046d27a3ab7bdbcc08167cdaf3
git_status: tracked
size_bytes: 471040
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/database
---

# `data/sia_ledger.sqlite`

> **Summary:** Default SIA SQLite WAL ledger (PULSE_SIA_WAL_PATH)

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0260` | VERIFIED |
| **Current Path** | `data/sia_ledger.sqlite` | VERIFIED |
| **Pre-Move Path** | `data/sia_ledger.sqlite` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/PULSE Backend]] (Databases & Ledgers) | VERIFIED |
| **Size** | 471,040 bytes | VERIFIED |
| **SHA-256** | `c15e6a9630d8fd11cc0dd7cd06e75e209c3800046d27a3ab7bdbcc08167cdaf3` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Default SIA SQLite WAL ledger (PULSE_SIA_WAL_PATH)

## Outgoing Dependencies

- None recorded by static/runtime verification.

## Incoming Dependents & Callers

- **PERSISTS_TO** <- [[Files/Documentation/architecture/CURRENT_ARCHITECTURE.md|docs/architecture/CURRENT_ARCHITECTURE.md]] (`VERIFIED` — Path reference matching data/sia_ledger\.sqlite)
- **PERSISTS_TO** <- [[Files/Backend/pulse/config.py|main/backend/pulse/config.py]] (`VERIFIED` — Path reference matching data/sia_ledger\.sqlite)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
