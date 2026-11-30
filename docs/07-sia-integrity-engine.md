# 07 — SIA: the Scoped Integrity Algebra Engine (`sia_core_v3`)

> **Terms.** *Evidence atom*: one observation (e.g. "lap time 92.805 s for car 44, lap 12, from source PITWALL"). *Reference fact*: a fact needed to interpret evidence (e.g. "session started at 14:00:00 UTC", "lap 12 started at elapsed 1,203.4 s"). *Guard fact*: a statement that a source has stalled or resumed. *Decision instance*: one concrete question, e.g. "is car 44's lap-12 time trustworthy?". *Contract*: the rules that say which evidence that question needs. *Valid time*: when something was true in the world. *Knowledge time* (K): when the system knew it. *Bitemporal*: indexed by both. *Hash chain*: each record contains the hash of the previous one, so altering history breaks every later link. *Lattice*: an ordered set with well-defined "and"/"or" combinations.

---

## 1. What it is and why it exists

SIA answers, for every decision, a single question: **is the evidence behind this decision adequate, and can we prove later what we concluded and when?** It is a pure-Python, standard-library-only package (`__version__ = "3.0.0"`) [Code: `main/sia_core_v3/sia_core/__init__.py`]. PULSE embeds it in Agent 06; CALIBRE's admission log can replay into it.

The module docstrings record what the "v3" design fixes relative to an older engine [Code]:

- instants are integers (microseconds), never ISO strings compared alphabetically (`canon.py`);
- a timeline is `UNKNOWN` before its first breakpoint instead of being retro-extended (`algebra.py`);
- constraints can relate *different* roles (e.g. lap time = end − start) and every contract setting is honoured (`contract.py`);
- independence of sources is derived from a lineage graph, not from provider-name prefixes (`model.py`, `contract.py`);
- re-evaluating unchanged knowledge never creates a new revision (`verdict.py`).

---

## 2. Data model

```mermaid
erDiagram
    CONTRACT ||--o{ ROLE : declares
    CONTRACT ||--o{ CONSTRAINT : declares
    CONTRACT ||--o{ DECISION_INSTANCE : instantiated_as
    DECISION_INSTANCE ||--o{ ASSESSMENT_REVISION : chain_of
    ROLE ||--o{ EVIDENCE_ATOM : filled_by
    ROLE ||--o{ REFERENCE_FACT : filled_by
    LEDGER ||--o{ EVIDENCE_ATOM : admits
    LEDGER ||--o{ REFERENCE_FACT : admits
    LEDGER ||--o{ GUARD_FACT : admits
    ORIGIN_REGISTRY ||--o{ EVIDENCE_ATOM : explains_lineage
```

*Figure 1 — Entities.* **How to read it:** a contract declares roles and constraints and is instantiated as decision instances (one per scope, e.g. per driver-lap). The ledger admits atoms, facts and guards; roles are filled by atoms or facts that match their scope; each decision instance accumulates a chain of assessment revisions. The origin registry describes which sources share upstream data.

| Object | Key fields | Identity |
|---|---|---|
| `EvidenceAtom` | role, value, unit, `observed_at`, typed time, scope, source origins, processing origins, processor family, transform version, raw event IDs, quality grade, supersedes | SHA-256 of canonical JSON of all fields (content-addressed) |
| `ReferenceFact` | fact type (`session_t0`, `lap_start`, `calibration_bias`, `track_geometry`, …), scope, value, unit, grade, origins, validity interval, uncertainty, rejection reason, supersedes | content-addressed |
| `GuardFact` | origin, `STALLED`/`RESUMED`, detected_at, epoch | content-addressed |
| `DecisionInstance` | `"<contract>@<scope values>"`, contract, scope, `opens_at` (scheduled valid-time slot), `registered_at` (knowledge time) | derived ID |

[Code: `sia_core/model.py`]

