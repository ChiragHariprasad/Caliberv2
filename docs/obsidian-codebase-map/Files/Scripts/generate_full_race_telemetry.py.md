---
file_id: F0653
path: main/scripts/generate_full_race_telemetry.py
pre_move_path: scripts/generate_full_race_telemetry.py
classification: MAIN
subsystem: Operational Scripts
category: Script
sha256: 23ee1313a861b22d614c6e858302147d0986528fe30cdef8bf392d60c07315ed
git_status: tracked
size_bytes: 24193
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/script
---

# `main/scripts/generate_full_race_telemetry.py`

> **Summary:** Full-Race Second-by-Second Telemetry & Event Generator for 3 Formula 1 Grand Prix sessions.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0653` | VERIFIED |
| **Current Path** | `main/scripts/generate_full_race_telemetry.py` | VERIFIED |
| **Pre-Move Path** | `scripts/generate_full_race_telemetry.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Verification & Testing]] (Operational Scripts) | VERIFIED |
| **Size** | 24,193 bytes | VERIFIED |
| **SHA-256** | `23ee1313a861b22d614c6e858302147d0986528fe30cdef8bf392d60c07315ed` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active benchmark, acquisition, documentation guard, or validation script

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `speed_profile_for_progress`, `generate_race`, `main`
- **External / Stdlib Packages:** `__future__`, `datetime`, `json`, `math`, `pathlib`, `shutil`, `typing`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- None recorded by static/runtime verification.

## Incoming Dependents & Callers

- None recorded within indexed project-owned files.

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
