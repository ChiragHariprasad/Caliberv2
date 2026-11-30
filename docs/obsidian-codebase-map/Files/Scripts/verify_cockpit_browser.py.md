---
file_id: F0667
path: main/scripts/verify_cockpit_browser.py
pre_move_path: scripts/verify_cockpit_browser.py
classification: MAIN
subsystem: Operational Scripts
category: Script
sha256: 3034055086a5bf0a8ff0405976d9cdb189547ca2e219d5a98d19525c21592d68
git_status: tracked
size_bytes: 12225
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/script
---

# `main/scripts/verify_cockpit_browser.py`

> **Summary:** Browser-based verification of PULSE F1 Cockpit and Operations UI using Playwright.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0667` | VERIFIED |
| **Current Path** | `main/scripts/verify_cockpit_browser.py` | VERIFIED |
| **Pre-Move Path** | `scripts/verify_cockpit_browser.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Verification & Testing]] (Operational Scripts) | VERIFIED |
| **Size** | 12,225 bytes | VERIFIED |
| **SHA-256** | `3034055086a5bf0a8ff0405976d9cdb189547ca2e219d5a98d19525c21592d68` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active benchmark, acquisition, documentation guard, or validation script

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `wait_for_url`, `main`
- **External / Stdlib Packages:** `os`, `pathlib`, `playwright`, `subprocess`, `sys`, `time`, `urllib`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- None recorded by static/runtime verification.

## Incoming Dependents & Callers

- None recorded within indexed project-owned files.

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