**Scopes** form a hierarchy: `SESSION` ⊂ `DRIVER_SESSION` ⊂ `DRIVER_LAP` ⊂ `SECTOR` ⊂ `ZONE`, keyed by `session_id`, `driver_id`, `lap_number`, `sector_number`, `zone_id`. Evidence only supports a decision if it carries all the decision's scope fields with equal values (*scope locality*); a broader fact (e.g. session-level) can apply to a narrower decision [Code: `scope_in`, `scope_covers`]. These field names are F1-specific; a non-F1 domain test runs at `SESSION` scope [Code: `tests/test_sia_domain_independence.py`].

**Typed time.** Timestamps carry a class: `ABSOLUTE_UTC`, `SESSION_ELAPSED`, `LAP_RELATIVE` (usable as time) and `LAP_DURATION`, `RECEIPT_TIME_ONLY`, `PROCESSING_TIME`, `UNKNOWN` (never usable as time). Conversion is allowed only through reference facts — lap-relative ↔ session-elapsed via `lap_start`; session-elapsed ↔ UTC via `session_t0` — and inherits their uncertainty and grade; a missing fact is reported, never invented [Code: `timeclass.py`].

**Origin lineage.** `OriginRegistry` maps each origin to its upstreams. Two observations are independent on the source axis only if the *closures* of their origins are disjoint. PULSE's default lineage makes `PITWALL`, `TRACINGINSIGHTS`, `F1_LIVE_TIMING`, `FASTF1_RESEARCH` and `TIMING_CONFIG` all depend on `F1_FOM_TIMING`, so agreement among them is not independent corroboration [Code: `pulse/integrity/bridge.py::DEFAULT_ORIGINS`].

---

## 3. The integrity lattice

```mermaid
flowchart LR
    D["DEGRADED - 0"] --> U["UNKNOWN - 1"] --> S["SUSPECT - 2"] --> H["HEALTHY - 3"]
```

*Figure 2 — Total order.* **How to read it:** states increase in trustworthiness left to right. `AND` takes the minimum, `OR` the maximum, `K_OF_N(k, …)` the k-th best [Code: `algebra.py`].

| State | Typical cause in the evaluator |
|---|---|
| `HEALTHY` | All required roles present, fresh, agreeing, constraints satisfied, required corroboration and resilience met |
| `SUSPECT` | Disagreement between sources, constraint violation, insufficient corroboration, low-grade evidence, ambiguous reference, future-dated observation, stale beyond soft freshness, insufficient resilience |
| `UNKNOWN` | Required evidence not yet available while the slot is still open |
| `DEGRADED` | Slot deadline passed with no usable evidence; beyond hard freshness; constraint unevaluable at cutoff; reference validity expired |

[Code: `evaluator.py`]. Note: an older document states that conflicting evidence yields `DEGRADED`; in the code, conflicts and constraint violations yield **`SUSPECT`** [Doc: `22acdd6:docs/research/SCIENTIFIC_FOUNDATIONS.md` vs Code: `evaluator.py`].

**Known masking.** Because the order is total, `AND(UNKNOWN, SUSPECT) = UNKNOWN` and `OR(DEGRADED, UNKNOWN) = UNKNOWN`. These cases are tested explicitly, and the design decision to keep the scalar lattice (rather than a multi-dimensional one) is recorded as PULSE-ADR-010 [Code: `tests/test_formal_invariants.py`, `test_phase_j_sia_semantics.py`; Doc].

**Superposition (envelope).** While slots are open, each role has a *set* of states it could still become; sets are combined pointwise and the result's minimum and maximum form the **envelope** (`lower`, `upper`). The docstring is explicit that this "quantum-logic flavour" is "purely classical and deterministic" [Code: `algebra.py`].

**Timelines.** Each role and each decision has a step function over valid time; the decision timeline is the formula applied pointwise to role timelines, then the minimum with every constraint timeline [Code: `Timeline.combine`, `evaluate_core`].

