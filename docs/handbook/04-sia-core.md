# SIA Core v3: Integrity Evaluation and Durability

## Purpose

`main/sia_core_v3/sia_core/` is a pure-Python, standard-library integrity kernel. It is domain-independent: F1 contracts are supplied by PULSE, while the kernel supplies typed scope/time reasoning, a four-state algebra, declarative contract parsing, evidence evaluation, verdict revision chains, and SQLite WAL persistence. `test_sia_domain_independence.py` demonstrates the intended non-F1 use.

## Mental model

A Decision Evidence Contract (DEC) declares what evidence and references a decision needs. An `IntegrityEngine` receives evidence atoms, reference facts, and origin guards; it evaluates a `DecisionInstance` at knowledge time `K`; then it creates a verdict record with witnesses, revision information, and a hash-chain link. It answers whether the evidence supports the decision under that contract—not whether the decision is strategically desirable.

```mermaid
flowchart LR
  DEC[Contract: roles, formula, constraints, fault model] --> E[IntegrityEngine]
  AT[EvidenceAtom] --> E
  RF[ReferenceFact / GuardFact] --> E
  SC[Scope and typed time] --> E
  E --> EV[evaluator.evaluate_decision]
  EV --> VR[Assessment + witnesses]
  VR --> BI[BitemporalIndex]
  VR --> WAL[SIAWALStore / SQLite WAL]
  WAL --> Q[history, as-of, hash-chain verification]
```

## Internal architecture and public interfaces

| File | Primary responsibility |
|---|---|
| `model.py` | `ScopeClass`, scope matching/projection, origins, atoms/facts/guards, decision instances |
| `timeclass.py` | Typed timing (`ABSOLUTE_UTC`, session-relative etc.) and permitted conversion paths |
| `algebra.py` | `IntegrityState`, lattice combinators, timelines |
| `contract.py` | Contract/role/constraint/fault dataclasses, formula parser, validation |
| `ledger.py` | In-memory admitted atom/fact/guard records |
| `evaluator.py` | Role evidence/reference selection, freshness, agreement, constraints, diagnosis, `evaluate_decision` |
| `engine.py` | Contract registration, admission, evaluation lifecycle, finality/quarantine |
| `verdict.py` | Assessment representation, canonical record hashing, bitemporal index, chain verification/explanation |
| `canon.py` | Instant/value normalisation and JCS/SHA-256 canonical hashing |
| `wal.py` | SQLite WAL schema/load/recovery/persistence boundary |
| `witnesses.py` | Stable witness definitions and severities |

The main use from PULSE is `IntegrityAgent` (`main/backend/pulse/integrity/agent.py`). The bridge derives SIA atoms/facts from `EventEnvelope`, selects PULSE's five default contracts from `integrity/contracts.py`, performs logical-time evaluation, and exposes histories and verification through `integrity/router.py`.

## Lifecycle and failure modes

1. A contract is parsed and validated. Invalid contracts are rejected rather than interpreted permissively.
2. Evidence is admitted only if scope, origins, timestamps, and finality rules permit it. Invalid/late/finalised material can be quarantined.
3. Evaluation resolves role evidence/reference candidates, assesses freshness, agreement and constraints, combines results through the declared formula/fault model, and records explanatory witnesses.
4. A change creates a revision linked to the prior record hash. `BitemporalIndex` supports “what did we know at K?” rather than pretending revised information was known earlier.
5. `SIAWALStore` can persist and restore state using SQLite WAL. A bad tail/reopen case is treated as a recovery/tamper-detection problem, not silently accepted.

The public API surfaces summary, ledger stats, registered contracts, decision instances, latest verdicts, full history, as-of lookup, chain verification, quarantine, and isolated lab scenarios. It never makes a tactical recommendation by itself.

## Mathematical and engineering choices

| Dimension | Explanation |
|---|---|
| Problem | Evidence may be absent, stale, inconsistent, scoped to the wrong entity, or revised after a decision. Boolean valid/invalid loses that distinction. |
| Selected approach | Four-state `IntegrityState` lattice plus time-indexed evaluation and witness-rich assessment records. |
| Reasoning | **Implementation-supported inference:** `algebra.py`, `evaluator.py`, bitemporal index and formal-invariant tests encode this distinction. |
| Alternatives | Boolean validation, ad hoc score/percentage, append-only logs without queryable revision semantics. |
| Advantages | Explicit uncertainty/contradiction states, deterministic evaluation, explainability, auditable history. |
| Disadvantages | Contract design is demanding; callers must not confuse integrity state with domain truth. |
| Why not alternatives | A score hides failure category; boolean validation cannot represent “not yet known” versus “suspect.” |
| Evidence | `test_core.py`, `test_formal_invariants.py`, `test_phase_j_sia_semantics.py`, `test_sia_durability_and_hardening.py`. |
| Current status | Active kernel via PULSE IntegrityAgent; reusable beyond F1. |

## Example: a lap-time decision

The PULSE `lap_time` DEC declares a lap record evidence role plus lap-start and session-start references, declared time classes, freshness/slot limits, and bounds. When a compatible envelope arrives, the bridge creates compatible SIA material. The evaluator only considers it for a decision instance whose scope matches. A missing reference, stale evidence, invalid constraint, or later revision produces a state/witness trail; it does not become a silently “confident” lap time.

## Tests and what they establish

SIA tests cover basic contracts, properties and formal invariants, Phase J semantics, hardening/durability/finality, and domain independence. PULSE integration tests cover bridge extraction, quality grading, agent event flow, API views, replay logical-time/WAL behavior, and SIA gating in fusion. They establish code behaviour—not an external certification of the integrity method.

**Remember:** SIA is a deterministic evidence-accounting kernel with durable, inspectable revisions. Its contract is a decision's evidence policy.
