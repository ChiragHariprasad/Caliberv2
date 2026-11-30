---
file_id: F0692
path: main/sia_core_v3/tests/test_phase_j_sia_semantics.py
pre_move_path: sia_core_v3/tests/test_phase_j_sia_semantics.py
classification: MAIN
subsystem: SIA Core v3
category: Test
sha256: 73fc307aa34e634acea323fd9982baf4a3ca322a6ea666acbbfe248be7898ba8
git_status: tracked
size_bytes: 11527
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/test
---

# `main/sia_core_v3/tests/test_phase_j_sia_semantics.py`

> **Summary:** Phase J Epistemic, Lattice, Finality & Common-Cause Audit Tests for SIA Core v3.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0692` | VERIFIED |
| **Current Path** | `main/sia_core_v3/tests/test_phase_j_sia_semantics.py` | VERIFIED |
| **Pre-Move Path** | `sia_core_v3/tests/test_phase_j_sia_semantics.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/SIA Core]] (SIA Core v3) | VERIFIED |
| **Size** | 11,527 bytes | VERIFIED |
| **SHA-256** | `73fc307aa34e634acea323fd9982baf4a3ca322a6ea666acbbfe248be7898ba8` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Authoritative stdlib Scoped Integrity Algebra kernel & formal verification suite

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `_project_multidim`, `_contract_spec`, `test_four_state_lattice_axioms_and_scalar_masking_vs_multidim_fidelity`, `test_missing_vs_contradictory_stalled_and_common_cause_closure`, `test_supersession_authority_finality_quarantine_and_bitemporal_consistency`
- **External / Stdlib Packages:** `__future__`, `itertools`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/SIA/sia_core/__init__.py|main/sia_core_v3/sia_core/__init__.py]] (`VERIFIED` — from sia_core import ...)

## Incoming Dependents & Callers

- **VERIFIED_BY** <- [[Files/SIA/sia_core/__init__.py|main/sia_core_v3/sia_core/__init__.py]] (`VERIFIED` — Test module main/sia_core_v3/tests/test_phase_j_sia_semantics.py imports module)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
