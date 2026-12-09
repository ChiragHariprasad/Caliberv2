# 12 — Testing, Validation and Benchmarks

> **Update 2026-12-10.** After the merge there are 68 backend test files, 8 SIA and 4 CALIBRE test files, and the suite **was run**; results are in the merge commit message and [20](20-merge-reconciliation.md) §3. Captures must be rebuilt first with `main/scripts/build_captures.py`. The inventory below is the 2026-12-01 snapshot.

> **Scope note.** Tests were **not run** for this documentation (the rules forbid commands that write outside `docs/`, and the Phase K audit records that the test suite modifies 14 tracked files when run unisolated). Counts below are of test *functions* found by reading the code; numbers of *collected items* (larger, because of parametrisation) come from older documents and logs and are marked [Doc]. Benchmark figures are read directly from the committed JSON files in `reports/benchmarks/`.

---

## 1. Test inventory

| Package | Files | Test functions | Configuration |
|---|---|---|---|
| `main/backend/tests` | 27 | 175 | `conftest.py` sets `PULSE_TRANSPORT_MODE=MEMORY` and a dummy Groq key |
| `main/sia_core_v3/tests` | 6 (+ helpers) | 90 | `main/sia_core_v3/pytest.ini` |
| `main/calibre_core/tests` | 3 | 23 | — |
| **Total** | 36 | **288** | root `pytest.ini`: `pythonpath = . main main/backend main/sia_core_v3`, `asyncio_mode = auto` |

[Code: `grep "def test_"`]. Collected-item counts cited in history: 421 (Phase I), 436, 457 non-Kafka + 10 Kafka (Phase J/K), 474 after live ingestion [Doc: ROADMAP, ARCHITECTURE_HISTORY; Code: `reports/phase_k_independent_audit/logs/non_t2_tests.log` ends "457 passed, 2 warnings in 206.93s"].

---

## 2. What the tests verify (by theme)

| Theme | Files | Examples of invariants checked |
|---|---|---|
| Contracts | `test_contracts.py` | timezone required; finding and assessment contracts with revisions |
| Agents | `test_agents.py`, `test_multi_agent_pipeline.py` | VSC lifecycle and exposure; track state; pit-window savings; transparency metrics; asynchronous fusion and revisions |
| Fusion policy | `test_fusion.py` (10) | provisional v1 → superseding v2; uncalibrated prior cannot confirm; missing telemetry, small samples and conflicting evidence block confirmation; contradiction rejects; independent corroboration confirms; SIA unknown/suspect/degraded/finalised handling |
| Scientific semantics | `test_phase3_f1_scientific.py`, `test_phase_i_scientific_semantics.py`, `test_baseline_comparison.py` | no hard-coded 76 s baseline or age-23 stints; fuel-compensated slope recovers positive wear from negative raw slopes; empirical pit loss; clean air never assumed; zero future leakage across 6 baselines; SIA/fusion gating removes false confirmations; FastF1 dry-race MAE < 0.5 s |
| Integrity integration | `test_integrity.py` (12), `test_phase_h_verification.py` | bridge scope/atom/grade mapping; agent end-to-end; integrity API; out-of-order `session_t0` supersession invariance; WAL pause/sync and crash-restart recovery; idempotent sink |
| SIA kernel | `sia_core_v3/tests/*` (90) | RFC 8785 vectors; exhaustive lattice laws; typed time; contract validation; content-addressing and tamper rejection; independence and common cause; diagnosis never picks a winner between two sources; resilience; Monaco distance/speed scenarios; population bias; freshness by clock; post-finality quarantine; hash-chain tamper/reorder detection; replay equivalence; cadence-independent hashes; domain independence (ICU telemetry) |
| Replay and streaming | `test_replay_processing.py`, `test_phase4_2_streaming.py` (20), `test_phase6_*`, `test_phase_i_replay_and_durability.py` | seek rebuilds without republishing; failure marks replay failed; publish failure visible; lifecycle transitions; seek by index and elapsed time; run-ID isolation; session switching; SSE sequence monotonicity, resume buffer, typed events; corrupted checkpoint fallback; partial WAL recovery |
| Reliability | `test_phase4_reliability.py`, `test_fault_injection.py` | duplicate injection idempotency; out-of-order temporal monotonicity; missing telemetry → insufficient data; agent and consumer restarts; Flink checkpoint recovery; concurrent run isolation |
| Session entry and UI data | `test_phase3_contracts_and_integration.py` (18), `test_phase4_part_a_session_entry.py`, `test_circuits_and_operations.py` | geometry rendering for three circuits; 18/20/22-driver entry lists; DNS/retirement/pit transitions; estimated vs observed positions; Flink live and offline fallback |
| Kafka unit | `test_kafka_unit.py` | driver-slot determinism, thread safety, distribution; topic configs; byte pass-through hash parity |
| Kafka cluster (live) | `test_kafka_integration_t1_t10.py` | see §3 |
| API and security | `test_api.py`, `test_phase_j_security.py`, `test_phase10_audit_regressions.py` | endpoints; fail-closed postures; key enforcement; CORS allowlist; SSE limit |
| Live timing | `test_live_timing_ingestion.py` | Lusail registration; delta merge and `.z` decompression; SignalR Core/legacy parsers; circuit mapping; live service feeding agents and SIA; live API endpoints |
| Provenance | `test_acquisition_provenance.py` | `confluent-kafka` declared; LAB regime declared in acquisition script and Silverstone manifest |
| CALIBRE | `calibre_core/tests/*` (23) | see [08](08-calibre-core-durability-and-verification.md) §9 |

