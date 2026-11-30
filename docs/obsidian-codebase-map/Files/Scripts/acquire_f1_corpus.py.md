---
file_id: F0640
path: main/scripts/acquire_f1_corpus.py
pre_move_path: scripts/acquire_f1_corpus.py
classification: MAIN
subsystem: Operational Scripts
category: Script
sha256: 6e0aa7d235bb80c976b2a19d35fe28285e8e7c0b21a9c8539acc167a51f3c6fa
git_status: tracked
size_bytes: 20708
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/script
---

# `main/scripts/acquire_f1_corpus.py`

> **Summary:** CALIBRE — Historical F1 Corpus Acquisition & Normalization Pipeline.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0640` | VERIFIED |
| **Current Path** | `main/scripts/acquire_f1_corpus.py` | VERIFIED |
| **Pre-Move Path** | `scripts/acquire_f1_corpus.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Verification & Testing]] (Operational Scripts) | VERIFIED |
| **Size** | 20,708 bytes | VERIFIED |
| **SHA-256** | `6e0aa7d235bb80c976b2a19d35fe28285e8e7c0b21a9c8539acc167a51f3c6fa` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active benchmark, acquisition, documentation guard, or validation script

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `clean_for_json`, `canonical_hash`, `acquire_from_jolpica`, `acquire_race`, `acquire_all_corpus`
- **External / Stdlib Packages:** `__future__`, `argparse`, `datetime`, `fastf1`, `hashlib`, `json`, `logging`, `math`, `numpy`, `pathlib`, `typing`, `urllib`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- None recorded by static/runtime verification.

## Incoming Dependents & Callers

- None recorded within indexed project-owned files.

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
