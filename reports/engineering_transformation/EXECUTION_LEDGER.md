# CALIBREV2 Master Execution Ledger (Master Prompt v2)

Branch `main`. Rollback tag `pre-master-v2-20261209-1106` (at `3d018b2`). Commit 0 `63ca62b`.
Agentic-phase detail (phases 4-13): [../agentic_transformation/EXECUTION_LEDGER.md](../agentic_transformation/EXECUTION_LEDGER.md).

## Phase 0 — Ground truth: PASSED

Contradiction with the prompt: the prompt says the earlier prompts "have never been run". Evidence says otherwise.
This directory already held a ledger, baseline and validation results from an earlier session on 2026-12-09 (preserved verbatim below under "Prior session"),
and that session produced the 29 uncommitted tracked changes plus `test_runtime_agent_dispatch.py`.

| Check | Command | Result |
|---|---|---|
| Git state | `git status; git log -5; git branch --show-current; git stash list; git worktree list` | branch `main`, HEAD `3d018b2`, 29 modified tracked files + 1 untracked test, empty stash, prunable worktree `.claude/worktrees/calibre-remediation-phases-f5aba9` (untouched) |
| Rollback tag | `git tag pre-master-v2-20261209-1106` | created |
| FastF1 cache ownership | `ls --full-time data/fastf1_cache/`; `grep fastf1_cache` | mtime 09:55 (before this session); written by FastF1's HTTP cache when `test_phase3_f1_scientific.py::test_fastf1_cached_dry_races_pace_mae_under_half_second` reads it. Regenerated cache: left unstaged, never committed or restored. |
| Offline suite | `python -m pytest -q main/backend/tests main/sia_core_v3/tests main/calibre_core/tests` | **491 passed, 18 skipped**, 154 s ([baseline/pytest_baseline.txt](baseline/pytest_baseline.txt)). The prompt says 8 skipped; the real count is 18. |
| Commit 0 | explicit-path `git add` of 29 tracked files + `test_runtime_agent_dispatch.py` | `63ca62b`. A first attempt also staged my in-progress Phase 1 `pulse/agents/base.py` edit; fixed with `git reset --soft HEAD~1` + `git restore --staged` before any further work. |
| Golden replays | `python main/scripts/golden_replay.py <session> <out.json>` | [baseline/monaco.json](baseline/monaco.json), [baseline/las_vegas.json](baseline/las_vegas.json) |

Golden baseline (MEMORY mode, real lifespan path, temp WAL):

| Metric | Monaco (72,926 ev) | Las Vegas (24,445 ev) |
|---|---|---|
| IntegrityAgent received / processed / failures | 72,926 / 72,857 / 0 (69 unaccounted) | 24,445 / 24,435 / 0 (10 unaccounted) |
| SIA verdicts | 884 DEGRADED / 915 HEALTHY (49.1% DEGRADED) | 348 DEGRADED / 147 HEALTHY (70.3%) |
| DEGRADED primary witness | 100% `COMMON_CAUSE_EXPOSURE` (884) | 100% `COMMON_CAUSE_EXPOSURE` (348) |
| DEGRADED by contract | lap_time 883, weather 1 | lap_time 120, sector_time 209, driver_position 19 |
| Quarantines | 14 | 238 |
| Cards | 20 REJECTED | 4 REJECTED, 16 PROVISIONAL |
| Fusion `_integrity_alerts` | 5,377 | 1,357 |
| Live PI95 coverage (harness measure, clean-air green laps with a prediction) | 86.91% (704/810) | n/a (0 qualifying laps) |
| Wall time / peak RSS | 152.3 s / 776.7 MB | 20.9 s / 590.6 MB |

PI95 discrepancy: the prompt quotes live PI95 90.40%. My harness counts confirmed-clean-air, green, lap>1 laps that had any prior prediction (all baseline statuses). This is a definition difference I have not reconciled yet; Phase 15 owns it.

Dependencies installed (verified, `pip show`): fastapi 0.115.0, pydantic 2.9.1, pydantic-core 2.23.3, SQLAlchemy 2.0.32, pytest 9.1.1 (pyproject pins `pytest<9.0`: environment drift, recorded, not changed). Python 3.13.12.
Actual LLM callers: zero (`pulse/intelligence/groq_client.py` has no importers).