### 2.1 Kafka cluster tests T1–T10

T1 driver-affine partitioning and ordering; T2 one broker down, zero data loss; T3 two brokers down → `NOT_ENOUGH_REPLICAS` refusal; T4 cooperative rebalance takeover; T5 transactional isolation (`read_committed` never sees aborted data); T6 idempotent SQLite sink replay invariance; T7 DLQ routing with source coordinates; T8 clock watermark and replay isolation; T9 static membership, no rebalance on quick restart; T10 partition-count invariance [Code]. These require the Docker cluster.

---

## 3. What is *not* tested

- **`main.py` routing of normalised topics to agents.** Agent tests, the live-ingestion test and the E2E verifier all call agents directly; none asserts that `LAP_COMPLETED` reaches Agent 04 through the production wiring ([06](06-pulse-agents-and-fusion.md) §7).
- React components (no frontend unit tests).
- The Dockerfile build.
- Runtime transactional (exactly-once) processing — T5 tests the broker, not the pipeline.
- Use of real recorded telemetry (captures are synthetic/lab).

---

## 4. The end-to-end verifier

`python -m pulse.testing.run_e2e` runs `VerticalSliceVerifier`: validate capture manifest → preflight cluster → publish capture to Kafka → verify Flink normalisation → Agents 1–4 → fusion → fault injection → race-intelligence evaluation against race-control notices → state store and API checks; it writes `e2e_report.{json,md}`, `pipeline_trace.json`, `stage_reconciliation.csv`, `phase4_report.{json,md}` and evaluation CSVs to `reports/full_race/` [Code: `pulse/testing/orchestrator.py`]. Its default capture ID now lives under `redundant/` [Code: `run_e2e.py`].

---

## 5. Scientific benchmarks — what the JSON actually shows

### 5.1 Protocol

Six lap-time predictors are evaluated on the same *target laps*: green-flag, non-pit, lap ≥ 2, **clean-air confirmed** [Code: `analytics/baseline_comparison.py::evaluate_all_baselines_on_race`]:

