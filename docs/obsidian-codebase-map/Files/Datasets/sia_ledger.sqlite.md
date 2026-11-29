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
| **Size** | 13,352,960 bytes *(updated commit `d418732`; pre-live was `471,040 B`; accompanied by `4,144,752 B` `-wal` and `32,768 B` `-shm` sidecars)* | VERIFIED |
| **SHA-256** | `6d0a57c0c925433e69dbdac8aa779a5793870cabac345d7640c214fea3f5d274` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Purpose, Schema & Inspected Counts

- Authoritative default runtime SQLite `journal_mode=WAL` ledger controlled by `Settings.sia_wal_path` (`PULSE_SIA_WAL_PATH`, default `"data/sia_ledger.sqlite"`).
- **Tables (Observed Post-`d418732`):** `sia_contracts` (`15`), `sia_atoms` (`1,783`), `sia_facts` (`253`), `sia_guards` (`0`), `sia_decisions` (`523`), `sia_assessments` (`2,780`), `sia_quarantine` (`345`), and `sqlite_sequence`.
- Populated & verified by [[Files/SIA/sia_core/wal.py|SIAWALStore]] via [[Files/Backend/pulse/integrity/agent.py|IntegrityAgent]].
- Always override `PULSE_SIA_WAL_PATH` to a temporary file during isolated `pytest` runs to avoid mutating this tracked database.

## Outgoing Dependencies

- None recorded by static/runtime verification.

## Incoming Dependents & Callers

- **PERSISTS_TO** <- [[Files/Documentation/architecture/CURRENT_ARCHITECTURE.md|docs/architecture/CURRENT_ARCHITECTURE.md]] (`VERIFIED` — Path reference matching data/sia_ledger\.sqlite)
- **PERSISTS_TO** <- [[Files/Backend/pulse/config.py|main/backend/pulse/config.py]] (`VERIFIED` — Path reference matching data/sia_ledger\.sqlite)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
