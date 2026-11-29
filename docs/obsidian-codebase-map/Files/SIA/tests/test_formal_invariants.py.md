---
file_id: F0691
path: main/sia_core_v3/tests/test_formal_invariants.py
pre_move_path: sia_core_v3/tests/test_formal_invariants.py
classification: MAIN
subsystem: SIA Core v3
category: Test
sha256: b9e5697d63d14514caa5bf4b4760697823b7336ee8bd1efdd71d0f33b8074f53
git_status: tracked
size_bytes: 16242
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/test
---

# `main/sia_core_v3/tests/test_formal_invariants.py`

> **Summary:** Stage 3 (Priority C): Formal lattice, epistemic, invariant, and adversarial checks for SIA Core v3.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0691` | VERIFIED |
| **Current Path** | `main/sia_core_v3/tests/test_formal_invariants.py` | VERIFIED |
| **Pre-Move Path** | `sia_core_v3/tests/test_formal_invariants.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/SIA Core]] (SIA Core v3) | VERIFIED |
| **Size** | 16,242 bytes | VERIFIED |
| **SHA-256** | `b9e5697d63d14514caa5bf4b4760697823b7336ee8bd1efdd71d0f33b8074f53` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Authoritative stdlib Scoped Integrity Algebra kernel & formal verification suite

## Code Surface & Environment

- **Classes / Types:** `TestEpistemicLatticeSemantics`, `TestFormalInvariantsAndAdversarial`
- **Top-Level Functions / Exports:** `_ts`, `_domain_free_contract`
- **External / Stdlib Packages:** `__future__`, `datetime`, `itertools`, `os`, `tempfile`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/SIA/sia_core/__init__.py|main/sia_core_v3/sia_core/__init__.py]] (`VERIFIED` — from sia_core import ...)

## Incoming Dependents & Callers

- **VERIFIED_BY** <- [[Files/SIA/sia_core/__init__.py|main/sia_core_v3/sia_core/__init__.py]] (`VERIFIED` — Test module main/sia_core_v3/tests/test_formal_invariants.py imports module)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