## Phase 1 — Event accounting: PASSED (commit `31a772f`)

- `pulse/agents/base.py`: `EventDisposition` (PROCESSED, IGNORED_BY_POLICY, FILTERED_AS_IRRELEVANT, DUPLICATE, DEFERRED, REJECTED, FAILED).
  `record_outcome(..., reason=)` maps every legacy outcome to exactly one disposition. Reasons come from the closed `BASE_REASONS` set; unknown reasons are marked `UNDECLARED:`.
  `record_disposition()` covers inputs dropped before domain work. The open-input guard detects a missing disposition.
  `get_accounting()` / `assert_accounting()` raise `AccountingGapError` (ACCOUNTING_GAP).
- Reasons made explicit at every path of IntegrityAgent (`NO_ROLE_MAPPING`, `HEARTBEAT_THROTTLED` as IGNORED_BY_POLICY, `NO_EXTRACTABLE_VALUE`, `DUPLICATE_ATOM`, `ATOM_QUARANTINED`, `ATOM_ADMISSION_REJECTED`),
  VehicleResponse/TyreStrategy (`SESSION_METADATA`, `NEUTRALISATION_STATE_UPDATE`, `PIT_STATE_UPDATE`, `NO_DRIVER_SUBJECT`, `MISSING_LAP_TIME`, `TELEMETRY_CONTEXT_UPDATE`, `NO_HANDLER_FOR_EVENT_SHAPE`)
  and Fusion (`INVALID_PAYLOAD`, `DUPLICATE_INPUT`, `DUPLICATE_EVIDENCE`, `STALE_REVISION`, `SESSION_LEVEL_CONTEXT`).
  Two silent paths became explicit. Fusion previously dropped duplicates with no count, and counted invalid payloads as failures without a received input.
  TyreStrategy's final fall-through (declared-relevant events with no handler) is now IGNORED_BY_POLICY.
- **69 Monaco / 10 Las Vegas explained.** Exactly the inputs whose event type has no SIA role mapping: Monaco SESSION_ENTRY_LIST 1, SESSION_STARTED 1, TRACK_STATUS_GREEN 2, RACE_CONTROL_NOTICE 1, VSC_DEPLOYED 1, STEWARD_DECISION 1, VSC_ENDED 1, PIT_ENTRY 20, TYRE_FITTED 20, PIT_EXIT 20, SESSION_CHEQUERED 1 = 69.
  Las Vegas SESSION_ENTRY_LIST 1, SESSION_STARTED 1, TRACK_STATUS_GREEN 3, RACE_CONTROL_NOTICE 2, SAFETY_CAR_DEPLOYED 1, TRACK_STATUS_UPDATE 1, VSC_DEPLOYED 1 = 10.
  `record_outcome("FILTERED")` incremented nothing. These events are correctly outside every integrity contract: FILTERED_AS_IRRELEVANT / NO_ROLE_MAPPING.
- DEFERRED: declared, no code path defers today (asserted by test).
- Surfaces: `StateStore.get_accounting()`, `GET /api/runs/{run_id}/accounting`, `dispositions` + `accounting_gap` in `/api/agents/metrics`, disposition breakdown with reason tooltips in `AgentsPipelineView`.
- Intended metric changes: IntegrityAgent `successfully_processed` drops by the throttled-heartbeat and rejected-atom counts (now IGNORED_BY_POLICY / REJECTED, previously counted as processed NO_FINDING). Fusion `inputs_received` now includes duplicates.
- Tests: `tests/test_event_accounting.py`, 10 tests, with one fixture per used disposition, gap/undeclared detection, API = StateStore = runtime equality, and a full replay per capture.
  `python -m pytest -q tests/test_event_accounting.py -k "not full_replay"` → 8 passed. `-k full_replay` → **2 passed (249 s): zero gaps on Monaco and Las Vegas for all six agents.**
- Frontend: `npx tsc --noEmit` clean.

## Phase 2 — Fusion state: PASSED (commit `a7e947e`)

