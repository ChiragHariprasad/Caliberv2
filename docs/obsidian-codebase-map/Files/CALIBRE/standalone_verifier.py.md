---
file_id: F0136
path: main/calibre_core/standalone_verifier.py
pre_move_path: calibre_core/standalone_verifier.py
classification: MAIN
subsystem: CALIBRE Core
category: Source
sha256: b1087e658b86fd9dee5ef6dc5cef5229e45b67caa8f8e6ca43deaad4529fb2a5
git_status: tracked
size_bytes: 1851
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/calibre_core/standalone_verifier.py`

> **Summary:** Standard-library-only verifier copied into every CALIBRE archive bundle.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0136` | VERIFIED |
| **Current Path** | `main/calibre_core/standalone_verifier.py` | VERIFIED |
| **Pre-Move Path** | `calibre_core/standalone_verifier.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/CALIBRE Core]] (CALIBRE Core) | VERIFIED |
| **Size** | 1,851 bytes | VERIFIED |
| **SHA-256** | `b1087e658b86fd9dee5ef6dc5cef5229e45b67caa8f8e6ca43deaad4529fb2a5` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active durable provenance, archive verifier, circuit geometry & A1-A5 contracts

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `_digest`, `verify`
- **External / Stdlib Packages:** `__future__`, `hashlib`, `json`, `pathlib`, `sys`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- None recorded by static/runtime verification.

## Incoming Dependents & Callers

- **BUNDLES_VERIFIER** <- [[Files/CALIBRE/archive.py|main/calibre_core/archive.py]] (`VERIFIED` — Path reference matching standalone_verifier\.py)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
