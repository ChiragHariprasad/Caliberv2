---
file_id: F0670
path: main/scripts/verify_subsecond_smoothness.py
pre_move_path: scripts/verify_subsecond_smoothness.py
classification: MAIN
subsystem: Operational Scripts
category: Script
sha256: 3f09a46e23e7b5723f4c77d6d8450451927b878b2e6417c7021262d655cee3f6
git_status: tracked
size_bytes: 3989
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/script
---

# `main/scripts/verify_subsecond_smoothness.py`

> **Summary:** Verification script for sub-second 0.5s smoothness and continuous real-time streaming.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0670` | VERIFIED |
| **Current Path** | `main/scripts/verify_subsecond_smoothness.py` | VERIFIED |
| **Pre-Move Path** | `scripts/verify_subsecond_smoothness.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Verification & Testing]] (Operational Scripts) | VERIFIED |
| **Size** | 3,989 bytes | VERIFIED |
| **SHA-256** | `3f09a46e23e7b5723f4c77d6d8450451927b878b2e6417c7021262d655cee3f6` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active benchmark, acquisition, documentation guard, or validation script

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `post_json`, `main`
- **External / Stdlib Packages:** `json`, `playwright`, `time`, `typing`, `urllib`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- None recorded by static/runtime verification.

## Incoming Dependents & Callers

- None recorded within indexed project-owned files.

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