---

## 4. Contracts

A contract is a dictionary parsed by `parse_contract` and checked by `validate_contract` [Code: `contract.py`]:

| Element | Meaning |
|---|---|
| `formula` | e.g. `AND(lap_record, lap_start, session_t0)`; supports `AND`, `OR`, `K_OF_N(k, …)` |
| roles | `kind` (evidence/reference), scope class, required time class, admissible source origins, agreement (`abs_diff` / `relative_diff` / `discrete_equality` with tolerance), freshness (soft / hard age), slot (deadline, allowed lateness), corroboration (`INFORMATIONAL` / `MANDATORY`, minimum source and processing depth) |
| constraints | `bounds`, `abs_diff`, `ratio`, `equals`, `linear`, `interval` across roles; optional `uncertainty` guard band |
| fault model | `diagnosis_budget` f (max faulty origins to blame), `resilience_requirement` k (must stay healthy after losing any k origins), `report_k` |
| window | simultaneity window for grouping observations |

Validation rejects contracts with orphan/undefined roles, bad units/tolerances, illegal time classes, invalid freshness/slots, role scope finer than the decision, bad constraints, impossible corroboration depths, independence over-claims given a common upstream, invalid role kinds, invalid fault models (codes `E_V01`–`E_V12`) [Code].

### 4.1 The five runtime contracts (PULSE)

| Contract | Scope | Formula | Notable rules |
|---|---|---|---|
| `lap_time` | driver-lap | AND(lap_record, lap_start, session_t0) | lap time 1–300 s; agreement ±0.15 s; freshness 10/30 s; slot 15 s + 60 s lateness |
| `pit_speed` | sector | AND(timing_speed, vehicle_speed, configured_distance, track_geometry, calibration_bias) | **mandatory** corroboration for both speeds; ratio timing/vehicle within 3 %; configured vs surveyed distance within 10 cm; speed ≤ 80.5 kph with ±0.15 guard band; resilience 1 |
| `sector_time` | sector | sector_record | 0.5–120 s |
| `driver_position` | driver-lap | position_report | discrete equality |
| `weather_observation` | session | weather_reading | ±1 °C; window 5 s |

Session-type selection: race/sprint use all five; qualifying drops `pit_speed`; practice uses lap, sector and weather [Code: `pulse/integrity/contracts.py`]. CALIBRE defines a separate library of 13 contracts (C01–C13) that the runtime does not load ([08](08-calibre-core-durability-and-verification.md)).

---

## 5. Evaluation: five stages

`evaluate_decision(contract, instance, ledger, registry, config, K)` is a **pure function** of the contract, the evidence admitted with knowledge time ≤ K, and K; it reads no clock and does no I/O [Code: `evaluator.py` docstring].

```mermaid
flowchart TB
    S1["1 Role leaves - select in-scope evidence, apply supersession, resolve typed time, freshness and slot timelines, agreement, corroboration depth"]
    S2["2 Constraints - bounds, ratios, differences across roles"]
    S3["3 Diagnosis - which origins could explain all conflicts within budget f"]
    S4["4 Resilience - remove any k source origins and re-evaluate"]
    S5["5 Envelope and finality - possible states, maturity, FINAL when every slot closed"]
    S1 --> S2 --> S3 --> S4 --> S5
```

*Figure 3 — Evaluation pipeline.* **How to read it:** each stage consumes the previous one's results; stage 3 may exclude observations and re-run stages 1–2.

