---
file_id: F0652
path: main/scripts/generate_all_sessions_telemetry.py
pre_move_path: scripts/generate_all_sessions_telemetry.py
classification: MAIN
subsystem: Operational Scripts
category: Script
sha256: a7239715eb562a6ee7c7f9560b23682276d289fa2a7c8f1beba02c961f4e0490
git_status: tracked
size_bytes: 26651
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/script
---

# `main/scripts/generate_all_sessions_telemetry.py`

> **Summary:** Generates complete high-frequency captures for all 7 landmark controversy F1 races.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0652` | VERIFIED |
| **Current Path** | `main/scripts/generate_all_sessions_telemetry.py` | VERIFIED |
| **Pre-Move Path** | `scripts/generate_all_sessions_telemetry.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Verification & Testing]] (Operational Scripts) | VERIFIED |
| **Size** | 26,651 bytes | VERIFIED |
| **SHA-256** | `a7239715eb562a6ee7c7f9560b23682276d289fa2a7c8f1beba02c961f4e0490` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active benchmark, acquisition, documentation guard, or validation script

## Code Surface & Environment

- **Classes / Types:** `DriverSpec`
- **Top-Level Functions / Exports:** `load_circuit_corners`, `compute_telemetry_physics`, `generate_session_capture`
- **External / Stdlib Packages:** `__future__`, `datetime`, `json`, `math`, `pathlib`, `typing`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- None recorded by static/runtime verification.

## Incoming Dependents & Callers

- None recorded within indexed project-owned files.

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