- `pulse/agents/fusion_state.py`: `AlertIndex` keyed `(session, contract, canonical scope)` with `(session, driver)` and `(session, driver, lap)` secondary indexes,
  `deque(maxlen=8)` history, `revision_count`, and ACTIVE/CLOSED lifecycle. CLOSED sessions are evicted beyond `N_CLOSED_SESSIONS=3`; ACTIVE alerts never.
  `Dependency.covered_by` gives scope-covering semantics (equal or broader scope, never a sibling).
- Fusion: alert identity = SIA decision scope. **Defect fixed:** the old key used the trigger event's `subject.driver_number`, but one IntegrityAgent tick revises decisions for many drivers, so alerts were filed under the wrong driver.
  `close_session()` closes alerts, releases correlation buffers, and trims in-memory versions to `K_VERSIONS=8` per driver, keeping `version_count` and a sha256 `head_hash`.
  The complete per-session history stays in `StateStore.assessment_history` (verified by test).
- `ReplayController.add_session_close_hook()`; `close_session()` runs on stop, natural completion, session switch, and `/api/live/stop` in LIVE mode.
- Lookup benchmark ([phase2/alert_lookup_benchmark.txt](phase2/alert_lookup_benchmark.txt)), lap-scoped dependency: 3.7 / 3.9 / 4.1 µs at 1e3 / 1e4 / 1e5 alerts (constant); old linear scan 85 / 1,064 / 13,832 µs.
- Golden diff vs baseline (all differences intended):
  - Monaco: alerts 5,377 → 1,801 (≈ one per decision; the old key multiplied entries by triggering driver). SIA identical. Cards 20 REJECTED → 20 REJECTED.
  - Las Vegas: alerts 1,357 → 496. SIA identical. Cards 4 REJECTED / 16 PROVISIONAL → 5 / 15. Cause: correct per-driver attribution.
- Deferred to Phase 14 (recorded, not claimed): the 250K-event multi-session memory before/after measurement.
- Tests: `tests/test_fusion_state.py`, 9 passed. Covers multi-session × driver × contract × scope × revision, healthy-sibling-does-not-mask-degraded, scope exclusion, active-never-evicted, session close + store history, the trigger-subject attribution regression, and lookup-cost tests.

Note (independent review, after Phase 3): `close_session()` no longer runs on stop or `/api/live/stop`, because `start()` resumes the same session and run. It still runs on completion, reset and session switch. See Phase 3 review below.

## Phase 3 — SIA/Fusion semantics: PASSED (commit `f789a11`, review fixes `0d93bec`)

Details: [FUSION_AND_SIA_FINAL.md](FUSION_AND_SIA_FINAL.md) (sections A–D).

**Diagnosis:**
- 100% of baseline DEGRADED verdicts (Monaco 884, Las Vegas 348) came from freshness ageing of one-shot capture records, not from value or timing violations.
- The binding witness `COMMON_CAUSE_EXPOSURE` was informational. It appeared only because the lowering emitted no witness.

**Fix:**
- Freshness was removed from the 5 runtime contracts.
- Declared evaluation profiles: SINGLE_ORIGIN_CAPTURE / MULTI_ORIGIN, taken from the registry's `declared_source_origins`. Undeclared → strict MULTI_ORIGIN.
- One derived `lap_start` per (session, driver, lap).
- Fusion applies the semantics table through the scope-covering AlertIndex. Undeclared or unmapped contracts fail closed.
- `confidence_basis: "unavailable"` and a deterministic `evidence_coverage`.
- The SIA kernel is unchanged: my kernel edit broke kernel invariants and was reverted, and no kernel defect was proven.

**Results after the review fixes:**

| | Monaco | Las Vegas |
|---|---|---|
| DEGRADED verdicts | 884 → 0 | 348 → 0 |
| Cards | 20 REJECTED → 20 PROVISIONAL | 4 REJECTED / 16 PROVISIONAL → 20 PROVISIONAL |
| Quarantines (all POST_FINALITY) | 14, unchanged | 238, unchanged |
| PI95 coverage | 86.91%, unchanged | n/a |

Accounting gap is 0 for every agent. Full suite: 648 passed, 19 skipped. Frontend `tsc` is clean.

