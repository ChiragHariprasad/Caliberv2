---
file_id: F0681
path: main/sia_core_v3/sia_core/evaluator.py
pre_move_path: sia_core_v3/sia_core/evaluator.py
classification: MAIN
subsystem: SIA Core v3
category: Source
sha256: d7734b6fcb133859cd78ec7c46a1c70857ff0c75f3e3d1124752deeb87d1242b
git_status: tracked
size_bytes: 35739
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/sia_core_v3/sia_core/evaluator.py`

> **Summary:** Pure, deterministic decision evaluator.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0681` | VERIFIED |
| **Current Path** | `main/sia_core_v3/sia_core/evaluator.py` | VERIFIED |
| **Pre-Move Path** | `sia_core_v3/sia_core/evaluator.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/SIA Core]] (SIA Core v3) | VERIFIED |
| **Size** | 35,739 bytes | VERIFIED |
| **SHA-256** | `d7734b6fcb133859cd78ec7c46a1c70857ff0c75f3e3d1124752deeb87d1242b` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Authoritative stdlib Scoped Integrity Algebra kernel & formal verification suite

## Purpose, Pipeline & Verified Caveat

- Pure deterministic evaluator (`evaluate_decision`) executing: role leaves (scope, supersession, typed time, freshness, Bron-Kerbosch disjoint cliques), cross-role constraints (`bounds`, `abs_diff`, `ratio`, `linear`, `interval`), minimal hitting-set diagnosis (`<= diagnosis_budget`), `k`-origin resilience SPOF detection, and `StateSet` envelope collapse (`OPEN -> STATE_RESOLVED -> TUPLE_RESOLVED`).
- **Caveat (`DEF-04`):** Pattern P3 `bounds` constraints emit `WITHIN_UNCERTAINTY` witness within `±unc` while leaving constraint state at `HEALTHY` inside `[lo, hi]`.
- **Related Diagrams:** [[Canvas/SIA Verification Architecture.canvas]] · [[Canvas/SIA Core v3 Dependency Graph.canvas]]

## Code Surface & Environment

- **Classes / Types:** `EngineConfig`, `_Obs`, `Edge`, `RoleResult`, `ConstraintResult`, `_Ctx`, `Core`, `Diagnosis`, `EvalOutput`
- **Top-Level Functions / Exports:** `_vkey`, `_num`, `_agree`, `_cliques`, `_depth`, `_supersede_atoms`, `_supersede_facts`, `_possible`, `_absent_timeline`, `_leaf_timeline`, `_eval_evidence`, `_eval_reference`, `_eval_constraint`, `evaluate_core`, `diagnose`, `evaluate_decision`
- **External / Stdlib Packages:** `__future__`, `dataclasses`, `decimal`, `itertools`, `typing`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/SIA/sia_core/algebra.py|main/sia_core_v3/sia_core/algebra.py]] (`VERIFIED` — from sia_core.algebra import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/canon.py|main/sia_core_v3/sia_core/canon.py]] (`VERIFIED` — from sia_core.canon import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/contract.py|main/sia_core_v3/sia_core/contract.py]] (`VERIFIED` — from sia_core.contract import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/ledger.py|main/sia_core_v3/sia_core/ledger.py]] (`VERIFIED` — from sia_core.ledger import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/model.py|main/sia_core_v3/sia_core/model.py]] (`VERIFIED` — from sia_core.model import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/timeclass.py|main/sia_core_v3/sia_core/timeclass.py]] (`VERIFIED` — from sia_core.timeclass import ...)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_kafka_integration_t1_t10.py|main/backend/tests/test_kafka_integration_t1_t10.py]] (`VERIFIED` — Test module main/backend/tests/test_kafka_integration_t1_t10.py imports module)
- **VERIFIED_BY** -> [[Files/SIA/tests/test_sia_domain_independence.py|main/sia_core_v3/tests/test_sia_domain_independence.py]] (`VERIFIED` — Test module main/sia_core_v3/tests/test_sia_domain_independence.py imports module)
- **VERIFIED_BY** -> [[Files/SIA/tests/test_sia_durability_and_hardening.py|main/sia_core_v3/tests/test_sia_durability_and_hardening.py]] (`VERIFIED` — Test module main/sia_core_v3/tests/test_sia_durability_and_hardening.py imports module)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/Backend/pulse/integrity/agent.py|main/backend/pulse/integrity/agent.py]] (`VERIFIED` — from sia_core.evaluator import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_kafka_integration_t1_t10.py|main/backend/tests/test_kafka_integration_t1_t10.py]] (`VERIFIED` — from sia_core.evaluator import ...)
- **IMPORTS** <- [[Files/SIA/sia_core/__init__.py|main/sia_core_v3/sia_core/__init__.py]] (`VERIFIED` — from sia_core.evaluator import ...)
- **IMPORTS** <- [[Files/SIA/sia_core/engine.py|main/sia_core_v3/sia_core/engine.py]] (`VERIFIED` — from sia_core.evaluator import ...)
- **IMPORTS** <- [[Files/SIA/sia_core/wal.py|main/sia_core_v3/sia_core/wal.py]] (`VERIFIED` — from sia_core.evaluator import ...)
- **IMPORTS** <- [[Files/SIA/tests/test_sia_domain_independence.py|main/sia_core_v3/tests/test_sia_domain_independence.py]] (`VERIFIED` — from sia_core.evaluator import ...)
- **IMPORTS** <- [[Files/SIA/tests/test_sia_durability_and_hardening.py|main/sia_core_v3/tests/test_sia_durability_and_hardening.py]] (`VERIFIED` — from sia_core.evaluator import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
