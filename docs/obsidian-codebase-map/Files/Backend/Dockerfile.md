---
file_id: F0008
path: main/backend/Dockerfile
pre_move_path: backend/Dockerfile
classification: MAIN
subsystem: Backend API & App
category: Config
sha256: 7d3e6acf9a117d0a15f8a2c0f9b865c09ded2fa1e63366a150b05adbf678ccfe
git_status: tracked
size_bytes: 208
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/config
---

# `main/backend/Dockerfile`

> **Summary:** Active backend application, package config, tests, or contract ledger

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0008` | VERIFIED |
| **Current Path** | `main/backend/Dockerfile` | VERIFIED |
| **Pre-Move Path** | `backend/Dockerfile` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/PULSE Backend]] (Backend API & App) | VERIFIED |
| **Size** | 208 bytes | VERIFIED |
| **SHA-256** | `7d3e6acf9a117d0a15f8a2c0f9b865c09ded2fa1e63366a150b05adbf678ccfe` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active backend application, package config, tests, or contract ledger

## Architectural Role & Verified Behaviour

Minimal Python 3.12 container definition (`208` bytes) running `uvicorn pulse.main:app --host 0.0.0.0 --port 8000` after copying `pyproject.toml` and `pulse/`.

- **Build-Context Caveat:** Copying only `main/backend/` leaves sibling `main/sia_core_v3/` outside the image build context (`pulse/__init__.py` expects `../sia_core_v3`), so standalone container builds need multi-stage or repo-root context adjustments if SIA modules are required in-container.
- **Links:** [[Subsystems/Configuration & Infra]], [[Files/Backend/pulse/main.py]], [[Files/Backend/pyproject.toml]]

## Outgoing Dependencies

- None recorded by static/runtime verification.

## Incoming Dependents & Callers

- None recorded within indexed project-owned files.

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
