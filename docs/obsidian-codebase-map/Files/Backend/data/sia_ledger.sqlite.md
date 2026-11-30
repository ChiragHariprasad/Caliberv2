---
file_id: F0007
path: main/backend/data/sia_ledger.sqlite
pre_move_path: backend/data/sia_ledger.sqlite
classification: MAIN
subsystem: Databases & Ledgers
category: Database
sha256: ef5faa3538c24a2a3dde40c75cfc0c7e45aecfe7f0082c25f7b76769089e1e85
git_status: tracked
size_bytes: 73728
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/database
---

# `main/backend/data/sia_ledger.sqlite`

> **Summary:** Active backend application, package config, tests, or contract ledger

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0007` | VERIFIED |
| **Current Path** | `main/backend/data/sia_ledger.sqlite` | VERIFIED |
| **Pre-Move Path** | `backend/data/sia_ledger.sqlite` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/PULSE Backend]] (Databases & Ledgers) | VERIFIED |
| **Size** | 73,728 bytes | VERIFIED |
| **SHA-256** | `ef5faa3538c24a2a3dde40c75cfc0c7e45aecfe7f0082c25f7b76769089e1e85` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Purpose, Schema & Runtime Role

- Pre-seeded contract-only SIA SQLite WAL database inside `main/backend/data/` (`5` rows in `sia_contracts`; `0` rows in `sia_atoms`, `sia_facts`, `sia_guards`, `sia_decisions`, `sia_assessments`, `sia_quarantine`; `32,768 B` `-shm` sidecar).
- Activated unintentionally as the live ledger if `uvicorn pulse.main:app` is started with working directory `E:\Caliberv2\main\backend` using the default relative `Settings.sia_wal_path = "data/sia_ledger.sqlite"` instead of launching from repo root `E:\Caliberv2`.

## Related Diagrams

- [[Canvas/Database and WAL Topology.canvas]] · [[06 - Database Architecture]]

## Outgoing Dependencies

- None recorded by static/runtime verification.

## Incoming Dependents & Callers

- None recorded within indexed project-owned files.

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
