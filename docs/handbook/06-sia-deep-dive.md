# SIA Core v3: Decision-Scoped Integrity Evaluation

SIA Core v3 is a pure-Python integrity kernel under `main/sia_core_v3/sia_core/`. Its job is deliberately narrower than “decide who is right” or “make a racing prediction”: given a declared evidence contract, scoped evidence, references, guards, and a knowledge time, it produces an explainable integrity assessment and revision history for a decision instance. PULSE's Agent 06 is an adapter and caller; it is not SIA itself. [A-SIA-01, A-SIA-02, A-SIA-03, A-PULSE-08]

## The mental model

The kernel separates five questions that a boolean `valid` flag would collapse:

1. **What decision is being evaluated?** A `DecisionInstance` binds a contract to a concrete scope (for example, session/driver/lap).
2. **What evidence is eligible?** `EvidenceAtom`s have role, value/unit, observation/time information, scope, source/processing origins, quality grade, and references.
3. **How should evidence combine?** A Decision Evidence Contract declares roles, formula, agreement/corroboration/freshness/constraint/fault policies.
4. **What was known when?** Knowledge time K is explicit; SIA can answer an as-of question rather than letting later revisions silently rewrite the past.
5. **How can a result be inspected?** Assessments include witnesses, validity timelines, revision reason, canonical content hash, previous record hash, and a record hash. [A-SIA-01, A-SIA-02, A-SIA-03]

```mermaid
flowchart LR
  C[DEC contract] --> I[Decision instance]
  A[Evidence atoms] --> L[Ledger]
  R[Reference facts] --> L
  G[Origin guards] --> L
  I --> E[Evaluator at knowledge time K]
  L --> E
  E --> V[Assessment: state, witnesses, timeline]
  V --> B[Bitemporal index + revision chain]
  B --> W[Optional SQLite WAL]
  B --> Q[latest, history, as-of, verify]
```

## The four-state algebra

`IntegrityState` is the central abstraction in `algebra.py`. The point is not to attach a vaguely “confidence-like” score. The kernel needs distinguishable outcomes for healthy support, uncertainty/not-yet-supported evidence, suspect/conflicting or deficient evidence, and degraded/failed conditions according to the declared lattice/combinators. Algebra helpers combine states using AND/OR/k-of-n forms and lift them into time-indexed `Timeline` values. [A-SIA-01]

Why not a boolean? Absence, stale evidence, wrong scope, unresolved conflict, and a hard quality failure have different operational implications. A boolean cannot say “wait for the slot deadline,” “this evidence disagrees,” or “this was known only after K.” Why not a percentage? A scalar can hide what failed; SIA emits stable witness codes/details so a reader can diagnose the condition. These are implementation-backed design consequences, not a claim that a four-state lattice is the only correct integrity model. [A-SIA-01, A-SIA-02]

## Scope and time are first-class

`model.py` normalises scopes and provides scope inclusion/projection rules. An atom for one driver/lap/session is not eligible for another merely because its numeric value looks relevant. `timeclass.py` provides typed temporal representations and permitted conversion paths; the evaluator asks whether an evidence value can be aligned to the contract’s requested basis before using it. Missing or mismatched references can become witnesses rather than hidden fallback assumptions. [A-SIA-01, A-SIA-02]

PULSE contributes the live/replay policy. `IntegrityAgent._event_knowledge_time()` derives a monotonic knowledge time from envelope times and avoids leaking the host wall clock into historical replay when ingest time was implicitly defaulted or implausibly far ahead. It can admit provisional session start information and supersede it when an authoritative `SESSION_STARTED` event arrives. [A-PULSE-08]

## Contract, ledger, evaluator, engine

| Layer | Important objects | Behaviour |
|---|---|---|
| Contract | `Contract`, `RoleSpec`, formula tree, freshness/agreement/corroboration/constraint/fault specs | Parses and validates a DEC before permissive evaluation can occur. |
| Ledger | admitted atoms, facts, guards, logical clock | Stores candidates with their knowledge time and rejects/records invalid admissions. |
| Evaluator | `evaluate_decision`, role results, witnesses | Selects scope/time-compatible support, detects freshness/agreement/corroboration/constraint conditions, returns state/timeline/explanation. |
| Engine | `IntegrityEngine` | Registers contracts, opens instances, admits material, ticks evaluations, tracks finality/quarantine, appends revisions. |
| Verdict | `Assessment`, `BitemporalIndex`, chain verification | Keeps latest/history/as-of and cryptographic linkage of revisions. |
| WAL | `SIAWALStore` | Persists/reconstructs the above under a session partition. |