1. **Role leaves.** Evidence is filtered by role, scope and `kt ≤ min(K, cutoff)`; superseded atoms are removed (only if the superseder shares the processor family or a source origin, and without cycles); quality, admissible origin, time class and reference availability are checked, each failure producing a named *witness* (`LOW_QUALITY_EVIDENCE`, `INADMISSIBLE_ORIGIN`, `ILLEGAL_TIME_CLASS`, `MISSING_REFERENCE_FACT`, `AMBIGUOUS_REFERENCE_FACT`, `FUTURE_DATED_OBSERVATION`, `TIME_BASIS_MISMATCH`). With no usable evidence the role is `UNKNOWN` until the slot deadline and `DEGRADED` after (earlier if guards say all admissible origins stalled). With evidence: disagreeing pairs become conflict edges (`UNRESOLVED_CONFLICT` → `SUSPECT`); **corroboration depth** = size of the largest set of mutually agreeing observations with pairwise-disjoint origins, minus one, computed separately on source and processing axes (Bron–Kerbosch clique search); a mandatory requirement not met → `INSUFFICIENT_CORROBORATION` (`SUSPECT`); late admissions → `LATE_EVIDENCE_ADMITTED`; freshness turns the role `SUSPECT` after the soft age and `DEGRADED` after the hard age.
2. **Constraints.** Violations → `CONSTRAINT_VIOLATION` (`SUSPECT`) and a conflict edge; missing operands → `CONSTRAINT_UNEVALUABLE` (`UNKNOWN`, then `DEGRADED` at cutoff). For `bounds` with an `uncertainty`, a value within the guard band of a threshold produces a `WITHIN_UNCERTAINTY` witness, but the state remains `HEALTHY` (Phase K DEF-04, still present) [Code].
3. **Diagnosis.** Hypotheses are sets of at most *f* dependency tokens that touch every conflict edge; an observation is excluded only if **every** inclusion-minimal hypothesis removes it — otherwise the result is `DIAGNOSIS_AMBIGUOUS` and nothing is excluded ("two sources conflict" never picks a winner) [Code: `diagnose`; tests `test_two_sources_conflict_is_ambiguous_never_picks_a_winner`].
4. **Resilience ("possible worlds").** If the decision is `HEALTHY` at tuple completion, every combination of k source origins (k ≤ 2) is removed and the decision re-evaluated; origins whose single loss breaks it are reported as `COMMON_CAUSE_EXPOSURE`; if the contract requires resilience k and the worst case is not healthy, the decision is capped at `SUSPECT` with `INSUFFICIENT_RESILIENCE` [Code].
5. **Envelope and finality.** Closed roles contribute one state; open roles contribute their remaining possibilities; maturity is `TUPLE_RESOLVED` (all slots closed), `STATE_RESOLVED` (lower = upper) or `OPEN`; **`finality_status = FINAL` when every role's slot has closed** (K ≥ deadline + lateness) [Code].

The output content (schema `calibre.sia.assessment/3.0`) contains the decision ID, contract reference with its definition hash, scope, validity timeline, maturity, finality, envelope, per-role details, constraint timelines, diagnosis, resilience profile, witnesses, derived limitations and the evidence frontier. It deliberately contains no evaluation-time-dependent prose [Code].

---

## 6. Revisions, hash chain and bitemporal queries

`IntegrityEngine.evaluate(instance, K)` [Code: `engine.py`]:

- refuses a K earlier than the last evaluation of that instance ("use `as_of()` for historical queries");
- if the new content hash equals the head's, records nothing new (no churn);
- otherwise appends a revision with reason `INITIAL`, `CONTRACT_CHANGE`, `FINALIZED`, `LATE_EVIDENCE`, `EVIDENCE_CHANGE` or `CLOCK_EVENT`;
- seals the instance when final.

Each revision stores `content_hash = SHA256(JCS(content))` and `record_hash = SHA256(JCS{content_hash, previous_record_hash, revision_number, knowledge_time, reason})`, starting from a genesis of 64 zeros [Code: `verdict.py`]. **JCS** is RFC 8785 JSON canonicalisation (sorted keys, ECMAScript number formatting), implemented in `canon.py`. `verify_chain` checks numbering, links, both hashes and non-decreasing knowledge time.

