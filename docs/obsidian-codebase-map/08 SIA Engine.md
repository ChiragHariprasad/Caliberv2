---
title: SIA Engine
tags: [caliber, sia, integrity, hash-chain, bitemporal]
status: current
related: ["[[07 Agents and Fusion]]", "[[09 CALIBRE Core]]", "[[11 Data and Lineage]]", "[[13 Tests and Validation]]"]
---

# SIA Engine (`main/sia_core_v3/sia_core/`)

**TL;DR** — Standard-library Python kernel: contracts define what evidence a decision needs; a ledger admits content-addressed atoms/facts/guards; a pure evaluator produces a four-state verdict (DEGRADED < UNKNOWN < SUSPECT < HEALTHY) with witnesses, diagnosis, resilience and an envelope; revisions are hash-chained and indexed by valid time × knowledge time; SQLite WAL persists everything. Canvas: `Canvas/05 SIA Internals.canvas`. Narrative: [07-sia-integrity-engine](../07-sia-integrity-engine.md).

## Module dependency order

```mermaid
flowchart LR
    canon["canon.py"] --> algebra["algebra.py"]
    algebra --> timeclass["timeclass.py"]
    canon --> model["model.py"]
    timeclass --> model
    model --> contract["contract.py"]
    model --> ledger["ledger.py"]
    contract --> evaluator["evaluator.py"]
    ledger --> evaluator
    algebra --> verdict["verdict.py"]
    evaluator --> engine["engine.py"]
    verdict --> engine
    verdict --> wal["wal.py"]
    engine --> wal
```

*How to read:* arrows point from a module to modules that import it; `engine.py` is the facade most callers use [Code: imports].

## File table

| File | Key symbols | Notes |
|---|---|---|
| `canon.py` | `parse_instant`, `fmt_instant`, `sec_to_us`, `quantize_value`, `jcs`, `sha256_hex`, `sha256_tagged` | integer microseconds; RFC 8785 |
| `algebra.py` | `IntegrityState`, `and_state`, `or_state`, `k_of_n_state`, `set_and/or/comb`, `envelope`, `Timeline`, `cap_timeline`, `tl_comb` | total order; "superposition" sets are classical |
| `timeclass.py` | `TimeClass`, `TypedTime`, `conversion_path`, `resolve_time` | conversions only via `lap_start` / `session_t0` facts |
| `model.py` | `ScopeClass`, `SCOPE_FIELDS`, `scope_in`, `scope_covers`, `OriginRegistry.closure/deps/max_independent`, `EvidenceAtom`, `make_atom`, `ReferenceFact`, `make_fact`, `GuardFact`, `make_guard`, `DecisionInstance` | content-addressed IDs |
| `contract.py` | `parse_formula`, `parse_contract`, `validate_contract` (`E_V01`–`E_V12`), `Contract`, `RoleSpec`, `ConstraintSpec`, `FaultModel` | formulas AND/OR/K_OF_N |
| `ledger.py` | `Ledger.admit_atom/admit_fact/admit_guard`, `atoms_for`, `facts_for`, `Admission` | rejects only malformed; no kt regression |
| `evaluator.py` | `EngineConfig`, `evaluate_decision`, `evaluate_core`, `_eval_evidence`, `_eval_reference`, `_eval_constraint`, `diagnose` | pure; 5 stages |
| `verdict.py` | `Assessment`, `make_record`, `verify_chain`, `BitemporalIndex.as_of/state_as_of`, `binding_witness`, `explain`, `revision_diff` | GENESIS = 64 zeros |
| `engine.py` | `IntegrityEngine.register_contract/open_decision/admit_*/evaluate/tick/void_decision/as_of/verify/verify_incremental/export_state` | finality quarantine before ledger |
| `wal.py` | `SIAWALStore.save_*/load_engine/sync_engine/clear_session/load_quarantine` | 7 tables partitioned by session |
| `calibration.py` | `estimate_bias` | population calibration-bias fact |
| `witnesses.py` | `get_witness_definition` | registry, unused by engine |

## PULSE integration files

| File | Key symbols |
|---|---|
| `main/backend/pulse/integrity/contracts.py` | 5 runtime contracts; `load_contracts_for_session` |
| `main/backend/pulse/integrity/bridge.py` | `DEFAULT_ORIGINS`, `_EVENT_ROLE_MAP`, `envelope_to_atom`, `extract_scope`, `quality_grade`, `sia_assessment_to_dict` |
| `main/backend/pulse/integrity/agent.py` | `IntegrityAgent` (knowledge time, `session_t0`/`lap_start` facts, throttling, emit, WAL pause/sync, lab scenarios, query API) |
| `main/backend/pulse/integrity/router.py` | `/api/integrity/*` |

## Witness codes you will see

`UNRESOLVED_CONFLICT`, `CONSTRAINT_VIOLATION`, `CONSTRAINT_UNEVALUABLE`, `WITHIN_UNCERTAINTY`, `INSUFFICIENT_CORROBORATION`, `INSUFFICIENT_RESILIENCE`, `COMMON_CAUSE_EXPOSURE`, `MISSING_REFERENCE_FACT`, `AMBIGUOUS_REFERENCE_FACT`, `REFERENCE_FACT_GRADE`, `LATE_REFERENCE_FACT`, `LATE_EVIDENCE_ADMITTED`, `LOW_QUALITY_EVIDENCE`, `INADMISSIBLE_ORIGIN`, `ILLEGAL_TIME_CLASS`, `TIME_BASIS_MISMATCH`, `FUTURE_DATED_OBSERVATION`, `SEARCH_BUDGET_EXCEEDED`, `INVALID_REFERENCE_FACT`, `DIAGNOSIS_AMBIGUOUS`, `FAULT_BUDGET_EXCEEDED`, `EXCLUDED_FAULTY_ORIGIN`, `VOIDED`, `POST_FINALITY_QUARANTINED` [Code: `evaluator.py`, `engine.py`].

## Open defects here

DEF-01 residual (fact quarantine scope), DEF-04 (guard band stays HEALTHY), DEF-03 (agent forwards only scalar state) → [[16 Gaps and Open Questions]].

Related: [[13 Tests and Validation]] · [[09 CALIBRE Core]]