**Hydrogen review (general-purpose subagent, diff `63ca62b..f789a11`):** 11 findings, all confirmed and all fixed except one remaining item (see FUSION_AND_SIA_FINAL.md §D):
- (1) A late DEGRADED never rejected an existing card → SIA re-evaluation of the cards in scope.
- (2)(3) CONFIRMED with zero or partial SIA coverage → full finalized HEALTHY coverage required.
- (4) Accounting race under interleaved async dispatch → open-input counter.
- (5) Stop closed a resumable session.
- (6) Relaxed profile was the default.
- (7) Scope-less alerts borrowed the trigger driver.
- (8) Coverage could exceed 1.
- (9) Float laps.
- (10) Weak tests.
- (11) Report claims.

Remaining: the `vehicle_response` lap fallback to 2 (recorded debt).

Deliberate test changes:
- The no-SIA corroboration test now expects PROVISIONAL.
- Ablation fixtures send contract-scoped decisions, and the no-SIA scenario is relabelled not confirmable per the semantics table.
- Thresholds are unchanged.

## Phases 4–13 — agentic transformation

Detailed entries: [../agentic_transformation/EXECUTION_LEDGER.md](../agentic_transformation/EXECUTION_LEDGER.md).

| Phase | Status | Commit |
|---|---|---|
| 4 Responsibility boundaries | PASSED (docs; no behaviour change) | phase-4 |
| 5 Domain tools + snapshot | PASSED | phase-5 |
| 6 Evidence + grounding validator | PASSED | phase-6 |

---

## Prior session (preserved verbatim below; written before Master Prompt v2)

# CALIBREV2 Transformation Execution Ledger

## Control record

- Working checkout: `E:\Caliberv2`, branch `main`, initial HEAD `3d018b204e6dfe0b4d3032ad4fa54b2bb937916c`.
- No tracked modifications were present at start. Pre-existing untracked `.serena/`, `reports/agent_architecture/`, and `reports/agent_benchmark/` are preserved.
- Graphify graph was built at the current HEAD (`3d018b2`), 4,464 nodes / 10,556 links. Targeted Graphify queries confirm runtime dispatch symbols; broader counts are treated as leads only.
- Linked worktree metadata lists `.claude/worktrees/calibre-remediation-phases-f5aba9` on `fix/audit-remediation`, marked prunable. The recorded path does not exist, so it was not inspected or cleaned. The branch remains untouched.
- Existing `fix/audit-remediation` history contains unmerged remediation commits, including source and capture changes. It is read-only reference evidence; no switch, cherry-pick, merge, or overwrite is planned.
- Connected GitHub repository search found no installed repository match for CALIBREV2. Local history is the available history source in this environment.
- Python `3.13.12`, pytest `9.1.1`, Ruff `0.15.17`, Docker `29.9.3` are available.
- No live paid provider traffic, commits, pushes, destructive cleanup, or credential inspection are authorized/performed.

## Task ledger