1. previous lap; 2. rolling 5-lap median; 3. rolling clean-air median; 4. circuit-normalised regression (fitted on training folds); 5. "existing" fuel-compensated estimator (emulating the pre-fix permissive clean-air rule); 6. **revised PULSE** (current estimator plus an evaluation-only Student-t / split-conformal interval wrapper).

Splits: calibration (2021 British, 2021 Saudi, 2022 Monaco), hold-out (2021 Abu Dhabi, 2022 Japan), edge case (2021 Belgium), leave-one-race-out (LORO), then Phase J adds 11 OpenF1 races (2023–2024), a 16-race LORO, a chronological walk-forward, and confidence intervals from a stint-level block bootstrap [Code: `analytics/generalization_phase_j.py`]. The block bootstrap is needed because residuals within a stint are positively autocorrelated (lag-1 autocorrelation of signed residuals ≈ +0.37–0.49 for the revised model on the common-support sets), so treating laps as independent would understate uncertainty [Code: `autocorr` fields in `phase_j_generalization.json`; Doc: METHODOLOGY cites 2,000 replicates].

### 5.2 Headline results

| Comparison | Previous-lap | Existing fuel-comp. | Revised PULSE | Source |
|---|---|---|---|---|
| LORO 5 races, each model on its own laps | MAE 0.805 s (n 1,866), PI95 93.5 %, width 13.8 s | MAE 1.506 s, PI95 92.5 %, width 17.5 s | MAE **0.509 s** (n 1,560), PI95 **93.9 %**, width **3.28 s** | `baseline_comparison.json` |
| Unseen 2023–24, own laps | MAE 0.584 s (n 5,302), PI95 91.9 % | MAE 0.608 s, PI95 90.7 % | MAE 0.529 s [0.486, 0.574] (n 4,594), PI95 94.4 % [93.7, 95.1] | `phase_j_generalization.json` |
| Unseen 2023–24, **identical 4,594 laps** | **MAE 0.486 s**, PI95 92.9 %, width 4.08 s | MAE 0.550 s, PI95 90.8 %, width 2.89 s | MAE 0.529 s, PI95 94.4 %, width 3.28 s | same, `strict_6way_common_support` |
| LORO 16 races, identical 6,154 laps | **MAE 0.487 s**, PI95 93.4 % | MAE 0.658 s | MAE 0.524 s, PI95 94.3 % | same |
| Hold-out 2021–22, identical 599 laps | **MAE 0.382 s** | MAE 0.412 s | MAE 0.412 s | same |

**Interpretation.** On *identical laps*, the naive previous-lap predictor has the **lowest point error**. The revised PULSE estimator's demonstrated advantages are: (a) prediction intervals that are close to their nominal 95 % coverage while being narrower than the previous-lap intervals, and (b) *abstention* on unstable laps (it declines to predict on 41 of the unseen laps where the existing estimator's error averages 7.1 s). Older documents present the revised model as superior on MAE without this caveat [Doc: VALIDATION_AND_BENCHMARKS vs Code: JSON]. In addition, the calibrated interval wrapper exists only in the evaluation harness; the live agent's intervals reached 90.4 % coverage in the Phase K reproduction (DEF-07) [Doc: Phase K].

### 5.3 Ablation (pace components, no interval wrapper)

| Variant | MAE (s) | PI95 | n |
|---|---|---|---|
| Full revised | 0.509 | 89.9 % | 1,560 |
| No clean-air filter | 0.545 | 90.4 % | 1,758 |
| No fuel compensation | 0.514 | 90.3 % | 1,560 |
| No track evolution | 0.642 | 90.5 % | 1,560 |
| No compound effects | 0.983 | 86.7 % | 1,742 |

Shrinkage (pooled degradation) vs unpooled OLS: MAE 0.477 vs 0.685 s on 277 stint laps. SIA + fusion gating on 10 synthetic scenarios: false positives 7 → 0 (precision 0.22 → 1.00) [Code: `ablation_study.json`]. The gating result is illustrative (n = 10), not statistical.