The engine is stateful but deterministic with respect to supplied material/time. It owns no wall-clock reads for evaluation. The same evidence stream can therefore be replayed in a controlled way instead of being evaluated against an untracked current time. [A-SIA-02, A-SIA-03]

## From PULSE event to SIA assessment

1. Agent 06 receives a normalised PULSE envelope; `map_event_to_roles()` decides whether that type can contribute an integrity role. Unsupported events are filtered rather than forced into evidence. [A-PULSE-08]
2. It derives/reuses session/lap reference facts where appropriate, maps compatible envelopes to atoms through `integrity/bridge.py`, and assigns a quality grade from the envelope. [A-PULSE-08]
3. `IntegrityEngine.admit_atom()` accepts or rejects the atom under registered contracts/ledger policy. With accepted atoms, `tick(K)` evaluates open matching instances. [A-SIA-03]
4. If a decision's record hash/revision changed, Agent 06 maps that SIA assessment into a PULSE `Finding`. It attaches state, contract/decision ID, maturity/finality, witnesses, envelope, scope, and uncertainty—not a spurious tactical forecast. [A-PULSE-08]
5. The integrity finding can constrain PULSE fusion. It remains queryable through the integrity API, including history/as-of/chain checks. [A-PULSE-08]

## Worked example: a late and conflicting lap observation

Assume a lap-time contract requires a lap record role and time reference facts. A compatible initial envelope yields an atom within the decision scope. If another allowed atom has a disagreeing value within the relevant window, the evaluator creates conflict witnesses and reduces the integrity result according to contract policy. If the second fact only becomes known later, its revision is recorded at its knowledge time; an as-of query before that time returns the earlier historical state. If the necessary `lap_start` or session reference cannot align a candidate's typed time, the evaluator reports missing-reference/time-basis witnesses rather than pretending the sample is equivalent. [A-SIA-02, A-SIA-03, A-PULSE-08]

## Finality and durability

An assessment revision chain is append-only at the record level: new evidence changes the head through a new revision linked to the prior record hash. `BitemporalIndex` supports latest and as-of selection. The engine also has finality/quarantine concepts; post-finality material is a policy-sensitive condition, not a reason to silently alter a sealed conclusion. [A-SIA-03]

With a configured WAL path, `SIAWALStore` uses SQLite WAL and persists session-scoped contracts, atoms, facts, guards, decisions, assessment revisions, and quarantine records. Recovery reads this material in sequence and rebuilds the engine/index. The code sets `journal_mode=WAL` and `synchronous=NORMAL`; those are meaningful durability/performance settings, but the repository does not establish a backup, replication, or crash-consistency SLA beyond its tests. [A-SIA-04, E-OPEN-02]

## Validation and limitations

SIA tests cover core/property behavior, formal invariants, phase semantics, durability/hardening, and domain independence. PULSE integration tests exercise bridge/event/API behaviour. These are strong evidence that the described code paths have expected behaviour under supplied cases; they are not a mathematical proof that every contract policy matches every real-world governance rule. [B-SIA-01, B-PIPE-01]

## Common misconceptions

- **“HEALTHY means the racing claim is true.”** It means evidence satisfied a declared integrity policy at the recorded knowledge time.
- **“UNKNOWN is an error.”** It can be the correct representation of an open slot or insufficient evidence.
- **“Later data replaces history.”** Later data may produce a later revision; as-of queries preserve the earlier knowledge state. [A-SIA-03]
- **“SIA's hash chain authenticates upstream sources.”** It protects the chain of the stored SIA records, not provenance beyond what was admitted. [A-SIA-04]

**After this chapter, an owner should be able to explain the difference between evidence quality, decision integrity, revision history, and domain truth.**