| ID | Priority | Scope | Status | Validation / blocker |
|---|---|---|---|---|
| T-00 | P0 | Establish checkout, Graphify, git/worktree/stash baseline | Complete | Captured above; stale linked worktree path remains untouched |
| T-01 | P0 | Record test and static-analysis baseline; inspect existing evidence reports | Complete | Baseline: 456 passed, 18 skipped, one warning. Ruff reported 2 pre-existing unused imports in `test_live_timing_ingestion.py`; `pip check` found global dependency conflicts. Docker engine pipe is unavailable. |
| T-02 | P0 | Repair actual normalized-topic delivery to TyreStrategy and VehicleResponse | Complete | Runtime wiring now sends laps to A3/A4 and race-control events to A3/A4; `SAFETY_CAR_ENDED` clears state. Focused app-path tests pass. |
| T-03 | P0 | Add application-level regression tests for PULSE routing/state/strategy/idempotency | Complete | `test_runtime_agent_dispatch.py` exercises create_app lifespan, replay normalization, lap degradation, pit strategy output, neutralization recovery and duplicate normalized events. `test_phase10_audit_regressions.py` verifies the event dedupe return contract. |
| T-04 | P0 | Revalidate SIA scope and uncertainty behavior | Complete | Open-reference target checks now require scope match; time conversion rejects under-scoped `lap_start` facts; bounds inside the configured uncertainty band produce `SUSPECT`. Full SIA suite: 278 passed. |
| T-05 | P0 | Revalidate fusion identities, severity/versioning/deduplication | Complete | Alerts key by session, driver, contract, decision, and scope; stale revisions are ignored, unrelated healthy alerts do not erase degraded alerts, strategy updates supersede the latest assessment version, and repeated input/evidence is boundedly deduplicated. Independent review found no current-path defect; old alerts remain conservatively session-wide and finding-ID reuse could suppress a revision. |
| T-06 | P0 | Consolidate A3/A4 estimator ownership | Complete | Runtime and vertical-slice harness share pace/degradation estimators with VehicleResponse as lap observer. Target-lap histories exclude current/future laps. Focused tests pass and independent reviewer confirmed runtime and harness ownership. |
| T-07 | P0 | CALIBRE integrity rules (timestamps, bounded buffer, failure codes) | In progress | Removed fabricated timestamps and scope defaults; bounded SDK histories and per-key state; reject unknown diagnostic codes. CALIBRE suite 44 passed; independent review identified gaps addressed in current changes. Existing public exports are preserved. |
| T-08 | P0 | API/replay control plane and frontend integration | In progress | Run endpoints use the replay controller; stop waits for in-flight processing. Offline API tests 20 passed, frontend typecheck passed. Playwright checked mocked nonzero failure metrics and disconnected/reconnecting state; zero/missing fields, completed replay and end-to-end browser verification remain. Independent review confirmed the stop race was resolved. |
| T-09 | P1 | Kafka/Flink taxonomy, partitioning, recovery, durability | In progress | `PIT_SPEED` and `SPEED_TRAP` now use raw timing positions so Python and Flink both route them to driver state; two offline routing regressions pass. Scope semantics, partitioning and service-level checks remain; Docker engine pipe is unavailable. |
| T-10 | P1 | Performance, persistence, long-duration profile | Complete | Bounded `StreamNormalizer` (`MAX_LIVE_SESSIONS=4`, `N_CLOSED_SESSIONS=2`, `MAX_EVENTS_PER_SESSION=250_000`, non-reactivating `_closed` duplicates), `BaseAgent.output_finding_ids` (`deque(maxlen=5000)` + `_output_finding_id_set`), `IntegrityAgent.restore_checkpoint` deque sync + `_lap_start_admitted`, `ConsequenceFusionEngine.closed_heads` session cap + non-quadratic `evidence_refs`, `StateStore` caps (`20k` findings / `10k` assessments / O(1) superseding / `projector._driver_last_lap_num` reset), `ReplayController._checkpoints` cross-session cap (`4`), `UsageLedger._day_cost` 366d cap. Honest 252,510-event soak vs `09d6159`: traced memory plateau `6,506 KB` (peak `10,011 KB` vs `22,483 KB` linear growth on `09d6159`), RSS plateau `66.38 MB` (vs `95.21 MB`), `0` missed/false duplicates (`09d6159` falsely dropped `12,500` seek events). Note: `calibre-v2-pre-run-20261209` is `09d6159` (where `StreamNormalizer` matched Phase 0 `3d018b2`, while Phases 1–12 had already bounded `AlertIndex`, `Analyst`, and `ExecutionRecord`). |
| T-11 | P1 | Agentic layer, LLM infrastructure/router, benchmark | Complete (offline gate; live NOT RUN; human NOT COLLECTED) | Phase 13 offline benchmark (`benchmark_tasks.jsonl` 12/12 C & D[faithful], 4/4 D sabotage rejected; `conversational_extension_v1.1.jsonl` 24x3 offline arms `1.000` correctness/groundedness, `0` sabotaged accepted), original `v1` restored & hashed alongside `v1.1`, Hydrogen findings reconciled (`413 passed`, ruff clean). See `reports/agentic_transformation/AGENTIC_BENCHMARK_RESULTS.md`. |
| T-12 | P2 | Complexity reduction and security hardening | Pending | Preserve SIA and transport safeguards |
| T-13 | P0 | Full verification, independent review, final scorecards/reports | Pending | Only after repairs are complete |

Update this ledger after each batch; record exact commits only if the user later authorizes commits. No commit will be created by this task without authorization.