```mermaid
sequenceDiagram
    participant Q as Query
    participant B as BitemporalIndex
    Q->>B: as_of decision, K
    B-->>Q: latest revision whose knowledge_time is at most K
    Q->>B: state_as_of decision, valid time V, K
    B-->>Q: that revision's timeline evaluated at V
```

*Figure 4 — Bitemporal query.* **How to read it:** *K* picks which revision you would have seen at that moment; *V* picks a point on that revision's view of the world. Answers for past K never change, because the ledger refuses knowledge-time regression [Code: `ledger.py`].

**Tick scheduling.** `tick(K)` re-evaluates open instances that received evidence ("dirty") or reached their next wake time (a timeline change, deadline or cutoff), so freshness expiry and deadlines take effect without new events [Code].

---

## 7. Admission, finality quarantine and durability

**Ledger admission** rejects only structurally broken items (bad content hash, no provenance, non-finite value, malformed or regressing knowledge time) and admits everything else so the verdict can name the reason [Code: `ledger.py` docstring].

**Pre-admission finality quarantine.** Before admitting an atom/fact, the engine checks whether it targets a sealed decision with no open alternative; if so it is *not* written to the ledger but recorded with code `POST_FINALITY_QUARANTINED` in `finality_violations`, `quarantined_items` and the WAL quarantine table [Code: `engine.py::admit_atom`, `admit_fact`]. Residual issue: the fact check does not test scope (Phase K DEF-01, partly fixed) [Code].

**Voiding.** `void_decision` seals a decision with a `VOIDED` witness when absence is legitimate (e.g. a red-flagged session) [Code].

**SQLite WAL store** (`wal.py`, journal mode WAL, synchronous NORMAL):

```mermaid
erDiagram
    SIA_CONTRACTS {
        text session_id
        text contract_id
        text version
        int epoch
        text contract_json
    }
    SIA_DECISIONS {
        text session_id
        text instance_id
        text contract_id
        text scope_json
        int opens_at
        int registered_at
        int auto
    }
    SIA_ATOMS {
        text session_id
        int seq
        text atom_id
        int kt
        text atom_json
    }
    SIA_FACTS {
        text session_id
        int seq
        text fact_id
        int kt
        text fact_json
    }
    SIA_GUARDS {
        text session_id
        int seq
        text guard_id
        int kt
        text guard_json
    }
    SIA_ASSESSMENTS {
        text session_id
        text instance_id
        int revision_number
        text content_json
        text content_hash
        text previous_record_hash
        int knowledge_time
        text reason
        text record_hash
        int evaluated_at
    }
    SIA_QUARANTINE {
        int id
        text session_id
        text item_kind
        text item_id
        text decision_instance_id
        int kt
        text code
        text payload_json
    }
```

*Figure 5 — WAL tables (from the `CREATE TABLE` statements; the database files were not opened).* **How to read it:** every table is partitioned by `session_id`. Items are written one by one with `INSERT OR IGNORE`; `sync_engine` replaces a session's rows with a full snapshot in one transaction (used after seeks); `load_engine` rebuilds an engine by re-admitting items in sequence order (re-checking content hashes) and reloading revision chains [Code].

---

## 8. PULSE integration: Agent 06 and the bridge

**Bridge** (`pulse/integrity/bridge.py`) [Code]:

| Event type | SIA role(s) |
|---|---|
| `LAP_COMPLETED`, `DRIVER_LAP_DATA` | `lap_record` |
| `SECTOR_COMPLETED`, `SECTOR_TIME` | `sector_record` |
| `SPEED_TRAP`, `PIT_SPEED` | `timing_speed` |
| `CAR_TELEMETRY`, `CAR_TELEMETRY_SAMPLE` | `vehicle_speed` |
| `DRIVER_TELEMETRY` | `vehicle_speed`, `position_report` |
| `POSITION_UPDATE`, `INTERVAL_UPDATE` | `position_report` |
| `WEATHER_OBSERVATION` | `weather_reading` |

