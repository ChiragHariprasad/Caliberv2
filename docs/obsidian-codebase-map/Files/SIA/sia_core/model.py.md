---
file_id: F0683
path: main/sia_core_v3/sia_core/model.py
pre_move_path: sia_core_v3/sia_core/model.py
classification: MAIN
subsystem: SIA Core v3
category: Source
sha256: b34f4542357b14bdb6c6bdde320bf50f811892116c9f48f71242357bfd19aa31
git_status: tracked
size_bytes: 12022
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/sia_core_v3/sia_core/model.py`

> **Summary:** Domain model: scopes, origin lineage, evidence atoms, reference facts, guard facts.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0683` | VERIFIED |
| **Current Path** | `main/sia_core_v3/sia_core/model.py` | VERIFIED |
| **Pre-Move Path** | `sia_core_v3/sia_core/model.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/SIA Core]] (SIA Core v3) | VERIFIED |
| **Size** | 12,022 bytes | VERIFIED |
| **SHA-256** | `b34f4542357b14bdb6c6bdde320bf50f811892116c9f48f71242357bfd19aa31` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Authoritative stdlib Scoped Integrity Algebra kernel & formal verification suite

## Purpose & Scope Locality Model

- Defines `ScopeClass` (`SESSION`, `DRIVER_SESSION`, `DRIVER_LAP`, `SECTOR`, `ZONE`) and `SCOPE_FIELDS`, transitive cycle-safe `OriginRegistry` closures, and content-addressed `EvidenceAtom`, `ReferenceFact`, `GuardFact`, and `DecisionInstance` records.
- **Boundary Note:** Sub-session `SCOPE_FIELDS` currently retain F1 keys (`driver_id`, `lap_number`, `sector_number`, `zone_id`); non-motorsport domains execute cleanly at `ScopeClass.SESSION`.
- **Related Diagrams:** [[Canvas/SIA Verification Architecture.canvas]] · [[Canvas/SIA Core v3 Dependency Graph.canvas]]

## Code Surface & Environment

- **Classes / Types:** `ScopeClass`, `OriginRegistry`, `EvidenceAtom`, `ReferenceFact`, `GuardFact`, `DecisionInstance`
- **Top-Level Functions / Exports:** `norm_scope`, `scope_in`, `scope_covers`, `scope_projection`, `_canon_value`, `_finite`, `make_atom`, `make_fact`, `make_guard`
- **External / Stdlib Packages:** `__future__`, `dataclasses`, `decimal`, `enum`, `itertools`, `math`, `typing`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/SIA/sia_core/algebra.py|main/sia_core_v3/sia_core/algebra.py]] (`VERIFIED` — from sia_core.algebra import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/canon.py|main/sia_core_v3/sia_core/canon.py]] (`VERIFIED` — from sia_core.canon import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/timeclass.py|main/sia_core_v3/sia_core/timeclass.py]] (`VERIFIED` — from sia_core.timeclass import ...)
- **VERIFIED_BY** -> [[Files/CALIBRE/tests/test_agents_and_contracts.py|main/calibre_core/tests/test_agents_and_contracts.py]] (`VERIFIED` — Test module main/calibre_core/tests/test_agents_and_contracts.py imports module)
- **VERIFIED_BY** -> [[Files/CALIBRE/tests/test_historical_scenarios.py|main/calibre_core/tests/test_historical_scenarios.py]] (`VERIFIED` — Test module main/calibre_core/tests/test_historical_scenarios.py imports module)
- **VERIFIED_BY** -> [[Files/SIA/tests/helpers.py|main/sia_core_v3/tests/helpers.py]] (`VERIFIED` — Test module main/sia_core_v3/tests/helpers.py imports module)
- **VERIFIED_BY** -> [[Files/SIA/tests/test_properties.py|main/sia_core_v3/tests/test_properties.py]] (`VERIFIED` — Test module main/sia_core_v3/tests/test_properties.py imports module)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/CALIBRE/admission.py|main/calibre_core/admission.py]] (`VERIFIED` — from sia_core.model import ...)
- **IMPORTS** <- [[Files/CALIBRE/tests/test_agents_and_contracts.py|main/calibre_core/tests/test_agents_and_contracts.py]] (`VERIFIED` — from sia_core.model import ...)
- **IMPORTS** <- [[Files/CALIBRE/tests/test_historical_scenarios.py|main/calibre_core/tests/test_historical_scenarios.py]] (`VERIFIED` — from sia_core.model import ...)
- **IMPORTS** <- [[Files/SIA/sia_core/__init__.py|main/sia_core_v3/sia_core/__init__.py]] (`VERIFIED` — from sia_core.model import ...)
- **IMPORTS** <- [[Files/SIA/sia_core/calibration.py|main/sia_core_v3/sia_core/calibration.py]] (`VERIFIED` — from sia_core.model import ...)
- **IMPORTS** <- [[Files/SIA/sia_core/contract.py|main/sia_core_v3/sia_core/contract.py]] (`VERIFIED` — from sia_core.model import ...)
- **IMPORTS** <- [[Files/SIA/sia_core/engine.py|main/sia_core_v3/sia_core/engine.py]] (`VERIFIED` — from sia_core.model import ...)
- **IMPORTS** <- [[Files/SIA/sia_core/evaluator.py|main/sia_core_v3/sia_core/evaluator.py]] (`VERIFIED` — from sia_core.model import ...)
- **IMPORTS** <- [[Files/SIA/sia_core/ledger.py|main/sia_core_v3/sia_core/ledger.py]] (`VERIFIED` — from sia_core.model import ...)
- **IMPORTS** <- [[Files/SIA/sia_core/wal.py|main/sia_core_v3/sia_core/wal.py]] (`VERIFIED` — from sia_core.model import ...)
- **IMPORTS** <- [[Files/SIA/tests/helpers.py|main/sia_core_v3/tests/helpers.py]] (`VERIFIED` — from sia_core.model import ...)
- **IMPORTS** <- [[Files/SIA/tests/test_properties.py|main/sia_core_v3/tests/test_properties.py]] (`VERIFIED` — from sia_core.model import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
