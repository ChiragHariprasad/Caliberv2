# Phase K Independent Audit — Workstream B: SIA Core v3 Reproduction & Semantic Verification

**Auditor Role:** Workstream B (`sia-auditor`)  
**Repository:** `E:\Caliberv2` (`pulse-phase-j-rc`, commit `fbc05d3492215a3ede0c09e421b8032f1b720388`)  
**Mode:** Strictly Read-Only / Audit-Only (zero tracked code, test, doc, benchmark JSON, or `data/sia_ledger.sqlite` modifications; all SQLite WAL experiments executed against ephemeral `tempfile.TemporaryDirectory()` paths and `PULSE_SIA_WAL_PATH=""`)  
**Primary Artifacts:**
- Full SIA test log: [`logs/sia_tests.log`](file:///E:/Caliberv2/reports/phase_k_independent_audit/logs/sia_tests.log)
- Backend SIA & Fusion test log: [`logs/sia_backend_integration.log`](file:///E:/Caliberv2/reports/phase_k_independent_audit/logs/sia_backend_integration.log)
- Controlled experiment outputs: [`raw/sia_experiments.json`](file:///E:/Caliberv2/reports/phase_k_independent_audit/raw/sia_experiments.json), [`logs/sia_experiments.log`](file:///E:/Caliberv2/reports/phase_k_independent_audit/logs/sia_experiments.log), [`raw/sia_followup_experiments.json`](file:///E:/Caliberv2/reports/phase_k_independent_audit/raw/sia_followup_experiments.json)

---

## 1. Executive Summary

All **`276 / 276`** tests under [`sia_core_v3/tests/`](file:///E:/Caliberv2/sia_core_v3/tests) passed in **`1.99s`** (plus **`23 / 23`** backend SIA integration, `ConsequenceFusionEngine`, and replay-durability tests in **`11.80s`** under `PULSE_TRANSPORT_MODE=MEMORY` and `PULSE_SIA_WAL_PATH=""`).

Independent source inspection and isolated controlled experiments (`B1`–`B5`) reproduced **`7` of `8`** Phase J SIA claims (`SIA-001`, `SIA-002`, `SIA-003`, `SIA-005`, `SIA-006`, `SIA-007`, `SIA-008` as `REPRODUCED` within their stated kernel scope) and graded **`SIA-004`** (`Pre-admission finality quarantine`) as **`PARTIALLY_REPRODUCED`** due to a verified defect in [`IntegrityEngine._has_open_target_for_fact()`](file:///E:/Caliberv2/sia_core_v3/sia_core/engine.py#L180-L194). Across the codebase and documentation, the audit uncovered **five concrete discrepancies** not caught by existing Phase J tests:

1. **Pre-admission quarantine fails for `ReferenceFact` (`SIA-004`, Critical):** [`engine.py`](file:///E:/Caliberv2/sia_core_v3/sia_core/engine.py#L180-L194) omits `ScopeClass` from its imports (`from .model import ...` on lines `18–19`), triggering an unhandled **`NameError: name 'ScopeClass' is not defined`** at line `192` whenever `admit_fact()` runs with default `EngineConfig(auto_open=True)`, a sealed matching decision exists, and no open instance holds `r.fact_type` (`IntegrityAgent._maybe_admit_session_t0()` catches and silently swallows this `NameError`!). Furthermore, lines `182–187` do not check `scope_in` / `scope_covers` against `inst.scope_dict`, so any unrelated open decision (even in another session or another driver/lap) carrying `fact_type` bypasses pre-admission quarantine and mutates `Ledger`.
2. **`ConsequenceFusionEngine` does NOT read `EvalOutput.content` multidimensionally (`SIA-001` / `SIA-002`, Significant):** [`IntegrityAgent._emit_integrity_finding()`](file:///E:/Caliberv2/backend/pulse/integrity/agent.py#L561-L579) omits `roles`, `witnesses`, `resilience`, and `diagnosis` from `Finding.result`, and [`ConsequenceFusionEngine`](file:///E:/Caliberv2/backend/pulse/agents/fusion.py#L267-L298) reads **only scalar `integrity_state` and `finality_status`** (plus string `primary_witness` for conflict text). Consequently, in `OR(DEGRADED, UNKNOWN)` (`and`/`or` scalar masking), `EvalOutput.content` retains `LOW_QUALITY_EVIDENCE` (`DEGRADED`), yet `Fusion` emits `PROVISIONAL` (`SIA_INTEGRITY_UNKNOWN`) rather than `REJECTED`.
3. **Pattern P3 guard bands (`WITHIN_UNCERTAINTY`) leave constraint state `HEALTHY` inside `[lo, hi]` (`SIA-001`, Moderate):** Contrary to [`SCIENTIFIC_FOUNDATIONS.md`](file:///E:/Caliberv2/docs/research/SCIENTIFIC_FOUNDATIONS.md#L30) (`"Pattern P3 guard bands -> SUSPECT"`), [`evaluator.py`](file:///E:/Caliberv2/sia_core_v3/sia_core/evaluator.py#L520-L548) sets `state = S.HEALTHY if ok else S.SUSPECT` while merely appending `"WITHIN_UNCERTAINTY"` to witnesses. Inside `[80.35, 80.50]` on `pit_speed_bounds` (`hi=80.5, uncertainty=0.15`), `integrity_state` stays `HEALTHY` and `primary_binding_witness` reports `MUTUAL_AGREEMENT_VALIDATED`. Moreover, [`contracts.py`](file:///E:/Caliberv2/sia_core_v3/sia_core/contract.py#L257) converts `lo`, `hi`, `tolerance` to `Decimal` but leaves `uncertainty` as a `float` (`0.15 < Decimal('0.15')`), missing exact boundary `80.35` (`|80.35 - 80.5| = 0.15`).
4. **Documentation inaccuracy on `ReferenceFact` provenance closure (`SIA-003`, Minor):** [`SCIENTIFIC_FOUNDATIONS.md`](file:///E:/Caliberv2/docs/research/SCIENTIFIC_FOUNDATIONS.md#L30) claims `"graph resilience closure operates over Atom origins"`, whereas [`evaluator.py`](file:///E:/Caliberv2/sia_core_v3/sia_core/evaluator.py#L257) (`lookup_fact`), [`evaluator.py`](file:///E:/Caliberv2/sia_core_v3/sia_core/evaluator.py#L432-L433) (`_eval_reference`), and [`evaluator.py`](file:///E:/Caliberv2/sia_core_v3/sia_core/evaluator.py#L573) / [`L646`](file:///E:/Caliberv2/sia_core_v3/sia_core/evaluator.py#L646) **do** propagate `OriginRegistry` closures over `ReferenceFact.origins` into `core.deps` and `critical_origins` resilience simulation (verified empirically). Conversely, `_eval_reference` skips `admissible_source_origins` and `corroboration` enforcement.
5. **Minor replay/verification boundaries (`SIA-005` / `SIA-006` / `SIA-007`):**
   - Under `EngineConfig(auto_open=True)`, [`IntegrityEngine._auto_open()`](file:///E:/Caliberv2/sia_core_v3/sia_core/engine.py#L135-L144) initializes `opens_at = atom.observed_at` from the first arriving atom; reordered atoms with differing `observed_at` values change `opens_at`, `deadline`, `cutoff`, `content_hash`, and `record_hash`.
   - [`SIAWALStore`](file:///E:/Caliberv2/sia_core_v3/sia_core/wal.py#L43-L44) configures `PRAGMA journal_mode=WAL` and `PRAGMA synchronous=NORMAL` (`1`, not `FULL` `2`).
   - [`IntegrityEngine.verify_incremental(cached_lengths)`](file:///E:/Caliberv2/sia_core_v3/sia_core/engine.py#L415-L425) skips re-verifying chains whose length equals `cached_lengths[iid]`, so in-memory content tampering without a length change is missed when reusing a stale `cached_lengths` dict (though caught on fresh `{}` or `verify()`).
   - [`contract.py`](file:///E:/Caliberv2/sia_core_v3/sia_core/contract.py#L280) lazily executes `import yaml` inside `load_contract_yaml()` (the sole non-stdlib import in `sia_core_v3`, while dict/JSON execution paths remain 100% Python stdlib).

---

## 2. SIA Test Suite Execution (`sia_core_v3/tests/` & Backend SIA Integration)

### 2.1 Commands Executed

```powershell
$env:PYTHONPATH="E:\Caliberv2;E:\Caliberv2\backend;E:\Caliberv2\sia_core_v3"
Set-Location E:\Caliberv2

# Full SIA Core v3 suite
python -m pytest sia_core_v3/tests/ -v --durations=0 --tb=short 2>&1 `
  | Tee-Object -FilePath reports\phase_k_independent_audit\logs\sia_tests.log

# Per-file exact counts & durations (appended to logs\sia_tests.log)
foreach ($f in (Get-ChildItem sia_core_v3/tests/test_*.py | Sort-Object Name)) {
  python -m pytest $f.FullName -v --durations=0 --tb=short
}

# Isolated backend SIA + Fusion + Replay-Durability verification (no disk data/sia_ledger.sqlite writes)
$env:PULSE_TRANSPORT_MODE="MEMORY"; $env:PULSE_SIA_WAL_PATH=""
python -m pytest backend/tests/test_integrity.py backend/tests/test_fusion.py `
  backend/tests/test_phase_i_replay_and_durability.py -v --durations=0 --tb=short 2>&1 `
  | Tee-Object -FilePath reports\phase_k_independent_audit\logs\sia_backend_integration.log
```

### 2.2 Observed Test Counts & Durations

| Test Target | Passed | Failed | Skipped | Duration | Source Log |
|---|---:|---:|---:|---:|---|
| `sia_core_v3/tests/` (combined) | **276** | **0** | **0** | **1.99s** | [`sia_tests.log`](file:///E:/Caliberv2/reports/phase_k_independent_audit/logs/sia_tests.log#L306) |
| `test_core.py` | 72 | 0 | 0 | 0.56s | [`sia_tests.log`](file:///E:/Caliberv2/reports/phase_k_independent_audit/logs/sia_tests.log#L403) |
| `test_formal_invariants.py` | 8 | 0 | 0 | 0.45s | [`sia_tests.log`](file:///E:/Caliberv2/reports/phase_k_independent_audit/logs/sia_tests.log#L432) |
| `test_phase_j_sia_semantics.py` | 3 | 0 | 0 | 0.25s | [`sia_tests.log`](file:///E:/Caliberv2/reports/phase_k_independent_audit/logs/sia_tests.log#L453) |
| `test_properties.py` | 187 | 0 | 0 | 1.44s | [`sia_tests.log`](file:///E:/Caliberv2/reports/phase_k_independent_audit/logs/sia_tests.log#L675) |
| `test_sia_domain_independence.py` | 1 | 0 | 0 | 0.37s | [`sia_tests.log`](file:///E:/Caliberv2/reports/phase_k_independent_audit/logs/sia_tests.log#L695) |
| `test_sia_durability_and_hardening.py` | 5 | 0 | 0 | 1.22s | [`sia_tests.log`](file:///E:/Caliberv2/reports/phase_k_independent_audit/logs/sia_tests.log#L722) |
| `test_integrity.py` + `test_fusion.py` + `test_phase_i_replay_and_durability.py` | 23 | 0 | 0 | 11.80s | [`sia_backend_integration.log`](file:///E:/Caliberv2/reports/phase_k_independent_audit/logs/sia_backend_integration.log) |

---

## 3. Claim-by-Claim Phase J SIA Audit (`SIA-001` .. `SIA-008`)

| Claim ID | Original Claim & Source | Exact Verification Command | Expected Result | Actual Observed Result | Verdict | Confidence |
|---|---|---|---|---|---|---|
| **SIA-001** | Scalar lattice projection limitations documented ([`SCIENTIFIC_FOUNDATIONS.md`](file:///E:/Caliberv2/docs/research/SCIENTIFIC_FOUNDATIONS.md#L15-L42)) | `python -m pytest sia_core_v3/tests/test_phase_j_sia_semantics.py sia_core_v3/tests/test_formal_invariants.py -v` + B3 experiments | `DEGRADED < UNKNOWN < SUSPECT < HEALTHY`, distributive axioms, and `AND(SUSPECT, UNKNOWN)=UNKNOWN`, `OR(DEGRADED, UNKNOWN)=UNKNOWN` masking documented | All 64 `(a,b,c)` triples satisfy bounded distributive lattice laws; `and_state(SUSPECT, UNKNOWN)=UNKNOWN` and `or_state(DEGRADED, UNKNOWN)=UNKNOWN` verified; masking limitations documented in §1.1. **Caveat:** §1.1 line 30 inaccurately states Pattern P3 guard bands yield `SUSPECT`, whereas [`evaluator.py:524-542`](file:///E:/Caliberv2/sia_core_v3/sia_core/evaluator.py#L524-L542) leaves in-bounds guard bands `HEALTHY` (`80.45`, `80.50`) and skips exact `80.35`/`80.65` due to `Decimal` vs `float` comparison. | **REPRODUCED** *(with P3 caveat)* | High |
| **SIA-002** | Multidimensional retained in `EvalOutput.content` ([`evaluator.py`](file:///E:/Caliberv2/sia_core_v3/sia_core/evaluator.py#L703-L722)) | `python -m pytest sia_core_v3/tests/test_phase_j_sia_semantics.py -v` + B3.4 `ConsequenceFusionEngine` experiment | `content` dict contains `roles`, `witnesses`, `envelope`, `resilience`, `finality` | `EvalOutput.content` retains `roles`, `witnesses`, `envelope`, `resilience`, `diagnosis`, `constraints`, `finality_status` (exact key is `finality_status`, not `finality`), and `_project_multidim()` recovers `(PARTIAL, CONFLICTED, UNCORROBORATED, OPEN)` when scalar rank is `UNKNOWN`. **Critical Integration Gap:** [`IntegrityAgent._emit_integrity_finding()`](file:///E:/Caliberv2/backend/pulse/integrity/agent.py#L561-L579) omits `roles`/`witnesses`/`resilience`/`diagnosis` from `Finding.result`, and [`ConsequenceFusionEngine`](file:///E:/Caliberv2/backend/pulse/agents/fusion.py#L267-L298) reads only scalar `integrity_state` + `finality_status` (misclassifying `OR(DEGRADED, UNKNOWN)` as `PROVISIONAL` instead of `REJECTED`). | **REPRODUCED** *(kernel-only; unconsumed in Fusion)* | High |
| **SIA-003** | `OriginRegistry` common-cause collapse ([`model.py`](file:///E:/Caliberv2/sia_core_v3/sia_core/model.py#L89-L127), [`evaluator.py`](file:///E:/Caliberv2/sia_core_v3/sia_core/evaluator.py#L146-L153)) | `python -m pytest sia_core_v3/tests/test_formal_invariants.py sia_core_v3/tests/test_phase_j_sia_semantics.py -v` + B2 experiments | Shared upstream sources collapse to effective independent count `1` (`source_depth=0`) | Diamond 4-hop DAGs & cycles terminate; `PITWALL` + `TRACINGINSIGHTS` sharing `F1_FOM_TIMING` yield `max_independent=1`, `source_depth=0`, `critical_origins=['S:F1_FOM_TIMING']`, `COMMON_CAUSE_EXPOSURE`, `INSUFFICIENT_RESILIENCE` (`SUSPECT`). Empty `OriginRegistry({})` yields `source_depth=1` (`HEALTHY`), confirming explicit config is required. **Doc discrepancy:** `OriginRegistry` resilience closure ALSO includes `ReferenceFact.origins` (`evaluator.py:257,432,573,646`), contradicting `SCIENTIFIC_FOUNDATIONS.md:30`. | **REPRODUCED** | High |
| **SIA-004** | Pre-admission finality quarantine ([`engine.py`](file:///E:/Caliberv2/sia_core_v3/sia_core/engine.py#L180-L273)) | `python -m pytest sia_core_v3/tests/test_sia_durability_and_hardening.py -v` + B4.1 experiments | Late items quarantined before `Ledger` admission; prior verdicts invariant | **Reproduced for `EvidenceAtom`s:** late atoms return `QUARANTINED`, `POST_FINALITY_QUARANTINED`, leaving `ledger.counts()` and `record_hash` invariant. **Failed for `ReferenceFact`s:** (1) [`engine.py:192`](file:///E:/Caliberv2/sia_core_v3/sia_core/engine.py#L192) raises unhandled **`NameError: name 'ScopeClass' is not defined`** under default `auto_open=True` when matching instances are sealed and no open instance holds `fact_type` (`IntegrityAgent` silently swallows this error); (2) lines `182–187` omit `scope_in`/`scope_covers`, so any unrelated open instance with the same `fact_type` (even across sessions/drivers/laps) bypasses pre-admission quarantine and mutates `Ledger`. | **PARTIALLY_REPRODUCED** | High |
| **SIA-005** | Deterministic WAL/Kafka replay invariants ([`wal.py`](file:///E:/Caliberv2/sia_core_v3/sia_core/wal.py#L34-L510)) | `python -m pytest sia_core_v3/tests/test_sia_durability_and_hardening.py sia_core_v3/tests/test_properties.py -v` + B1.5 / B4.2–B4.5 | Bit-identical `verdict_hash` & `record_hash` on replay & recovery | Standalone `SIAWALStore` subprocess restart, corrupted `-wal` sidecar recovery, `export_state`/`restore_state`, and explicit-open shuffled replay produce **bit-identical** `content_hash` and `record_hash`. `RunMode.REPLAY` blocks 2026 `ingest_time_utc` leakage on 2021 events. **Nuances:** `auto_open=True` sets `opens_at = first atom's observed_at` (causing arrival-order sensitivity if `observed_at` differs); `PRAGMA synchronous=NORMAL`; `RunMode.SIMULATED` leaks explicit `ingest_time_utc`; live Kafka replay (`RPL-005`) is covered by Workstream A. | **REPRODUCED** *(WAL/kernel scope)* | High |
| **SIA-006** | 9 formal invariants pass ([`test_formal_invariants.py`](file:///E:/Caliberv2/sia_core_v3/tests/test_formal_invariants.py)) | `python -m pytest sia_core_v3/tests/test_formal_invariants.py -v --durations=0` | All 9 invariants pass across 8 tests | **8 passed in 0.45s** covering invariants 1–9. **Audit caveats:** (a) test invariant #4 only exercised `admit_atom` + direct `wal.save_quarantine` (missing the `admit_fact` defect); (b) `verify_incremental(cached_lengths)` matches `verify()` on fresh/growing chains, but returns `True` if in-memory content is mutated while `cached_lengths[iid] == len(chain)`. | **REPRODUCED** | High |
| **SIA-007** | Domain independence (ICU fixture) ([`test_sia_domain_independence.py`](file:///E:/Caliberv2/sia_core_v3/tests/test_sia_domain_independence.py)) | `python -m pytest sia_core_v3/tests/test_sia_domain_independence.py -v` + B5 AST scan & boiler fixture | ICU test passes with zero motorsport imports | **1 passed in 0.37s**; AST scan confirms zero `pulse`/`fastf1`/`openf1`/`calibre_core` imports in `sia_core_v3/sia_core/`; independent industrial boiler `ScopeClass.SESSION` contract evaluates cleanly (`HEALTHY`). **Caveats:** `contract.py:280` lazily imports `yaml` (PyYAML); ICU fixture encodes patient/window into F1 keys `driver_id`/`lap_number` under `DRIVER_LAP`. | **REPRODUCED** | High |
| **SIA-008** | `SCOPE_FIELDS` hardcodes F1 key names ([`model.py`](file:///E:/Caliberv2/sia_core_v3/sia_core/model.py#L29-L38)) | Inspect `model.py:29-38`, `ledger.py:70-117`, `engine.py:225-232` + B5 non-F1 sub-scope experiment | `driver_id`, `lap_number`, `sector_number`, `zone_id` hardcoded | Confirmed directly in `SCOPE_FIELDS` and `_ALIAS` (`model.py:29-38`), `Ledger` secondary indexes (`ledger.py:57-80, 94-116`), and `admit_atom` `_dirty` filter (`engine.py:225-232`). Native boiler sub-session keys `{'session_id': 'plant-7', 'boiler_id': 'B2', 'cycle_id': 'C9'}` under `DRIVER_LAP` raise `ValueError: scope ... lacks fields ('session_id', 'driver_id', 'lap_number')`. | **REPRODUCED** | High |

---

## 4. Detailed Findings by Sub-Workstream (Facts vs Source Code vs Interpretation)

### 4.1 B1 — Temporal Semantics, Bitemporal `as_of`, Supersession & Clock Invariance

#### Observed Facts (Isolated Experiments)
From [`sia_experiments.json`](file:///E:/Caliberv2/reports/phase_k_independent_audit/raw/sia_experiments.json#L2-L77) and [`sia_followup_experiments.json`](file:///E:/Caliberv2/reports/phase_k_independent_audit/raw/sia_followup_experiments.json):
- **Valid-time `Timeline` non-retro-extension (`b1_1`):** `Timeline([(100, HEALTHY), (200, SUSPECT)])` returned `UNKNOWN` at `99`, `HEALTHY` at `100`, and `SUSPECT` at `200`.
- **Bitemporal `as_of(K)` & Late Evidence (`b1_2`):**
  - Open at `K=0`, eval at `K=2` (`rev 1`, `UNKNOWN`), admit `r1` at `K=5`, eval at `K=6` (`rev 2`, `UNKNOWN`), admit `r2` inside `(deadline=15s, cutoff=45s]` at `K=20`, eval at `K=21` -> `rev 3`, `reason="LATE_EVIDENCE"`, `LATE_EVIDENCE_ADMITTED` witness present.
  - Querying `as_of(iid, ts(2))`, `as_of(iid, ts(6))`, `as_of(iid, ts(21))` after `rev 4` (`FINAL`) returned exact matching `record_hash` values for `r1`, `r2`, `r3` while leaving `ledger.clock` and `len(history)` strictly unchanged (`as_of_read_only_clock_and_len = true`).
  - When `evaluate()` was deferred until `K=10` after admitting an atom at `kt=5`, `as_of(iid, ts(4))` returned `None` (no revision existed yet with `knowledge_time <= ts(4)`), and `as_of(iid, ts(5))` returned `rev 1` (since `frontier = kt = ts(5)`).
  - An atom admitted at `kt=50s` (`> cutoff=45s`) prior to final `evaluate(iid, ts(51))` was accepted into `Ledger` (`horizon = min(K, cutoff) = 45s`) but ignored by evaluation (`final = DEGRADED / FINAL`).
- **Supersession & Cycles (`b1_3`):** Unauthorized supersession (`SRC_B`/`pB` targeting `SRC_A`/`pA`) preserved both atoms (`kept=2`); authorized supersession (`SRC_A`/`pA`) replaced `90.0` with `90.05` (`kept=1`); mutual cyclic supersession (`c1 <-> c2`) terminated cleanly without hanging (`kept=1` via `(raw_event_ids, role_id, processor_family_id)` dedup).
- **Session Scope Isolation (`b1_4`):** Admitting `SESS_1` atoms inside a shared `IntegrityEngine` with `SESS_2` (`driver_id=44, lap_number=1` in both) yielded `HEALTHY` for `SESS_1` and `UNKNOWN` (`has_evidence: {r1: false, r2: false}`) for `SESS_2`.
- **Historical Clock Invariance (`b1_5` & follow-up):**
  - Identical 2021 `WEATHER_OBSERVATION` event (`2021-12-12T13:00:00Z`, fixed `event_id="fixed-hist-evt-1"`):
    - `RunMode.REPLAY` + omitted `ingest_time_utc` -> `kt = 2021-12-12T13:00:00.000000Z`, `verdict_hash = b37a44eb...`, `record_hash = b723096c...`
    - `RunMode.REPLAY` + explicit `2026-11-28T10:00:00Z` `ingest_time_utc` -> **exact same** `kt`, `verdict_hash`, and `record_hash`!
    - `RunMode.SIMULATED` + omitted `ingest_time_utc` -> **exact same** `kt`, `verdict_hash`, and `record_hash`!
    - `RunMode.SIMULATED` + explicit `2026-11-28T10:00:00Z` `ingest_time_utc` -> `kt = 2026-11-28T10:00:00.000000Z`, **divergent** `verdict_hash = 77de3f03...`.
  - Wall-clock / RNG scan across `sia_core_v3/sia_core/*.py`: **zero** `time.time`, `time.monotonic`, `datetime.now`, `utcnow`, or `random` calls (matches in `algebra.py:10`, `evaluator.py:329`, `model.py:170` were prose `"no randomness"` and attribute `"time.time_class"`).

#### Source Code Findings
- [`sia_core_v3/sia_core/algebra.py:114-120`](file:///E:/Caliberv2/sia_core_v3/sia_core/algebra.py#L114-L120): `Timeline.state_at` returns `S.UNKNOWN` prior to the first breakpoint.
- [`sia_core_v3/sia_core/ledger.py:128-137`](file:///E:/Caliberv2/sia_core_v3/sia_core/ledger.py#L128-L137): Rejects `kt < self.clock` (`KNOWLEDGE_TIME_REGRESSION`) and naive timestamps (`parse_instant`).
- [`sia_core_v3/sia_core/verdict.py:163-171`](file:///E:/Caliberv2/sia_core_v3/sia_core/verdict.py#L163-L171): `BitemporalIndex.as_of` filters `a.knowledge_time <= k` purely read-only.
- [`backend/pulse/integrity/agent.py:310-333`](file:///E:/Caliberv2/backend/pulse/integrity/agent.py#L310-L333): `_event_knowledge_time()` ignores defaulted `ingest_time_utc` (`"ingest_time_utc" not in fields_set` and delta `> 86400s`) and guards `REPLAY` mode when `ing_us - evt_us > 86_400_000_000`, but accepts explicit `ingest_time_utc` in `SIMULATED` mode.

#### Interpretation
SIA's internal kernel enforces strict bitemporal `V`/`K` separation with zero wall-clock reads. At the PULSE adapter boundary (`IntegrityAgent`), `RunMode.REPLAY` is deterministic against host wall-clock drift even after JSON serialization/deserialization (where `model_fields_set` includes `ingest_time_utc`), whereas `RunMode.SIMULATED` callers must avoid passing wall-clock `ingest_time_utc` on backdated events.

---

### 4.2 B2 — Provenance, `OriginRegistry` DAG Traversal & `ReferenceFact` Behavior

#### Observed Facts (Isolated Experiments)
From [`sia_experiments.json`](file:///E:/Caliberv2/reports/phase_k_independent_audit/raw/sia_experiments.json#L78-L170):
- **DAG & Cycles (`b2_1`):** 3-hop diamond (`A -> M1/M2 -> ROOT`) collapsed `A` and `B -> M3 -> ROOT` to `max_independent(["A", "B"]) == 1`, vs `max_independent(["A", "INDEP"]) == 2`; 3-node cycle (`CYC1 -> CYC2 -> CYC3 -> CYC1`) and self-loop (`SELF -> SELF`) terminated cleanly with exact closures.
- **Duplicate & Shared Collapse (`b2_2`, `b2_3`):**
  - `("PITWALL", "p1") + ("PITWALL", "p2")` -> `source_depth=0`, `processing_depth=1`, `critical_origins=["S:F1_FOM_TIMING", "S:PITWALL"]`, `SUSPECT` (`COMMON_CAUSE_EXPOSURE`, `INSUFFICIENT_RESILIENCE`).
  - `("PITWALL", "p1") + ("TRACINGINSIGHTS", "p2")` under `F1_FOM_TIMING` config -> `source_depth=0`, `processing_depth=1`, `critical_origins=["S:F1_FOM_TIMING"]`, `SUSPECT`.
  - Adding `("CAR_SENSOR", "p3")` -> `source_depth=1`, `processing_depth=2`, `critical_origins=[]`, `HEALTHY`.
  - Same `PITWALL` + `TRACINGINSIGHTS` under `OriginRegistry({})` (empty config) -> `source_depth=1`, `critical_origins=[]`, `HEALTHY` (proving collapse requires explicit `OriginRegistry` configuration).
- **`ReferenceFact` Closure vs Role Validation (`b2_4`):**
  - With `ev_role` backed by independent `PITWALL` + `CAR_SENSOR`, a single-source `ref_role` (`track_geometry`) sourced from `TRACINGINSIGHTS` (`-> F1_FOM_TIMING`) produced `ref_role.dependencies = ["S:F1_FOM_TIMING", "S:TRACINGINSIGHTS"]`, `critical_origins = ["S:F1_FOM_TIMING", "S:TRACINGINSIGHTS"]`, `COMMON_CAUSE_EXPOSURE`, `INSUFFICIENT_RESILIENCE`, and `state = SUSPECT`.
  - Similarly, a `lap_start` time-alignment `ReferenceFact` from `REF_SRC -> SHARED_REF` left evidence `source_depth = 1` (`PITWALL` + `CAR_SENSOR` independent on evidence axis) while adding `S:REF_SRC`, `S:SHARED_REF` into `role.dependencies` and `critical_origins`, yielding `SUSPECT` under `resilience_requirement=1`.
  - However, `ref_role` accepted `TRACINGINSIGHTS` cleanly (`state=HEALTHY`) despite `admissible_source_origins: ["SURVEY"]` (no `INADMISSIBLE_ORIGIN` check in `_eval_reference`), whereas `validate_contract` still enforced `E_V09_IMPOSSIBLE_SOURCE_DEPTH` on `ref_role` when `corroboration.mode="MANDATORY"` was configured.

#### Source Code Findings
- [`sia_core_v3/sia_core/model.py:100-126`](file:///E:/Caliberv2/sia_core_v3/sia_core/model.py#L100-L126): `OriginRegistry.closure()` uses an explicit stack + `seen` set (cycle-safe); `max_independent()` enumerates combinations with pairwise disjoint closures.
- [`sia_core_v3/sia_core/evaluator.py:146-153`](file:///E:/Caliberv2/sia_core_v3/sia_core/evaluator.py#L146-L153), [`L347-L348`](file:///E:/Caliberv2/sia_core_v3/sia_core/evaluator.py#L347-L348): `_depth()` returns max pairwise-disjoint agreeing clique size minus `1`; `_eval_evidence` includes `rr.fact_deps` in `o.deps` (for resilience) while excluding `rr.fact_deps` from `o.src` (for `source_depth`).
- [`sia_core_v3/sia_core/evaluator.py:257-258`](file:///E:/Caliberv2/sia_core_v3/sia_core/evaluator.py#L257-L258), [`L422-L474`](file:///E:/Caliberv2/sia_core_v3/sia_core/evaluator.py#L422-L474), [`L573`](file:///E:/Caliberv2/sia_core_v3/sia_core/evaluator.py#L573), [`L646-L664`](file:///E:/Caliberv2/sia_core_v3/sia_core/evaluator.py#L646-L664): Both `_Ctx.lookup_fact` and `_eval_reference` compute `reg.deps(fact.origins, ())`, filter by `ctx.removed`, and contribute to `core.deps` and `critical_origins`. `_eval_reference` omits `admissible_source_origins` and `corroboration` enforcement.

#### Interpretation
Common-cause provenance collapse works mechanically as designed when `OriginRegistry` is populated, and actually extends to `ReferenceFact.origins` in the counterfactual resilience engine (making [`SCIENTIFIC_FOUNDATIONS.md:30`](file:///E:/Caliberv2/docs/research/SCIENTIFIC_FOUNDATIONS.md#L30) slightly understated regarding resilience closure, though accurate that `_eval_reference` does not enforce `admissible_source_origins` or mandatory corroboration).

---

### 4.3 B3 — Lattice, Guard-Band Boundaries, Lifecycle States & `ConsequenceFusionEngine`

#### Observed Facts (Isolated Experiments)
From [`sia_experiments.json`](file:///E:/Caliberv2/reports/phase_k_independent_audit/raw/sia_experiments.json#L171-L439) and [`sia_followup_experiments.json`](file:///E:/Caliberv2/reports/phase_k_independent_audit/raw/sia_followup_experiments.json):
- **Lattice Axioms & Masking (`b3_1`):** All 64 `(a, b, c)` triples satisfied commutativity, associativity, distributivity, absorption, and boundedness; `and_state(SUSPECT, UNKNOWN) == UNKNOWN`; `or_state(DEGRADED, UNKNOWN) == UNKNOWN`.
- **Isolated Guard-Band Sweep on `pit_speed_bounds` (`lo=0.0, hi=80.5, uncertainty=0.15`, `diagnosis_budget=0`):**

| Speed (`kph`) | Within `[0, 80.5]`? | Within `±0.15` of `80.5` mathematically? | Observed `integrity_state` | Observed Constraint State | Observed Witnesses | Observed `primary_binding_witness` |
|---:|---|---|---|---|---|---|
| `80.34` | Yes | No | `HEALTHY` | `HEALTHY` | `[]` | `MUTUAL_AGREEMENT_VALIDATED` |
| `80.35` | Yes | Exact edge (`|80.35-80.5|=0.15`) | `HEALTHY` | `HEALTHY` | `[]` *(missed due to float `0.15 < Decimal('0.15')`!)* | `MUTUAL_AGREEMENT_VALIDATED` |
| `80.45` | Yes | **Yes** (`0.05 <= 0.15`) | **`HEALTHY`** | **`HEALTHY`** | `["WITHIN_UNCERTAINTY"]` | **`MUTUAL_AGREEMENT_VALIDATED`** |
| `80.50` | Yes | **Yes** (`0.00 <= 0.15`) | **`HEALTHY`** | **`HEALTHY`** | `["WITHIN_UNCERTAINTY"]` | **`MUTUAL_AGREEMENT_VALIDATED`** |
| `80.55` | No | Yes (`0.05 <= 0.15`) | `SUSPECT` | `SUSPECT` | `["CONSTRAINT_VIOLATION", "FAULT_BUDGET_EXCEEDED", "WITHIN_UNCERTAINTY"]` | `CONSTRAINT_VIOLATION` |
| `80.65` | No | Exact edge (`0.15`) | `SUSPECT` | `SUSPECT` | `["CONSTRAINT_VIOLATION", "FAULT_BUDGET_EXCEEDED"]` *(no `WITHIN_UNCERTAINTY`)* | `CONSTRAINT_VIOLATION` |
| `80.66` | No | No | `SUSPECT` | `SUSPECT` | `["CONSTRAINT_VIOLATION", "FAULT_BUDGET_EXCEEDED"]` | `CONSTRAINT_VIOLATION` |

*(Note: Under production `pit_speed` in `backend/pulse/integrity/contracts.py:162`, `diagnosis_budget=1` causes out-of-bounds `80.55–80.66` to trigger `EXCLUDED_FAULTY_ORIGIN` + `CONSTRAINT_UNEVALUABLE` -> `UNKNOWN`, as seen in `sia_experiments.json:257-318`.)*

- **Full State Matrix (`full_state_matrix`):**
  - SIA Core: `missing_open = (UNKNOWN, PROVISIONAL, OPEN)`, `missing_post_deadline = (DEGRADED, PROVISIONAL, OPEN)`, `revised_late_healthy = (HEALTHY, REVISED, LATE_EVIDENCE)`, `contradictory = (SUSPECT, [FAULT_BUDGET_EXCEEDED, LATE_EVIDENCE_ADMITTED, UNRESOLVED_CONFLICT])`, `final = (SUSPECT, FINAL, FINAL)`, `void_decision = (UNKNOWN, FINAL, [VOIDED])`.
  - `ConsequenceFusionEngine`: `DRIVER_EVENT_EXPOSURE` -> `PROVISIONAL`, then `PIT_WINDOW_OPPORTUNITY` (`sample_count=3`) -> `PROVISIONAL` (`INSUFFICIENT_SAMPLE_SIZE`), superseding `v1` to `SUPERSEDED`; calibrated + finalized `HEALTHY` -> `CONFIRMED`; `DEGRADED` -> `REJECTED`.
- **Critical `ConsequenceFusionEngine` Check (`b3_4`):**
  - `AND(branch_a=SUSPECT[UNRESOLVED_CONFLICT], branch_b=UNKNOWN[open])`: SIA scalar state = `UNKNOWN`, `EvalOutput.content` retains `branch_a: SUSPECT` + `UNRESOLVED_CONFLICT`; `IntegrityAgent` `Finding.result` contains 11 keys (`contract_id`, `decision_instance_id`, `envelope`, `finality_status`, `integrity_state`, `primary_witness`, `record_hash`, `resolution_maturity`, `scope`, `verdict_hash`, `witness_count`) — omitting `roles`, `witnesses`, `resilience`, `diagnosis`. `ConsequenceFusionEngine` stored `{"verdict": "UNKNOWN", "finalized": False, ...}` and classified strategy as `PROVISIONAL` (`SIA_INTEGRITY_UNKNOWN`).
  - `OR(branch_a=DEGRADED[LOW_QUALITY_EVIDENCE], branch_b=UNKNOWN[open])`: SIA scalar state = `UNKNOWN`, `EvalOutput.content` retains `branch_a: DEGRADED` + `LOW_QUALITY_EVIDENCE`; yet `ConsequenceFusionEngine` read ONLY `integrity_state="UNKNOWN"` + `finality_status="OPEN"`, producing **`PROVISIONAL` (`HOLD_VERIFY_INTEGRITY`) instead of `REJECTED` (`SIA_INTEGRITY_DEGRADED`)**!

#### Source Code Findings
- [`sia_core_v3/sia_core/evaluator.py:520-548`](file:///E:/Caliberv2/sia_core_v3/sia_core/evaluator.py#L520-L548): Sets `state = S.HEALTHY if ok else S.SUSPECT` regardless of `WITHIN_UNCERTAINTY`; [`verdict.py:102-118`](file:///E:/Caliberv2/sia_core_v3/sia_core/verdict.py#L102-L118) short-circuits `binding_witness` to `"MUTUAL_AGREEMENT_VALIDATED"` whenever `state == S.HEALTHY` and omits `WITHIN_UNCERTAINTY` from `PRECEDENCE`.
- [`sia_core_v3/sia_core/contract.py:257-259`](file:///E:/Caliberv2/sia_core_v3/sia_core/contract.py#L257-L259): Converts `tolerance`, `lo`, `hi` via `_dec()`, leaving `uncertainty` as raw Python `float`.
- [`backend/pulse/agents/fusion.py:95-106`](file:///E:/Caliberv2/backend/pulse/agents/fusion.py#L95-L106), [`L185-L191`](file:///E:/Caliberv2/backend/pulse/agents/fusion.py#L185-L191), [`L267-L298`](file:///E:/Caliberv2/backend/pulse/agents/fusion.py#L267-L298): Never inspects `envelope`, `reason_codes`, `witness_count`, `resolution_maturity`, or any multidimensional `EvalOutput.content` projection — confirming [`SCIENTIFIC_FOUNDATIONS.md:39`](file:///E:/Caliberv2/docs/research/SCIENTIFIC_FOUNDATIONS.md#L39) that updating `ConsequenceFusionEngine` remains unimplemented future work.

#### Interpretation
Multidimensional fidelity exists inside `sia_core_v3` (`EvalOutput.content`), and `ConsequenceFusionEngine` safely blocks confirmation when SIA is `UNKNOWN`/`SUSPECT`/non-finalized (`PROVISIONAL`). However, because `ConsequenceFusionEngine` does not read multidimensional `content` (nor does `IntegrityAgent` forward `roles`/`witnesses` in `Finding.result`), scalar masking (`OR(DEGRADED, UNKNOWN) = UNKNOWN`) prevents `Fusion` from `REJECT`ing a decision with an active `DEGRADED` child branch, and in-bounds `WITHIN_UNCERTAINTY` guard-band alerts remain masked as `HEALTHY` / `MUTUAL_AGREEMENT_VALIDATED`.

---

### 4.4 B4 — Pre-Admission Quarantine, SQLite WAL, Recovery, Tampering & Replay Hashes

#### Observed Facts (Isolated Experiments)
From [`sia_experiments.json`](file:///E:/Caliberv2/reports/phase_k_independent_audit/raw/sia_experiments.json#L440-L594) and [`sia_followup_experiments.json`](file:///E:/Caliberv2/reports/phase_k_independent_audit/raw/sia_followup_experiments.json):
- **Pre-Admission Quarantine Audit (`b4_1`):**
  - `EvidenceAtom` targeted at sealed `(driver=44, lap=1)` with unrelated `(driver=1, lap=2)` open -> `QUARANTINED`, `atoms` count unchanged (`1 -> 1`), sealed hash unchanged.
  - `ReferenceFact` (`lap_start`) targeted at sealed `(driver=44, lap=1)` with unrelated `(driver=1, lap=2)` open (`auto_open=False`) -> returned **`ACCEPTED`**, mutated `Ledger` (`facts: 1 -> 2`, `get_fact` returned late fact), and appended post-admission `finality_violations`.
  - `ReferenceFact` (`session_t0`) with `auto_open=True` and zero open matching instances (sealed `SESSION` or `DRIVER_LAP` instance) -> crashed with **`NameError: name 'ScopeClass' is not defined`**. Under `auto_open=False`, it quarantined cleanly (`QUARANTINED`, `facts: 1 -> 1`).
  - Cross-session `SESSION` fact for sealed `s-c1` while `s-c2` was open (`auto_open=True`) -> returned **`ACCEPTED`**, mutated `Ledger` (`facts: 1 -> 2`), and appended post-admission `finality_violations`.
  - `IntegrityAgent` runtime test (`agent_swallowed_session_t0_nameerror`): sending late `SESSION_STARTED` after `lap_time` sealed printed `Failed to admit session_t0: name 'ScopeClass' is not defined` and silently dropped the fact (`session_t0_official_after = false`, `facts: 2 -> 2`, `quarantined_len = 0`).
- **SQLite WAL & PRAGMAs (`b4_2`):** `PRAGMA journal_mode` = `'wal'`; `PRAGMA synchronous` = `1` (`NORMAL`, not `FULL`); `.sqlite`, `.sqlite-shm`, `.sqlite-wal` sidecars present while open.
- **Partial Write & Separate-Process Restart (`b4_3`):**
  - Fresh Python subprocess loading `isolated_wal.sqlite` via `SIAWALStore.load_engine()` recovered `counts = {atoms: 2, facts: 0, guards: 0, rejections: 0}`, `quarantine_len = 1`, `verify() == OK`, `verify_incremental({}) == True`, and **exact matching** `record_hash` (`e6ab6b0cf8...`) and `content_hash` (`cc3f696ebb...`).
  - Rolled-back SQL write + corrupted `-wal` sidecar bytes (`b"CORRUPT_PARTIAL_FRAME" * 4`) recovered with **exact matching** `record_hash`.
- **Tampering & Incremental Equivalence (`b4_4`):**
  - Mutating `sia_assessments.content_json` -> detected by both `verify()` (`"content tampered at revision 1"`) and fresh `verify_incremental({})` (`False`).
  - Mutating `sia_atoms.atom_json` -> rejected during `load_engine()` (`ID_CONTENT_MISMATCH` in `ledger.rejections`, `atoms` dropped from `2` to `1`), though `verify()` on `sia_assessments` alone does not recompute from atoms.
  - Mutating `history(iid)[-1].content` in-memory AFTER populating `cache_len = {iid: 2}` -> `verify_incremental(cache_len)` returned **`True`**, whereas `verify()` detected `"content tampered at revision 2"`.
- **Deterministic Replay & `auto_open` Order Sensitivity (`b4_5` & follow-up):**
  - `explicit_open_fwd_eq_rev = True`; `fwd_eq_pickle_restore = True`.
  - Under `auto_open=True` with two atoms having `observed_at` `1.0s` vs `1.5s`, forward order opened `opens_at = ...01.000000Z` and reverse order opened `opens_at = ...01.500000Z` (`auto_open_fwd_eq_rev_diff_obs = False`).

#### Source Code Findings
- [`sia_core_v3/sia_core/engine.py:18-19`](file:///E:/Caliberv2/sia_core_v3/sia_core/engine.py#L18-L19), [`L180-L194`](file:///E:/Caliberv2/sia_core_v3/sia_core/engine.py#L180-L194): Missing `ScopeClass` import triggers `NameError` at line `192`; lines `182–187` check `r.fact_type == fact.fact_type` without `scope_in`/`scope_covers`.
- [`sia_core_v3/sia_core/engine.py:135-144`](file:///E:/Caliberv2/sia_core_v3/sia_core/engine.py#L135-L144): `_auto_open()` binds `opens_at = atom.observed_at` of first arrival.
- [`sia_core_v3/sia_core/engine.py:415-425`](file:///E:/Caliberv2/sia_core_v3/sia_core/engine.py#L415-L425): `verify_incremental()` skips `verify_chain()` whenever `cached_lengths.get(iid) == len(chain)`.
- [`sia_core_v3/sia_core/wal.py:43-44`](file:///E:/Caliberv2/sia_core_v3/sia_core/wal.py#L43-L44): `PRAGMA journal_mode=WAL` and `PRAGMA synchronous=NORMAL`.

#### Interpretation
SQLite WAL durability, crash recovery, hash-chain verification, and pre-admission **atom** quarantine are robust and bit-for-bit deterministic across restarts. However, **fact** pre-admission quarantine in `_has_open_target_for_fact` is broken under default `auto_open=True` and multi-decision sessions, and `auto_open=True` introduces arrival-order dependence on `opens_at` when atoms within a decision carry distinct `observed_at` timestamps.

---

### 4.5 B5 — Domain Independence & `SCOPE_FIELDS`

#### Observed Facts (Isolated Experiments)
- `test_sia_domain_independence.py` passed (`1/1` in `0.37s`).
- AST import scan of all 13 modules in [`sia_core_v3/sia_core/`](file:///E:/Caliberv2/sia_core_v3/sia_core) found zero motorsport or external package imports except a lazy `import yaml` inside [`contract.py:280`](file:///E:/Caliberv2/sia_core_v3/sia_core/contract.py#L280) (`load_contract_yaml`).
- Non-F1 industrial boiler contract at `ScopeClass.SESSION` evaluated cleanly to `HEALTHY`; attempting native domain keys `{"session_id": "plant-7", "boiler_id": "B2", "cycle_id": "C9"}` under `DRIVER_LAP` raised `ValueError`.

#### Source Code Findings
- [`sia_core_v3/sia_core/model.py:29-38`](file:///E:/Caliberv2/sia_core_v3/sia_core/model.py#L29-L38): `SCOPE_FIELDS` and `_ALIAS` hardcode `driver_id`, `lap_number`, `sector_number`, `zone_id`.
- [`sia_core_v3/sia_core/ledger.py:57-80`](file:///E:/Caliberv2/sia_core_v3/sia_core/ledger.py#L57-L80), [`L94-L116`](file:///E:/Caliberv2/sia_core_v3/sia_core/ledger.py#L94-L116) and [`engine.py:225-232`](file:///E:/Caliberv2/sia_core_v3/sia_core/engine.py#L225-L232): Secondary indexes and `_dirty` driver filters also hardcode `"driver_id"` and `"lap_number"`.

#### Interpretation
`sia_core_v3` is genuinely domain-independent in semantics and dependencies (modulo optional PyYAML loader) at `ScopeClass.SESSION`, and supports arbitrary non-F1 sub-session domains **only** when callers map domain dimensions onto F1 slot names (`driver_id`, `lap_number`, `sector_number`, `zone_id`), as `SIA-008` accurately acknowledges.