Quality grade = the worse of interpretation (observed/derived → healthy; inferred/predicted → suspect) and completeness (complete → healthy; partial/unknown → suspect; otherwise degraded). The provider becomes the **single** source origin (e.g. `PULSE_SYNTHETIC_SIM` → `SYNTHETIC_SIM`, `LAB_COMPOSED_ARCHIVE` → `LAB_ARCHIVE`, `F1_LIVE_TIMING` kept) — so runtime corroboration depth is normally zero. The replay run suffix is stripped from event IDs, so the same observation in two replay runs is the same atom [Code].

**Agent** (`pulse/integrity/agent.py`) [Code]:

1. Derive knowledge time from `ingest_time_utc` when explicitly set and not implausibly late, else from event time; never from the host clock; monotone.
2. Admit `session_t0` (provisional from the first event, superseded by the official `SESSION_STARTED`) and `lap_start` (event time minus lap duration) reference facts with origin `PULSE_PIPELINE`.
3. Throttle repeated healthy position/speed heartbeats (same position and status within 12 s).
4. Admit atoms (decisions open automatically from the first matching evidence), run `tick(K)`, and emit an `INTEGRITY_ASSESSMENT` finding for each revision whose record hash changed. The finding carries `integrity_state`, `finality_status`, hashes, primary witness, witness count, envelope and scope — **not** roles, resilience or diagnosis (DEF-03). Status mapping: `HEALTHY`→`CONFIRMED`, `SUSPECT`/`UNKNOWN`→`UNRESOLVED`, `DEGRADED`→`PROVISIONAL`.
5. Provide query methods for the API, WAL pause/sync for seeks, checkpoint export/restore, and three isolated **lab scenarios**: `monaco_pit_bias` (configured loop distance 2,692 cm vs surveyed 2,615 cm), `late_reference_fact`, `silent_feed_guard` (stalled upstream) [Code: `run_lab_scenario`].

---

## 9. API

`/api/integrity/summary`, `/ledger`, `/contracts`, `/decisions`, `/verdicts`, `/verdicts/{id}`, `/verdicts/{id}/history`, `/verdicts/{id}/explain`, `/verdicts/{id}/as-of?knowledge_time=…`, `/verify`, `/quarantine` (GET), `/lab-scenario` (POST, API key) [Code: `pulse/integrity/router.py`]. Explanations are deterministic templates (`verdict.explain`).

---

## 10. Evidence

90 test functions [Code: `main/sia_core_v3/tests/`]: canonical JSON vectors; lattice laws (exhaustive); typed-time conversions; contract validation; ledger admission and tamper rejection; corroboration and common-cause cases; diagnosis; resilience; Monaco distance and speed-inflation scenarios; population calibration bias; freshness expiry by clock; post-finality quarantine; hash-chain tamper and reorder detection; replay equivalence; cadence-independent hashes; WAL durability and tamper detection; supersession hijack protection; a clinical ICU telemetry domain-independence test. Benchmarks: 0 hash mismatches across replay and sustained Kafka runs; WAL restart restores 625 decisions in 0.75 s with exact hash match [Code: `reports/benchmarks/phase_j_replay_benchmarks.json`].

## 11. Limitations

- Scalar masking (by design); fusion consumes only the scalar state.
- Guard-band constraints do not downgrade to `SUSPECT` (DEF-04).
- Fact quarantine ignores scope (DEF-01 residual).
- `auto_open` makes slot opening depend on first-evidence arrival.
- Scope field names are F1-specific.
- The witness registry module (`witnesses.py`) is documentation only — the engine does not use it, and several listed codes are never emitted [Code].
- SIA plus WAL accounts for ~89 % of cold-seek time and limits end-to-end throughput [Code: benchmark JSON].
- Hashes provide tamper *evidence* of consistency, not authenticated authorship (no signatures).
