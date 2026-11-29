---
file_id: F0642
path: main/scripts/archive_capture.py
pre_move_path: scripts/archive_capture.py
classification: MAIN
subsystem: Operational Scripts
category: Script
sha256: 0d99e73ece7c69198b04923ad2937c03bea2f95f03ea179b4adf0c3cf0a612a4
git_status: tracked
size_bytes: 1229
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/script
---

# `main/scripts/archive_capture.py`

> **Summary:** Create a CALIBRE v4 archive from a legacy PULSE capture directory.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0642` | VERIFIED |
| **Current Path** | `main/scripts/archive_capture.py` | VERIFIED |
| **Pre-Move Path** | `scripts/archive_capture.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Verification & Testing]] (Operational Scripts) | VERIFIED |
| **Size** | 1,229 bytes | VERIFIED |
| **SHA-256** | `0d99e73ece7c69198b04923ad2937c03bea2f95f03ea179b4adf0c3cf0a612a4` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active benchmark, acquisition, documentation guard, or validation script

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `main`
- **External / Stdlib Packages:** `__future__`, `argparse`, `pathlib`, `sys`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/CALIBRE/capture_archive.py|main/calibre_core/capture_archive.py]] (`VERIFIED` — from calibre_core.capture_archive import ...)
- **IMPORTS** -> [[Files/CALIBRE/durable.py|main/calibre_core/durable.py]] (`VERIFIED` — from calibre_core.durable import ...)

## Incoming Dependents & Callers

- None recorded within indexed project-owned files.

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
