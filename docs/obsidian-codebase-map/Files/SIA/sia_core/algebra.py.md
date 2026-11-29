---
file_id: F0676
path: main/sia_core_v3/sia_core/algebra.py
pre_move_path: sia_core_v3/sia_core/algebra.py
classification: MAIN
subsystem: SIA Core v3
category: Source
sha256: 35bcbd96fd72d3fce2bdaed0edc3336fd617dd9dc31314bc91fd0a51bf63345b
git_status: tracked
size_bytes: 5280
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/sia_core_v3/sia_core/algebra.py`

> **Summary:** State algebra.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0676` | VERIFIED |
| **Current Path** | `main/sia_core_v3/sia_core/algebra.py` | VERIFIED |
| **Pre-Move Path** | `sia_core_v3/sia_core/algebra.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/SIA Core]] (SIA Core v3) | VERIFIED |
| **Size** | 5,280 bytes | VERIFIED |
| **SHA-256** | `35bcbd96fd72d3fce2bdaed0edc3336fd617dd9dc31314bc91fd0a51bf63345b` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Authoritative stdlib Scoped Integrity Algebra kernel & formal verification suite

## Purpose & Mathematical Model

- Implements total-order 4-state distributive lattice `DEGRADED(0) < UNKNOWN(1) < SUSPECT(2) < HEALTHY(3)`, `and_state`/`or_state`/`k_of_n_state` combinators, lifted `StateSet` superpositions (exact enumeration up to `cap=20000`, interval fallback above), and valid-time `Timeline` step functions (`UNKNOWN` prior to first breakpoint, never retro-extended).
- **Related Diagrams:** [[Canvas/SIA Verification Architecture.canvas]] · [[Canvas/SIA Core v3 Dependency Graph.canvas]]

## Code Surface & Environment

- **Classes / Types:** `IntegrityState`, `Timeline`
- **Top-Level Functions / Exports:** `and_state`, `or_state`, `k_of_n_state`, `state_comb`, `sset`, `set_and`, `set_or`, `set_comb`, `envelope`, `cap_timeline`, `tl_comb`
- **External / Stdlib Packages:** `__future__`, `bisect`, `enum`, `functools`, `itertools`, `typing`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/SIA/sia_core/canon.py|main/sia_core_v3/sia_core/canon.py]] (`VERIFIED` — from sia_core.canon import ...)
- **VERIFIED_BY** -> [[Files/CALIBRE/tests/test_historical_scenarios.py|main/calibre_core/tests/test_historical_scenarios.py]] (`VERIFIED` — Test module main/calibre_core/tests/test_historical_scenarios.py imports module)
- **VERIFIED_BY** -> [[Files/SIA/tests/test_core.py|main/sia_core_v3/tests/test_core.py]] (`VERIFIED` — Test module main/sia_core_v3/tests/test_core.py imports module)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/CALIBRE/tests/test_historical_scenarios.py|main/calibre_core/tests/test_historical_scenarios.py]] (`VERIFIED` — from sia_core.algebra import ...)
- **IMPORTS** <- [[Files/SIA/sia_core/__init__.py|main/sia_core_v3/sia_core/__init__.py]] (`VERIFIED` — from sia_core.algebra import ...)
- **IMPORTS** <- [[Files/SIA/sia_core/calibration.py|main/sia_core_v3/sia_core/calibration.py]] (`VERIFIED` — from sia_core.algebra import ...)
- **IMPORTS** <- [[Files/SIA/sia_core/engine.py|main/sia_core_v3/sia_core/engine.py]] (`VERIFIED` — from sia_core.algebra import ...)
- **IMPORTS** <- [[Files/SIA/sia_core/evaluator.py|main/sia_core_v3/sia_core/evaluator.py]] (`VERIFIED` — from sia_core.algebra import ...)
- **IMPORTS** <- [[Files/SIA/sia_core/model.py|main/sia_core_v3/sia_core/model.py]] (`VERIFIED` — from sia_core.algebra import ...)
- **IMPORTS** <- [[Files/SIA/sia_core/timeclass.py|main/sia_core_v3/sia_core/timeclass.py]] (`VERIFIED` — from sia_core.algebra import ...)
- **IMPORTS** <- [[Files/SIA/sia_core/verdict.py|main/sia_core_v3/sia_core/verdict.py]] (`VERIFIED` — from sia_core.algebra import ...)
- **IMPORTS** <- [[Files/SIA/sia_core/wal.py|main/sia_core_v3/sia_core/wal.py]] (`VERIFIED` — from sia_core.algebra import ...)
- **IMPORTS** <- [[Files/SIA/tests/test_core.py|main/sia_core_v3/tests/test_core.py]] (`VERIFIED` — from sia_core.algebra import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