### 5.4 Strata and known defects in the evaluation

Dry laps MAE 0.44 s vs wet 1.10 s; intermediate tyres 0.82 s; ≤ 5 laps after a restart 0.76 s [Code: `phase_j_generalization.json` strata]. Two evaluation bugs reported by Phase K remain in the code: wet-compound detection compares against `"INTERMEDIATE"`/`"WET"` after normalisation to `"I"`/`"W"` (DEF-05), and the red-flag detector matches the text "CHEQUERED FLAG" (DEF-06) — which is why **every** OpenF1 race is flagged as having a red flag and the interruption stratification is unreliable [Code: `baseline_comparison.py` line ~233, `generalization_phase_j.py` lines ~93–101; JSON corpus summary].

---

## 6. System benchmarks

| Measurement | Result | Source |
|---|---|---|
| Broker producer sweep (Phase I) | 2.8k → 12.3k msg/s as batch grows; p95 latency 550–700 ms | `phase_i_kafka_sustained.json` |
| Broker batch sweep (Phase J, Tier 1) | up to 83.8k msg/s (zstd) / 73.7k (gzip) | `phase_j_kafka_sustained.json` |
| 3 concurrent sessions × 6,000 | 10.6k msg/s aggregate (Phase I); 30.6k msg/s fan-in, skew 1.1 (Phase J) | both |
| Consumer + SQLite sink | 18,000 unique, 0 duplicates; 18.5k msg/s | both |
| **Full pipeline (Flink + 6 agents + SIA WAL), Tier 2** | 110.9 s run: 4,200 raw events published, **1,072 processed (9.67 events/s)**, latency p50 27.8 s / p95 71.9 s, final lag 243; SIA 978 decisions, 0 hash mismatches, WAL reload identical | `phase_j_kafka_sustained.json` |
| Cold seek to event 36,321 (Silverstone, 72,642 events) | legacy 83.8–87.5 s → Phase I 70.9 s (5-trial mean, contended) → Phase J 14.98 s (isolated, n = 3) | replay JSON |
| Seek decomposition | domain replay without SIA 1.64 s; with SIA + WAL 14.98 s → SIA/WAL 89 % | `phase_j_replay_benchmarks.json` |
| Warm keyframe seeks | 0.31–1.16 s | same |
| WAL restart recovery | 0.75 s, 625 decisions, 2,873 atoms, 303 facts, 0 mismatches, exact hash match | same |
| HTTP round trip | Uvicorn ready 3.35 s; seek 4,500 → 36,321 via HTTP 13.8 s | same |

All measurements are single-machine runs by the project; hardware is recorded only in the Phase K environment report [Doc].

---

## 7. Phase K independent audit

`reports/phase_k_independent_audit/` (added `bc80bb0`) re-ran tests and benchmarks and classified 47 claims: 35 reproduced, 12 partially reproduced, 0 contradicted; it lists defects DEF-01…DEF-10 [Doc: `AUDIT_EXECUTIVE_SUMMARY.md`]. Current status from code reading: DEF-01 partly fixed (import fixed; scope check missing); DEF-02, 03, 04, 05, 06, 07, 08, 09 still present; DEF-10 (test hygiene) not re-checked. The audit describes itself as performed by role-named "auditors"; whether these were people or automated agents is **[Unknown]**.

---

## 8. How to reproduce (when allowed to run code)

See [13-setup-configuration-operations.md](13-setup-configuration-operations.md) §5. Scripts: `main/scripts/run_baseline_comparison.py`, `run_phase_j_generalization.py`, `benchmark_phase_j_replay.py`, `benchmark_phase_j_kafka_sustained.py`, `benchmark_kafka_production.py`; `reports/phase_k_independent_audit/REPRODUCTION_COMMANDS.md` lists exact commands [Doc]. Run tests in a disposable copy because they write to tracked files.
