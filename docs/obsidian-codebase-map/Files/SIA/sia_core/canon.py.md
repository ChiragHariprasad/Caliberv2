---
file_id: F0678
path: main/sia_core_v3/sia_core/canon.py
pre_move_path: sia_core_v3/sia_core/canon.py
classification: MAIN
subsystem: SIA Core v3
category: Source
sha256: 51d9a57a309ace0566664199c39c5e4778c38bed0c07f158d9fe9e91f41dfec8
git_status: tracked
size_bytes: 5924
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/sia_core_v3/sia_core/canon.py`

> **Summary:** Canonical JSON (RFC 8785 subset), SHA-256 content hashing and integer-microsecond instants.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0678` | VERIFIED |
| **Current Path** | `main/sia_core_v3/sia_core/canon.py` | VERIFIED |
| **Pre-Move Path** | `sia_core_v3/sia_core/canon.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/SIA Core]] (SIA Core v3) | VERIFIED |
| **Size** | 5,924 bytes | VERIFIED |
| **SHA-256** | `51d9a57a309ace0566664199c39c5e4778c38bed0c07f158d9fe9e91f41dfec8` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Authoritative stdlib Scoped Integrity Algebra kernel & formal verification suite

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `parse_instant`, `fmt_instant`, `sec_to_us`, `us_to_sec`, `quantize_value`, `es6_format_float`, `_jstr`, `_jkey`, `jcs`, `sha256_hex`, `sha256_tagged`, `normalize_hash_hex`
- **External / Stdlib Packages:** `__future__`, `datetime`, `decimal`, `hashlib`, `json`, `math`, `re`, `typing`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- None recorded by static/runtime verification.

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/SIA/sia_core/__init__.py|main/sia_core_v3/sia_core/__init__.py]] (`VERIFIED` — from sia_core.canon import ...)
- **IMPORTS** <- [[Files/SIA/sia_core/algebra.py|main/sia_core_v3/sia_core/algebra.py]] (`VERIFIED` — from sia_core.canon import ...)
- **IMPORTS** <- [[Files/SIA/sia_core/contract.py|main/sia_core_v3/sia_core/contract.py]] (`VERIFIED` — from sia_core.canon import ...)
- **IMPORTS** <- [[Files/SIA/sia_core/engine.py|main/sia_core_v3/sia_core/engine.py]] (`VERIFIED` — from sia_core.canon import ...)
- **IMPORTS** <- [[Files/SIA/sia_core/evaluator.py|main/sia_core_v3/sia_core/evaluator.py]] (`VERIFIED` — from sia_core.canon import ...)
- **IMPORTS** <- [[Files/SIA/sia_core/ledger.py|main/sia_core_v3/sia_core/ledger.py]] (`VERIFIED` — from sia_core.canon import ...)
- **IMPORTS** <- [[Files/SIA/sia_core/model.py|main/sia_core_v3/sia_core/model.py]] (`VERIFIED` — from sia_core.canon import ...)
- **IMPORTS** <- [[Files/SIA/sia_core/verdict.py|main/sia_core_v3/sia_core/verdict.py]] (`VERIFIED` — from sia_core.canon import ...)
- **IMPORTS** <- [[Files/SIA/sia_core/wal.py|main/sia_core_v3/sia_core/wal.py]] (`VERIFIED` — from sia_core.canon import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
