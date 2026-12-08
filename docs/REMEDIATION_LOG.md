# Remediation log

One entry per change: ID, files, why, test evidence. Newest phase last.

Test environment: Python 3.12.3, dependencies installed from `main/backend/requirements.lock` (`uv pip sync`). "With Kafka" means the 3-broker cluster from `docker-compose.kafka.yml` was running locally. Flink was not running.

## Phase 0: Baseline

### Baseline before any change (commit `220f98e`)
- `python -m pytest -q` with unpinned deps (FastAPI 0.165.0, Python 3.13): **1 failed, 454 passed, 19 skipped**.
  - The failure is `test_phase10_audit_regressions.py::test_api_routes_deduplicated_and_validation_enforced` (`assert 0 == 1`).
- Frontend `npx tsc -b`: OK.

### P0-01: Pin FastAPI below 0.137 and add a lockfile (CH-23 part 1, O-1)
- **Files:** `main/backend/pyproject.toml`, `main/backend/requirements.txt`, `main/backend/requirements.lock` (new, `uv pip compile pyproject.toml --extra dev --python-version 3.12 --universal`).
- **Why:** FastAPI 0.137.0 started wrapping included routers in `_IncludedRouter`, so `app.routes` no longer lists `/api/replay/status`. I bisected it with a 6-line app:
  - `0.136.3` → `/api/x` listed;
  - `0.137.2`, `0.140.0`, `0.165.0` → `None`.
  - The test itself is correct. I didn't change it because it relies on public behaviour and the alternative uses a private class.
- **Evidence:**
  - With the lockfile (FastAPI 0.136.3, Python 3.12, Kafka off): **455 passed, 19 skipped, 0 failed**.
  - With the 3-broker cluster up: **467 passed, 7 skipped, 0 failed**.
  - Remaining skips: 6 need Flink, and 1 needs a FastF1 cache at a path the test expects (`test_phase3_f1_scientific.py:210`).

## Phase 1: Simulation-enriched replay of real races (CH-01 revised, D1)

### P1-01: Honest provenance labels, enforced at load time
- **Files:**
  - `pulse/contracts.py` (`Interpretation.SIMULATED`)
  - `pulse/replay/provenance.py` (new)
  - `pulse/replay/controller.py`
  - `pulse/simulator/scenarios.py`
  - `main/frontend/src/types.ts`
  - `tests/test_capture_provenance.py` (new)
- **Why:** The audit's #1 finding: synthetic data carried `FIA_OFFICIAL_TIMING`/`OBSERVED`. The old loader relabelled the provider to `LAB_COMPOSED_ARCHIVE` but kept `OBSERVED`, which hid the problem instead of refusing it. The loader now rejects:
  - official-feed claims;
  - simulator output not labelled `SIMULATED`;
  - `OBSERVED` envelopes inside a `SYNTHETIC` capture.
- **Evidence:**
  - **Before:** `test_capture_provenance.py` failed at collection, because the validator didn't exist. Running the old loader on a legacy envelope returned `True -> LAB_COMPOSED_ARCHIVE OBSERVED`: the capture was accepted and relabelled.
  - **After:** 9/9 tests pass. `test_loader_refuses_legacy_capture` checks that the same legacy envelope now raises `CaptureProvenanceError`.

### P1-02: SIA origin and grade for simulated and public evidence
- **Files:** `pulse/integrity/bridge.py`, `pulse/integrity/contracts.py`.
- **Why:**
  - `SIMULATED` maps to quality grade `SUSPECT`, so simulated values can never be HEALTHY.
  - New origins: `CALIBRE_SIM` → `CALIBRE_CHANNEL_SIMULATOR`, and `OPENF1` → `F1_FOM_TIMING`. Previously OpenF1 was aliased to `TRACINGINSIGHTS`.
  - `DRIVER_TELEMETRY` now feeds only `vehicle_speed`. Simulated channels no longer count as position evidence.
  - `OPENF1` is admissible wherever the other public timing origins are. `CALIBRE_SIM` is admissible only for `vehicle_speed`.
- **Design choice:** Simulated evidence stays usable for the demo, because the pit-speed contract admits it, but it can only ever be SUSPECT. Shipped captures can't reach HEALTHY on simulated values alone.
- **Evidence:** `test_simulated_evidence_is_never_graded_healthy` passes.

### P1-03: Seeded channel simulator and one re-runnable capture builder
- **Files:**
  - `pulse/simulator/channels.py` (new)
  - `main/scripts/build_captures.py` (new)
  - `main/scripts/requirements-data.txt` (new, fastf1 only)
  - `main/scripts/generate_full_race_telemetry.py` (now Monaco-only and SIMULATED)
  - `tests/test_channel_simulator.py` (new)
- **Why:** D1. Real timing comes from free sources, and the missing channels are simulated and labelled. The builder:
  - fetches once with rate limits (OpenF1 1 req/s, Jolpica 2 req/s, generic User-Agent);
  - caches under `data/cache/` and treats an OpenF1 404 as "no rows";
  - aligns FastF1 session time to UTC using track-status changes paired with race-control messages;
  - supports `--offline` for rebuilds from cache.
- **Simulator:** `calibre-channel-sim-v1`, seed `20261201`.
  - The speed profile is built from corner apex speeds; braking at 35 m/s², accelerating at 9 m/s², capped at 330 km/h.
  - The profile is scaled so each simulated lap takes exactly the real lap time.
  - The pit-lane limit applies inside the real pit window.
  - DRS is **not** simulated (`None`), because the circuit data has no DRS-zone positions.
- **Evidence:**
  - 5/5 simulator tests pass.
  - Time-averaged simulated speed matches the real lap time within 1%: Silverstone at 92 s gives 230.6 vs 230.5 km/h.
  - Same seed gives the same channels; a different seed gives different channels.
  - Rebuilding with `--offline` from cache reproduces all 9 captures.

### P1-04: Captures rebuilt; envelopes out of git; registry reads manifests
- **Files:**
  - `captures/*/{capture_manifest,entry_list,session_info}.json`
  - `captures/*/envelopes.jsonl` (untracked)
  - Old Silverstone side files deleted
  - `.gitignore`
  - `pulse/sessions/registry.py`
  - `tests/test_acquisition_provenance.py`
- **Why:**
  - The old Silverstone capture had integer 110–114 s laps, 31 laps for a 52-lap race, and season 2024.
  - Suzuka "2026" had 2024 timestamps.
  - Every car showed identical telemetry.
  - Now: real race length, season, lap times (Silverstone median 93.3 s, 882 distinct values out of 970 laps), real retirements (Ocon lap 9, Magnussen lap 31, Gasly lap 46), and per-car simulated channels.
  - `f1-2026-suzuka-race` is now the real 2026 Japanese GP (OpenF1 session 11253).
- **Test changed (intentional, not weakened):** `test_silverstone_capture_manifest_declares_lab_regime` asserted the old `LAB` label, which is no longer true. I replaced it with `test_silverstone_capture_manifest_declares_honest_regime`. It asserts `PUBLIC` + `SIMULATION_ENRICHED_REPLAY`, a recorded simulation model and seed, only the providers `OPENF1`/`JOLPICA`/`CALIBRE_SIM`, SIMULATED > 0, and season 2023 with 52 laps. That is more checks than before.
- **New test:** `test_built_captures_pass_provenance_validation` validates every built capture: provenance rules, non-negative times, integer starting positions.

**Interpretation counts per capture (envelopes)**

| Capture | Before: total | Before: interpretation | After: total | After: interpretation | Real neutralisations |
|---|---|---|---|---|---|
| f1-2021-abu-dhabi | 24,523 | OBSERVED 24,523 (all `FIA_OFFICIAL_TIMING`) | 49,282 | OBSERVED 1,256 · DERIVED 1,000 · SIMULATED 47,026 | VSC 1, SC 1 |
| f1-2021-belgium | 24,528 | OBSERVED 24,528 | 6,571 | OBSERVED 79 · DERIVED 60 · SIMULATED 6,432 | red flag 1 (3 laps behind SC; real) |
| f1-2021-saudi-arabia | 24,418 | OBSERVED 24,418 | 67,639 | OBSERVED 1,205 · DERIVED 845 · SIMULATED 65,589 | VSC 4, SC 1, red 2 |
| f1-2023-australia | 24,527 | OBSERVED 24,527 | 95,284 | OBSERVED 21,814 · SIMULATED 73,470 | VSC 1, SC 3, red 4 |
| f1-2023-austria | 24,731 | OBSERVED 24,731 | 76,764 | OBSERVED 27,166 · SIMULATED 49,598 | VSC 1, SC 1 |
| f1-2023-las-vegas | 24,445 | OBSERVED 24,445 | 70,847 | OBSERVED 20,026 · SIMULATED 50,821 | VSC 1, SC 2 |
| f1-2023-silverstone-race | 72,642 | OBSERVED 72,642 | 71,950 | OBSERVED 24,063 · SIMULATED 47,887 | VSC 1, SC 1 |
| f1-2024-united-states | 24,498 | OBSERVED 24,498 | 77,051 | OBSERVED 22,381 · SIMULATED 54,670 | SC 1 |
| f1-2026-suzuka-race | 72,617 | OBSERVED 72,617 | 85,458 | OBSERVED 29,648 · SIMULATED 55,810 | SC 1 |
| f1-2026-monaco-sim (fictional) | 72,926 | OBSERVED 72,926 | 72,926 | SIMULATED 72,926 | VSC (fictional) |

The old 2021–2024 captures were 600-second windows. The new ones are full races.

**Full-race pipeline run** (MEMORY mode, seek to end, my scratch harness)

| Capture | Events | ev/s | Assessments | SIA decisions | PIT_WINDOW findings |
|---|---|---|---|---|---|
| Silverstone | 71,950 | 816 | 235, all PACE_DEVIATION | 971 (954 DEGRADED, 17 HEALTHY) | 8, all for drivers 2/10/11/16 (the 4 lowest numbers), same 10.5/13.0 s |
| Austria | 76,764 | 549 | 416 (1 PIT_WINDOW) | 1,352 | — |
| Abu Dhabi | 49,282 | 574 | 237 | 999 | — |

The Silverstone pit-window row shows audit finding #5 directly. Now that captures no longer pre-bake `affected_drivers`, the agent falls back to the lowest car numbers. Phase 2 fixes this (CH-08).

**Suite after Phase 1:** `pytest` with the 3-broker Kafka up gives **480 passed, 7 skipped, 0 failed** (was 467/7/0). Frontend `tsc -b`: OK.

**Open / UNVERIFIED**
- Building on a fresh machine needs network access to OpenF1 and Jolpica. FastF1 fetches only for races missing from its cache. The F1 archive returned 401 from the cloud sandbox, so the 2021 races come from the cache in `data/fastf1_cache` (copied, never modified).
- Exact licence terms for OpenF1/Jolpica data are UNVERIFIED. The data is not redistributed in git.
- During red-flag stoppages the simulator keeps scaling a very long "lap" instead of parking the car.
- OpenF1 has no pit rows for 2023 Australia, so that capture has no PIT events.
- OpenF1 also publishes real car telemetry (`car_data`: speed, throttle, brake, gear, rpm, DRS) for 2023+. I followed D1 and simulated these channels. Using the real ones would be possible later.

## Phase 2: Core logic

### P2-01: Per-chain versioning and immutable assessments (CH-02, CH-03, P-1, P-2)
- **Files:** `pulse/contracts.py`, `pulse/agents/fusion.py`, `pulse/state/store.py`, `tests/test_assessment_revisions.py` (new), `tests/test_golden_full_race.py` (new), `tests/test_fusion.py`, `tests/test_multi_agent_pipeline.py`.
- **Why:** Pace assessments and strategy assessments shared one version counter per driver. Once a driver had two pace assessments, the pit-window path (`if assessment_version < 2`) never fired again, and its ID was hard-coded to `-v2`. On the full Silverstone race this meant 8 pit-window findings and **0** pit-window assessments.
- **Change:**
  - Each (session, driver, chain) has its own head; chains are `PACE` (pace/vehicle findings) and `STRATEGY` (exposure and pit window). The next revision is always `head.version + 1` with ID `impact-{session}-{driver}-{chain}-v{n}`. No hard-coded `-v2`, and no synthetic v1 invented from a pit-window finding.
  - Every pit-window finding now produces a revision. An exposure finding that arrives after a pit window produces a revision that adds its evidence (it used to mutate the current assessment in place).
  - `Assessment` is `frozen`. Superseding replaces the old revision in history with a `SUPERSEDED` copy (`mark_superseded`); the original object never changes.
- **Evidence:**
  - **Before:** `test_assessment_revisions.py` 3/3 failed (assignment did not raise; 0 pit-window assessments after 3 pace findings; pit chain versions `[1, 3]`). `test_golden_full_race.py::test_vsc_yields_pit_window_assessment...` failed: no pit-window assessment for drivers 2, 10, 11, 16.
  - **After:** all 5 pass. The golden test replays Silverstone 2023 to 5 min after the Safety Car comes in (about 80 s) and also checks every revision is exactly `superseded + 1` with unique IDs.
- **Tests changed (intentional):** three assertions read `v1.status == SUPERSEDED` on an object held from before the revision. That requires mutation, which CH-03 removes. They now check the SUPERSEDED copy in `assessment_history` and also assert the original object is unchanged, which is stricter.

### P2-02: Integrity findings carry the scope of their decision (CH-05, P-3)
- **Files:** `pulse/integrity/agent.py`, `tests/test_integrity_scope.py` (new).
- **Why:** One SIA tick re-evaluates every open decision, but each finding took `subject` from the event that triggered the tick. Fusion then applied driver A's integrity verdict to driver B.
- **Change:** subject, session and lap come from the decision's scope (`driver_id`, `lap_number`, `session_id`). Session-scoped decisions have no driver, so fusion treats them as session-level alerts. The trigger event stays in `evidence_refs`.
- **Evidence:**
  - **Before:** the new two-driver test failed (`subject.driver_number == 2` for driver 1's decision). On the first 15,000 events of Silverstone 2023, **705 of 919** driver-scoped integrity findings named the wrong driver.
  - **After:** the test passes; the same replay gives **919 of 919** matching, and the 4 session-scoped findings have no driver.

### P2-03: One shared pace/tyre model; corroboration by model lineage (CH-10)
- **Files:** `pulse/analytics/pace_tyre_model.py` (new), `pulse/agents/vehicle_response.py`, `pulse/agents/tyre_strategy.py`, `pulse/agents/fusion.py`, `pulse/analytics/pace_and_tyre.py`, `pulse/main.py`, `pulse/testing/orchestrator.py`, `tests/test_shared_pace_tyre_model.py` (new).
- **Why:** Agents 03 and 04 each ran their own copy of the same pace and degradation estimators on the same laps. Fusion then counted the two agents' agreement as independent corroboration.
- **Change:**
  - `PaceTyreModel` observes each (session, driver, lap) once and returns one `LapUpdate` (causal prediction, clean-air state, pit flags, degradation before/after). Both agents get the same instance from `main.py`. About 120 lines of duplicated parsing and estimator calls were removed from the two agents.
  - Pace, degradation and pit-window findings carry `model_lineage = calibre-pace-tyre-model-v1`. Fusion counts independent corroboration by lineage (falling back to the agent ID when none is declared), so the pace finding no longer corroborates the pit-window finding built from the same model.
  - A lap with no lap number is no longer treated as lap 2 (agent 03) or lap 1 (agent 04). Agent 03 still reports it with `lap_number: null` and nothing is learned from it; agent 04 records INSUFFICIENT_DATA (part of P-5).
  - Pit-in and out-laps come from `PIT_ENTRY`/`PIT_EXIT` events. Before, agent 04 opened **two** new stints per stop (it handled both `PIT_EXIT` and `TYRE_FITTED` as a stint start), and the lap payloads never carry pit flags. A second report of the same stop now only fills in the compound.
- **Evidence:**
  - **Before:** all 4 new tests failed (agents took no shared model; same-lineage corroboration returned `(False, True)`).
  - **After:** they pass.

### P2-04: Runtime uses the evaluated interval method (CH-17)
- **Files:** `pulse/analytics/pace_and_tyre.py` (`conformal_half_width`, `conformal_intervals` flag), `pulse/analytics/pace_tyre_model.py`, `main/scripts/measure_interval_coverage.py` (new), tests in `test_shared_pace_tyre_model.py`.
- **Why:** The ~94% coverage claim came from interval code that only ran in the evaluation harness. The runtime used a fixed 2.6σ width.
- **Change:** the harness's split-conformal rule (driver-stint errors, then session error pool, then Student-t) is now a function used by the runtime model. The harness's own "existing" baseline still uses the old width, so its comparison is unchanged.
- **Measured** with `measure_interval_coverage.py` (clean-air green-flag laps with a calibrated baseline, interval predicted before the lap):

| Capture | Laps | Before (2.6σ) | After (conformal) | Median width after |
|---|---|---|---|---|
| Abu Dhabi 2021 | 43 | 88.4% | 93.0% | 2.38 s |
| Saudi Arabia 2021 | 30 | 73.3% | 80.0% | 2.11 s |
| Australia 2023 | 313 | 92.3% | 93.9% | 1.63 s |
| Austria 2023 | 638 | 91.5% | 94.5% | 1.96 s |
| Las Vegas 2023 | 200 | 87.5% | 92.5% | 2.63 s |
| Silverstone 2023 | 285 | 98.6% | 99.3% | 1.51 s |
| United States 2024 | 533 | 89.9% | 92.5% | 1.83 s |
| Suzuka 2026 | 330 | 93.3% | 94.6% | 1.77 s |
| **Pooled** | **2,372** | **91.7%** | **94.2%** | |

  Belgium 2021 has no qualifying laps (3 laps behind the Safety Car). The 2021 races have few qualifying laps because FastF1 gives no intervals there, so clean air is mostly UNKNOWN.
- **Honest status:** coverage is **94.2%, slightly under the nominal 95%**, and it varies by race (80–99%). These races were not held out from the method's design, so this is not an out-of-sample result.
- **Test:** `test_runtime_interval_coverage_on_real_races_is_near_nominal` asserts ≥93% on Austria + United States (0.936 now; it was 0.908 with the fixed width, so it fails on the old code).

### P2-05: Exposure for every running driver; per-circuit pit loss; in-race calibration fires (CH-08, CH-09)
- **Files:** `pulse/agents/tyre_strategy.py`, `pulse/agents/event_control.py`, `pulse/analytics/pace_and_tyre.py`, `pulse/analytics/pace_tyre_model.py`, `pulse/main.py`, `pulse/circuits/pit_loss.py` (new), `pulse/circuits/data/pit_loss.json` (new, derived stats only), `main/scripts/build_pit_loss_tables.py` (new), `tests/test_pit_exposure.py` (new), `tests/test_golden_full_race.py`.
- **Root cause found on the way:** `main.py` never routed `LAP_COMPLETED` to the tyre-strategy agent (the driver-laps handler only called agents 03 and 06). Agent 04 therefore never saw a lap: no degradation data, no field gaps, and `driver_stints` only held drivers who had pitted. That is why the Phase 1 run showed pit windows for "the 4 lowest numbers". Fixed by routing laps to agent 04.
- **CH-08:** at each VSC/SC, agent 04 evaluates every running driver (has completed a lap, not retired). Race control's `affected_drivers` is kept only as the label `listed_by_race_control`. Each finding adds `gap_ahead_sec`, `gap_behind_sec`, `current_position`, `positions_lost_if_pit`, `stint_plan` (laps remaining, compounds used, mandatory stop pending under the two-dry-compounds rule), `pit_loss_source` and a one-line `explanation`. Agent 01 no longer invents exposure levels (it ranked the first-listed car `CRITICAL_OPPORTUNITY`); its exposure findings now say `LISTED_BY_RACE_CONTROL` / `UNASSESSED`.
- **CH-09:**
  - `build_pit_loss_tables.py` measures every stop in OpenF1 2023–2025 races at the 11 circuits: `loss = in_lap + out_lap − (field median of non-pitting cars on the same two laps)`. 33 races, 690 green stops. Only per-stop losses are committed; raw responses stay in `data/cache`.
  - Runtime prior = median of the **other** seasons at that circuit (a replayed race never calibrates itself). Examples: Red Bull Ring 20.9 s (n=74), Spa 18.9 s (n=77), Monaco 17.6 s (n=42), Silverstone 24.7 s (n=13, wide ±7.6 s).
  - In-race calibration now fires: pit-in/out laps come from `PIT_ENTRY`/`PIT_EXIT`, and each finished stop is measured against the field on the same laps. Silverstone 2023: 10 green stops measured in-race (median 19.9 s), so the VSC findings are `EMPIRICAL_PIT_CALIBRATED`.
  - **Not used, honestly labelled:** stops under VSC/SC (historical and in-race) mostly straddle a regime change and come out *above* the green loss (Silverstone 2023 in-race median 24 s vs 19.9 s green). The VSC/SC loss is therefore still the green loss × a generic ratio, flagged `neutralised_loss_basis: GENERIC_RATIO_OF_GREEN_UNVERIFIED`. Jolpica has no pit-lane timing and FastF1 2021 was not used for the tables (OpenF1 covers 2023+).
- **Evidence:**
  - **Before:** `test_pit_exposure.py::test_vsc_evaluates_every_running_driver...` failed (`{3} == {1..7}`: only the race-control-listed car was evaluated). The extended golden test failed: no pit-window assessment for running drivers 1, 4, 14, 44, 77, and laps remaining `None`.
  - **After:** both pass. Silverstone 2023 VSC (lap 33): 18 running drivers evaluated. Net saving 9.8 s for all (it is a circuit-wide pit-loss delta), but rejoin, positions lost, gaps and stint plan differ by driver: P1 → rejoins P2, P4 → P10, P5 (already used two compounds) has no mandatory stop.
- **Still open (CH-30):** 29 of 36 pit-window assessments at Silverstone are `REJECTED` by fusion because the SIA verdicts are DEGRADED (single-origin common cause, S-4).

**Suite after P2-05** (3-broker Kafka up, Flink containers stopped): **496 passed, 7 skipped, 0 failed**.

## Phase 2 status at handoff (2026-12-01)
Work moves to Claude Code on Jatin's PC. Everything above is committed; the suite is green (496 passed, 7 skipped, 0 failed with Kafka up and Flink stopped).

| Item | Status |
|---|---|
| CH-02/03, P-1, P-2 | Done (P2-01) |
| CH-05, P-3 | Done (P2-02) |
| CH-10 | Done (P2-03) |
| CH-17 | Done (P2-04): runtime coverage 94.2% pooled, slightly under nominal 95% |
| CH-08, CH-09 | Done (P2-05) |
| P-5 (lap defaults) | Partly done: no default lap numbers in agents 03/04 |
| CH-19 / P-4 / P-5 / P-6 | **Not started**: signed pace delta (`fusion.py`, `-abs(delta)`), remaining silent defaults (uncertainty 0.5/3.0 s, retirement reason, projector `rain_risk` 10.0, UI team "Ferrari"), hard-coded `data_coverage` in `_build_provisional_v1` and the pit-window revision |
| CH-20 | **Not started**: typed Pydantic model per finding type |
| P-10 / P-12 | **Not started**: bound `StreamNormalizer._seen_events` and assessment `evidence_refs`; report replay time compression (`controller.py`, 2.5 s gap cap) |
| CH-30 / S-3 / S-4 / S-5 | **Not started**: position-decision cadence vs deadlines, `lap_time` time class, a capture that can reach HEALTHY |

Known environment notes: with the Flink containers running, 5 Flink tests fail ("Flink SQL submission completed but failed to capture Job ID"); with Flink stopped they skip. That belongs to Phase 3 (Flink must do real work).

## Phase 2 (rest): completed on Jatin's PC (2026-12-02)

Environment: Windows 11, Python 3.12.11 venv (`uv venv --python 3.12`, then `uv pip install -r main/backend/requirements.lock -r main/scripts/requirements-data.txt`), Docker Desktop with the existing 3-broker `kafka-1..3` containers, Flink containers stopped. Branch `fix/audit-remediation` fetched from the two bundles at `56d45fc`, checked out in the worktree `.claude/worktrees/calibre-remediation-phases-f5aba9`.

Captures rebuilt with `python main/scripts/build_captures.py` (network to OpenF1/Jolpica): every capture reproduced the envelope and interpretation counts in the P1-04 table exactly (e.g. Silverstone 71,950 = OBSERVED 24,063 + SIMULATED 47,887). The only diff was CRLF line endings in the tracked manifests, which P2-11 fixes.

### P2-06: Signed pace deltas, no silent defaults, coverage from what arrived (CH-19, P-4, P-5, P-6)
- **Files:** `pulse/agents/fusion.py`, `pulse/agents/event_control.py`, `pulse/analytics/pace_and_tyre.py`, `pulse/stream/projections.py`, `main/frontend/src/components/EvidenceDrawer.tsx`, `tests/test_honest_defaults.py` (new).
- **Why and what:**
  - P-4: the pace path built its forecast from `-abs(delta)`, so a lap 0.8 s *faster* than baseline was forecast as a 0.6–1.0 s *loss*. It now uses the signed value (`gain = -pace_delta`).
  - P-5, each default replaced by `None` plus an explicit UNKNOWN:
    - fusion pace uncertainty `0.5 s` → `uncertainty_sec: None`, `forecast_interval: UNKNOWN` and no gap range. The observation itself keeps its status: only the forecast is unknown.
    - fusion pit-window uncertainty `3.0 s` and saving `0.0 s` → `None` plus the conflict `UNCERTAINTY_UNKNOWN`, which blocks CONFIRMED. Target compound `"H"` → `UNKNOWN`, mode `"VSC"` → `NEUTRALISATION`.
    - retirement reason `"Mechanical failure"` → `"UNKNOWN"`.
    - pit-window horizon `10 laps` when race length is unknown → horizon `None`, uncertainty `None`, optimistic/conservative scenarios `None`.
    - projector weather: assumed `10 %` rain risk and `33.5 °C` track temperature. Real captures carry OpenF1 `rainfall` and no rain risk, so every sector read "Dry · 33.5 °C" with an invented 94 % confidence. Sectors now update only from fields that arrived; the invented confidence is gone.
    - UI: team `"Ferrari"` → `"Team unknown"`; revision `2` → `"unknown"`.
  - P-6: `data_coverage` is computed. Fusion records which domain each finding type evidences (event context, track state, strategy, vehicle response) per session and per driver. A domain is COMPLETE only if one of its findings arrived, otherwise MISSING. Provisional v1 used to claim `event_context` and `track_state` COMPLETE regardless.
- **Two fixtures made explicit (assertions unchanged):** `pulse/analytics/baseline_comparison.py` (the SIA/fusion ablation harness) and `test_multi_agent_pipeline.py::test_agent_5_asynchronous_fusion_and_revisions` built pit-window findings without `uncertainty_sec` and silently relied on the 3.0 s default to reach CONFIRMED. Agent 04 always emits `uncertainty_sec`, so the fixtures now state `3.0` explicitly. Without that, both failed with the fix in place (precision 0.0; status PROVISIONAL), which is exactly the default being removed.
- **Evidence:** `test_honest_defaults.py` on the old code (`56d45fc`, throwaway worktree): **7 failed, 1 passed**. The one that passed checks that a slower lap is still a loss, which was already correct. With the fix: **8 passed**.

### P2-07: Typed result model per finding type (CH-20)
- **Files:** `pulse/findings.py` (new), `pulse/agents/base.py`, `pulse/agents/fusion.py`, `tests/test_typed_findings.py` (new).
- **Change:** one Pydantic model per finding type: PACE_DEVIATION/VEHICLE_ANOMALY, DEGRADATION_ANALYSIS, PIT_WINDOW_OPPORTUNITY, DRIVER_EVENT_EXPOSURE, INTEGRITY_ASSESSMENT (and its aliases), RACE_EVENT_LIFECYCLE/STEWARD_ACTION/INCIDENT_TRACK_HAZARD, DRIVER_RETIREMENT, WEATHER_*/TRACK_CONDITION_STATE.
  - `Finding.result` stays a dict on the wire. Extra keys are kept.
  - A known key with the wrong type is rejected in two places: `BaseAgent.emit_finding` refuses to publish it, and fusion drops it as FAILED instead of reading it.
  - Fusion now reads typed attributes only (no `result.get(...)` left); the remaining `.get` calls are on its own internal dicts.
- **Evidence:** before, the test module fails at import (`No module named 'pulse.findings'`). After: **5 passed**, including a check that every finding type an agent emits has a model.

### P2-08: Bounded memory (P-10) and reported replay compression (P-12)
- **Files:** `pulse/stream/normalizer.py`, `pulse/agents/fusion.py`, `pulse/replay/controller.py`, `tests/test_bounded_state.py` (new).
- **P-10:**
  - The normalizer's dedup set becomes a 50,000-ID window (set + FIFO). Duplicates are redeliveries that arrive close together; a full race is about 100k events.
  - A fusion revision now cites its own evidence plus the revision it supersedes, capped at 64 refs. The rest of the lineage is reachable through `supersedes_assessment_id`. Before, each revision copied every predecessor's refs, so size grew linearly with the chain.
- **P-12:** the 2.5 s gap cap is now `ReplayController.MAX_GAP_MS` (`None` means real gaps). Every compression is counted, and `/api/replay/status` reports `timeCompression: {maxGapMs, compressedGaps, eventTimeSkippedMs}`.
- **Evidence:** before, import fails (`MAX_EVIDENCE_REFS` does not exist; the normalizer takes no window). After: **3 passed**. After 200 pace revisions, the last one has 2 refs (`[ev-199, v199-id]`); 1,000 events leave 100 IDs in a 100-ID window while a recent duplicate is still caught; a 10-minute red flag is reported as 597.5 s of skipped event time.

### P2-09: SIA contracts fit the data (CH-30, S-3, S-4, S-5)
- **Files:** `pulse/integrity/contracts.py`, `pulse/integrity/bridge.py`, `tests/test_contract_fit.py` (new), `main/scripts/sia_verdict_profile.py` (new, measurement tool).
- **Root cause (measured, differs from the audit's reading):** `sia_verdict_profile.py` replays a full capture and tallies verdicts, primary witnesses and every witness code. On Silverstone 2023, the 954 DEGRADED lap-time decisions carried **only** `COMMON_CAUSE_EXPOSURE`, and so did the 16 HEALTHY ones. That witness is a WARNING, and `binding_witness()` shows it only because it is first in the precedence list. The real cause is the lap record's `freshness.hard_age_s = 30`: `_leaf_timeline` turns evidence older than 30 s DEGRADED, and it emits no witness for that. A completed lap time is a one-off record, so every lap decision went DEGRADED 30 s after the lap and was finalized that way. The 16 HEALTHY decisions were the last laps, still inside 30 s at the end of the replay.
- **Change:**
  - S-4: `lap_record` has no freshness limit (a record does not go stale). Weather, a real stream, keeps its limit.
  - S-3: positions are judged once per driver-lap from the end-of-lap position in `LAP_COMPLETED`, with no freshness limit. The 1 Hz `POSITION_UPDATE`/`INTERVAL_UPDATE` stream no longer feeds SIA. In the new captures those samples carry no lap number, so they never formed a decision at all: the old captures' 1,999 finality quarantines had turned into **zero position coverage**.
  - S-5 (verified, not a defect): lap atoms are typed SESSION_ELAPSED and the contract wants ABSOLUTE_UTC. `resolve_time` converts them legally through the `session_t0` reference fact, and no ILLEGAL_TIME_CLASS witness appears in the data. The impact is a declared dependency on `S:PULSE_PIPELINE` (who admits `session_t0`), which is one of the three single points of failure listed. A test now pins this.
  - No second origin was added. With the freshness fix, observed single-source decisions reach HEALTHY under a contract that declares `resilience_requirement 0` and informational corroboration. The `COMMON_CAUSE_EXPOSURE` warning stays on every verdict, so the single-source limitation remains visible. A second origin (Jolpica lap times, which share the FOM upstream) is possible but not needed to reach HEALTHY honestly.
  - Simulated evidence still never reaches HEALTHY (a `CALIBRE_SIM`/SIMULATED lap stays non-HEALTHY; test).
- **Measured, full Silverstone 2023 (71,950 events):**

| | Before | After |
|---|---|---|
| lap_time decisions | 954 DEGRADED, 16 HEALTHY | **970 HEALTHY** |
| driver_position decisions | 0 | **970 HEALTHY** (one per driver-lap) |
| pit-window assessments | 29 REJECTED, 5 PROVISIONAL, 2 SUPERSEDED | **0 REJECTED**, 1 CONFIRMED, 17 PROVISIONAL, 18 SUPERSEDED |

- **Evidence:** `test_contract_fit.py` on old code: **3 failed, 2 passed**. The two that passed are the S-5 conversion and simulated-never-HEALTHY checks, both already true. After: **5 passed**.
- **Open:** SIA core emits no witness when the freshness timeline degrades a decision, so the "primary witness" names an unrelated warning. That misled the audit. Fixing it means changing `sia_core_v3` (stdlib-only, deterministic; the change would be allowed), but it alters verdict hashes for every stored chain. I left it as an explicit decision for Jatin.

### P2-10: FastF1 archive works locally; 2021 captures get real intervals
- The F1 live-timing archive, which returned 401 from the cloud sandbox, **works from this PC**: `fastf1.get_session(2021, 'Abu Dhabi', 'R').load(...)` fetched timing and race-control data into a scratch cache.
- FastF1's timing stream (`GapToLeader`, `IntervalToPositionAhead`, `Position`; 22,892 samples for Abu Dhabi 2021) is also in the shipped offline cache (`_extended_timing_data`). `build_captures.py` now uses it for the 2021 races. Position, gap and interval samples are OBSERVED (provider FASTF1), and each lap takes the last sample at or before its end. The DERIVED per-lap reconstruction is kept only as a fallback.
- Shortcut, documented in code: FastF1 has no public stream accessor, so this uses `fastf1._api.timing_data`. Re-check it on FastF1 upgrades.
- `test_phase3_f1_scientific.py` hard-coded `E:\Caliberv2\data\fastf1_cache`, so it ran only in the main checkout on this one PC. It now resolves the repo-relative `data/fastf1_cache` (assertions unchanged) and passes in any checkout.
- Counts after the rebuild: see the table under "Suite after Phase 2".

### P2-11: Builder writes LF on Windows
- `build_captures.py` wrote CRLF manifests on Windows, so a rebuild showed every tracked manifest as modified. It now passes `newline="\n"`.

**2021 captures after P2-10** (`build_captures.py --offline`, from the shipped cache)

| Capture | Before: OBSERVED / DERIVED | After: OBSERVED / DERIVED | POSITION_UPDATE before → after |
|---|---|---|---|
| f1-2021-abu-dhabi | 1,256 / 1,000 | **24,129 / 0** | 1,000 → 22,873 |
| f1-2021-saudi-arabia | 1,205 / 845 | **19,724 / 0** | 845 → 18,519 |
| f1-2021-belgium | 79 / 60 | **1,628 / 0** | 60 → 1,549 |

Formation-lap samples before the first lap start are dropped, the same rule the OpenF1 path uses. My first build kept them and `test_built_captures_pass_provenance_validation` caught the negative `session_elapsed_ms`.

**Interval coverage re-measured** (`python main/scripts/measure_interval_coverage.py`): real intervals make clean air knowable on the 2021 races, so many more laps qualify.

| Capture | Laps (P2-04 → now) | Coverage | Median width |
|---|---|---|---|
| Abu Dhabi 2021 | 43 → **402** | 94.3% | 1.83 s |
| Saudi Arabia 2021 | 30 → **237** | **88.2%** | 5.26 s |
| others | unchanged | unchanged | unchanged |
| **Pooled** | 2,372 → **2,938** | **93.9%** (was 94.2%) | |

Saudi Arabia 2021 (two red flags, four VSCs) is the weakest race. Coverage stays below the nominal 95%, and that statement stands.

### Suite after Phase 2
| When | Command | Result |
|---|---|---|
| Handoff baseline (cloud, 3-broker Kafka, Flink stopped) | `python -m pytest -q -p no:cacheprovider` | 496 passed, 7 skipped, 0 failed |
| After P2-06..P2-09 (this PC, same setup) | same | **518 passed, 6 skipped, 0 failed** (4 min 46 s) |
| After P2-10 capture rebuild, on the committed state (`e228edf`) | same | **518 passed, 6 skipped, 0 failed** (3 min 54 s) |

The six skips are all Flink-offline. The former FastF1 skip now runs and passes. Frontend `npx tsc -b`: clean.

### Phase 2 open issues / decisions
- **Decision for Jatin (SIA core):** when the freshness timeline degrades a decision, SIA records no witness. The "primary witness" then names whichever warning comes first in precedence, as in P2-09. Fixing it is a small stdlib-only change in `sia_core_v3/evaluator.py`, but it changes verdict hashes. Not done.
- Interval coverage is 93.9% pooled and 88.2% on Saudi Arabia 2021: below nominal, and not an out-of-sample result.
- No second independent origin for lap times. HEALTHY is reached under the contract's declared single-source assumptions, and `COMMON_CAUSE_EXPOSURE` stays visible on every verdict.

### Phase 2 status (final)
| Item | Status |
|---|---|
| CH-02/03, P-1, P-2 | Done (P2-01) |
| CH-05, P-3 | Done (P2-02) |
| CH-10 | Done (P2-03) |
| CH-17 | Done (P2-04, re-measured in P2-10): 93.9% pooled on 2,938 laps; below nominal 95% |
| CH-08, CH-09 | Done (P2-05) |
| CH-19, P-4, P-5, P-6 | Done (P2-06) |
| CH-20 | Done (P2-07) |
| P-10, P-12 | Done (P2-08) |
| CH-30, S-3, S-4 | Done (P2-09); S-5 verified as a legal conversion, not a defect |
| FastF1 archive | Works locally; 2021 captures now carry real intervals (P2-10) |

Commits: `e39793a` (CH-19/CH-20), `50c06c9` (P-10/P-12), `4899415` (CH-30), `e228edf` (2021 data), plus this log.

## Phase 3 (IN PROGRESS note, superseded by "Phase 3: Kafka and streaming (completed)" below)

Committed as work in progress. The full suite has **not** been run on this state, so expect breakage. Done and tested individually:
- **CH-04:** root cause: `AdminClient` defines `__len__`, so `bool(admin)` is False and `ensure_topics` always returned early. Fixed; startup now creates and then *requires* every topic. `test_kafka_topics.py` on an empty 1-broker cluster: before, 0 topics created; after, passes.
- **Topic diet:** a single catalogue in `pulse/topics.py` (21 → 17 topics): one raw topic `pulse.raw.events.v1`, 5 canonical, 5 agent, 1 intelligence, 1 DLQ. The `calibre.*`, feature, ops and unused intelligence topics are gone. Deleted `DriverSlots`, `TransactionalProcessor`, `CalibreConsumer`, `UnifiedKafkaBroker`, `IdempotentVerdictSink`, `calibre_core/kafka_io.py`, and three stale benchmark scripts.
- Keys are `session:driver` with murmur2 (the same as Flink's sink), and 3 driver partitions. The producer is asynchronous and idempotent with a bounded in-flight window. The consumer is at-most-once (commits before processing; `test_amo...` fails with commit-after and passes with commit-before). Per-stream `stream_seq`, with gaps sent to MISSING_DATA atoms (new SIA contract `stream_completeness`) and to `gaps_total`, and duplicates dropped. Handler errors follow an explicit SKIP_AND_DLQ policy; the `bench-`/`diag-` filters are removed; pause uses partition pause/resume; startup rebuilds from offset 0; `/metrics` serves Prometheus text; `/api/health` reports consumer death.
- Compose: a 1-broker default (`localhost:9092`) and a 3-broker `resilience` profile. T1, T2, T3, T7, the gap test and the AMO test passed against real brokers. The Flink JAR comes from `main/scripts/fetch_flink_jar.py` (SHA-256 pinned, matches the Maven SHA-1).
- Flink: the job is now a template rendered from `pulse/routing.py` (the same table as the Python normalizer), with an event-time temporal join stamping `race_state` and the job name hashed from its SQL. The job-ID failure now surfaces sql-client `[ERROR]` lines.

**Open, where I stopped:** `test_normalizer_parity.py`. All 17 events arrive with matching topic and key, but Flink stamps everything after the SC as `VSC`: the versioned view (`ROW_NUMBER ... ORDER BY event_ts DESC`) does not version per change. Next step: build the versioned table from an upsert-kafka changelog keyed by run, or use an append-only versioned stream. Also not yet done: the CH-13 kill-and-restart test, K9 JSON Schemas, benchmark numbers, docstring wording, the full suite, and Phases 4–6.

## Phase 3: Kafka and streaming (completed 2026-12-02)

Replaces the "Phase 3 (IN PROGRESS)" note above (commit `02ca966`). Environment: the new 1-broker demo (`calibre-kafka`, `localhost:9092`) is the default, the 3-broker cluster runs alongside under the `resilience` profile, and Flink 1.18.1 runs with the connector JAR fetched by script.

### P3-01: Topics from one catalogue, created and required at startup (CH-04, K11)
- **Root cause:** `confluent_kafka.admin.AdminClient` defines `__len__` (its queue length, 0), so `bool(admin)` is False and `if not self._admin: return` skipped topic creation on every start. Errors were also swallowed as warnings.
- **Change:**
  - `pulse/topics.py` is the single source of truth.
  - `kafka_io.build_topic_catalogue` derives every topic from it.
  - `KafkaBroker.ensure_topics` creates the missing ones, waits a bounded time for metadata, then `require_topics` fails startup if any is still missing.
  - Replication follows the cluster: RF = min(3, brokers), min ISR 2 at RF 3, else 1. The 1-broker demo and the 3-broker resilience cluster both work.
- **Evidence:** `test_kafka_topics.py` deletes every `pulse.*` topic, then starts the broker.
  - **Before** (old code, empty 1-broker cluster): 0 topics created, and startup reported success.
  - **After:** passes, with every catalogue topic present.

### P3-02: Topic diet and dead code
- **70 → 13 topics.** Before: the catalogue's 69 entries plus the integrity topic, which was used but missing from the catalogue. After:
  - 1 raw topic `pulse.raw.events.v1`
  - 5 canonical topics
  - 5 agent findings topics (including integrity)
  - 1 intelligence topic (driver impact)
  - 1 DLQ topic `pulse.dlq.v1` (renamed from `pulse.dlq`)
- **Removed:**
  - 40 `calibre.*` topics
  - 3 `pulse.features.*` topics
  - 2 `pulse.ops.*` topics
  - 3 unused intelligence topics
  - `pulse.agent.race_impact`
  - 8 raw topics, merged into the single raw topic
- **One raw topic with one partition, instead of nine.** No consumer ever read the per-type raw topics separately (both normalizers read all of them). Flink's event-time stage needs the raw stream in event-time order, and Kafka orders only within a partition: with 3 raw partitions, records of a partition Flink read later were dropped as late (359 in a 40 s run at 5×). One partition easily carries the measured load (P3-10). `RAW_TOPICS` stays as a compatibility map onto the single topic.
- **Deleted:** `DriverSlots`, `driver_partition`, `TransactionalProcessor`, `CalibreConsumer`, `UnifiedKafkaBroker`, `IdempotentVerdictSink` (the offset dedup table), `calibre_core/kafka_io.py`, and three benchmark scripts that only exercised dead topics and EOS (`benchmark_kafka_production.py`, `benchmark_kafka_sustained.py`, `benchmark_phase_j_kafka_sustained.py`). `benchmark_pipeline_latency.py` was replaced by `benchmark_e2e.py`.
- **Tests removed with the code they tested** (not to make anything pass):
  - `test_kafka_unit.py`: 4 `DriverSlots`/`driver_partition` tests and the compact-topic config test.
  - Old T1–T10 suite: T4 cooperative rebalance and T9 static membership (`CalibreConsumer` deleted), T5 EOS transactions (D7), T6 SQLite sink (deleted), T8 `calibre.guard.clock` (topic never used), T10 `DriverSlots` hash parity.
  - `test_phase_h_verification.py`: the `IdempotentVerdictSink` test.
- **Migrated** to the runtime topics and D7 semantics: T1 key affinity, T2/T3 broker failures (resilience profile), T7 DLQ. New: the AMO and gap tests.

### P3-03: Keying, partitions, asynchronous producer (CH-11, K4, CH-12, K3)
- Key = `session:driver` (`session:segment` or `session` for session-wide events), placed by murmur2 on the producer (`partitioner=murmur2_random`), the same partitioner as the Java client Flink's sink uses. `DriverSlots` is gone.
- **Partition count 3** for the driver-keyed canonical, agent and intelligence topics, 1 for the raw topic and session-wide topics. The justification is measured, see P3-10:
  - the busiest capture peaks far below what one partition carries;
  - so the count is about parallelism, not throughput: up to 3 consumers, and one leader per broker in the resilience cluster;
  - per-driver order holds because the key is per driver.
- `AsyncProducer` is idempotent (`acks=all`) with a bounded in-flight window (10,000). `KafkaBroker.publish` enqueues and returns, so local dispatch never waits for a broker ack. Delivery failures are counted (`pulse_producer_records_total{outcome="failed"}`) and logged.
- Test T1 (20 drivers, 3 partitions): every key stays on one partition and in order, and keys spread across partitions.

### P3-04: At-most-once with gap detection (D7, K7, K8)
- **Consumer** (`pulse/stream/consumer.py`) commits each batch's offsets *before* processing it.
  - **Regression evidence:** `test_amo_commit_happens_before_processing` kills the handler mid-batch. With the order flipped to commit-after (the old behaviour) it **fails** (no partition committed); with commit-first it **passes**.
- **Sequence numbers:** every produced event gets a `stream_seq` per (run, key, canonical topic) (new `EventEnvelope.stream_seq`). The first version numbered per (run, key) across all five canonical topics. Those topics are read at different speeds, so in-order records looked lost (218 false gaps in one benchmark) and were then dropped as "duplicates" when they arrived. Kafka keeps each (key, topic) stream in order, so only real losses show now. A record that does arrive after being declared lost is processed and counted as late (`pulse_late_after_gap_total`), never dropped. Unit test: `test_sequence_tracker_processes_a_record_that_arrives_after_being_declared_lost`.
  - `SequenceTracker` drops a repeated number (`pulse_duplicates_dropped_total`). This replaces the offset dedup table, and also absorbs Flink's at-least-once repeats after a restart.
  - A number missing beyond a 64-record reorder window is declared lost:
    - `pulse_gaps_total` and `pulse_lost_events_total` go up;
    - a `MISSING_DATA` envelope goes to SIA. A new contract, `stream_completeness`, has bounds 0..0 on `missing_events`, so that driver-lap becomes DEGRADED instead of silently thinner.
  - Test `test_gap_is_reported_and_duplicate_dropped`: sequence `1,2,2,4..8` gives handled `[1,2,4..8]`, gaps `[[3]]`, and 1 duplicate dropped.
- The idempotent producer is kept. No transactions anywhere. The misleading "exactly-once" module docstring was rewritten.

### P3-05: Startup rebuild, earliest offsets, kill-and-restart (CH-13)
- A fresh consumer group starts at `earliest`.
- On startup the consumer reads the canonical topics from offset 0 up to their current end and rebuilds agent state for the **newest run in the log** (chosen by broker timestamp, since runs interleave across partitions), with publishing suppressed. It then points the replay controller at that session and continues live.
- Fixed on the way: `main.py` called `store.switch_session` *after* the consumer started, which would have wiped a rebuild.
- **Evidence:** `test_restart_rebuild.py` runs the real backend (uvicorn, KAFKA mode, SIA WAL off), replays Silverstone at 5×, hard-kills it after 25 s, and restarts.
  - Before the kill the process had seen 905 canonical events; Kafka held 921 for that run (16 still in flight); the restarted process rebuilt **exactly 921**, in the same session.
  - **Cost:** the rebuild scans the whole retained log (2.16M records on this development cluster, 68 s). It grows with retention; see the open issues.

### P3-06: Handler errors, filters, pause (CH-14, P-7, P-8, P-9)
- **One explicit policy, `SKIP_AND_DLQ`:** a handler exception is counted per topic (`pulse_handler_errors_total`), logged with coordinates, and the raw record goes to `pulse.dlq.v1` with `dlq.source.topic/partition/offset` and `dlq.error.type/message` headers. Consumption continues.
- A non-JSON record no longer kills the consumer task: the deserializer returns raw bytes and the policy applies. Test T7 now sends a malformed record and a poison one and expects 2 DLQ entries.
- The `bench-`/`diag-` and `e2e-session-`/`sess-ph-` run filters were removed from production code.
- Pausing replay pauses the consumer's partitions; the droppable 5,000-record deque is gone.

### P3-07: Flink does real work: event-time race-state stamping (K5, P-11)
- **The job is a template rendered from `pulse/routing.py`**, the same routing and race-state tables the Python fallback normalizer uses, so they cannot drift. The job name carries a hash of the rendered SQL, so a change redeploys and a stale job is never reused.
- **The job:**
  1. reads the raw topic with event-time watermarks;
  2. stamps every event with the race state (GREEN / VSC / VSC_ENDING / SC / SC_ENDING / RED / CHEQUERED, UNKNOWN before the first change) valid **at its event time**, using an event-time OVER window per (run, session): LAST_VALUE of state changes, ties going to the race-control event;
  3. deduplicates by `event_id`;
  4. routes to the canonical topics keyed exactly like the producer, carrying the stamp in a `race_state` header.
- The Python normalizer stamps the same way, with a per-run timeline and a bisect lookup.
- **The agents use the stamp:** `PaceTyreModel.observe_lap(race_state=...)` decides "neutralised" from it, instead of the agent's arrival-order state. Race control and laps travel on different topics, so arrival order can be wrong. Test: `test_race_state_stamp_use.py`.
- **Event time:**
  - Replays re-send the same historical timestamps, so each run's clock is `event_time_utc` + a constant per-run offset (`time.replay_clock_ms`; offset 0 for live data). Event-time gaps are preserved exactly, and a later run never lands behind an earlier run's watermark.
  - The producer writes that clock as the Kafka record timestamp (CreateTime), and Flink watermarks that column.
  - At startup the broker reads the newest raw timestamp, so new runs start after anything already in Kafka.
- **What it took (all found by tests against the running cluster):**
  - A watermark over `JSON_VALUE` failed Flink 1.18 code generation ("Cannot determine simple type name org"), hence the record-timestamp watermark.
  - An event-time temporal join against a `ROW_NUMBER`-deduplicated versioned view stamped every later event with the first version only. Replaced by the OVER window.
  - A rowtime keep-first dedup emits retractions the OVER window cannot consume. Dedup now runs after stamping, on processing time, which is insert-only (copies share an event time, hence the same stamp).
  - `table.exec.source.idle-timeout` made a resuming partition's records "late": **8,745 of 71,950** were dropped (`numLateRecordsDropped`). Idleness was removed, and the raw topic became a single partition (above).
  - Many events share a timestamp (every car's channels at one instant). With a watermark equal to the newest timestamp, every later record at that instant was dropped as late (541 in one run). The watermark now trails by 1 ms.
  - Non-raw records (findings, assessments) had advanced the producer's event clock and pushed it ahead of the next raw event. Only raw records drive the clock now.
  - A new job's source started at "latest" only once its reader started (about 10 s after deployment), losing a run's first events. A new deployment now reads from its submission time (`scan.startup.mode = timestamp`); restarts restore offsets from checkpoints.
  - When raw traffic pauses or the producer stops, a HEARTBEAT record (no `event_id`; the job drops it) 1 ms after the newest event releases the last events. Raw records are never stamped below it, so at most a tie straddling a pause moves by 1 ms.
  - Checkpoints of the buffering OVER state exceeded the 5 MB JobManager memory limit (26 failures in a row). They now go to filesystem storage on a volume shared by the job and task manager.
  - Each job version has its own consumer group, so a changed job starts at the latest offset instead of replaying an older version's backlog.
- **The "failed to capture Job ID" failure:**
  - sql-client printed `[ERROR] ...` and exited 0, and the client only looked for "Job ID". It now raises with the error text and the next lines.
  - The SQL file is written with LF endings.
  - The job's REST appearance is awaited for up to 15 s and matched by name.
- **Evidence:** `test_normalizer_parity.py` produces 17 events (incl. a VSC/event tie, SC, SC ending, green, a segment-keyed event and a retirement) through Flink and through the Python normalizer. **Before:** the first temporal-join version disagreed on 7 of 17 stamps. **After:** topic, key and stamp are identical for all 17, and the stamps are the expected ones.
  - With Flink running, `test_phase4_reliability::test_01` normalises a full race (71,950 events) through Flink with **0 missing**; it was 71,950 missing at the start of this phase.
  - `test_07` asserts the new job shape (one source, OverAggregate, Deduplicate, five sinks) instead of the old ≥ 18 vertices.
  - The fault-injection duplicate test gets exactly 1 record.
- **Known, documented difference:** the Python fallback stamps on arrival, while Flink waits for the watermark. They agree whenever a race-control event is not delivered after driver events with later event times, which holds for replay (captures are sorted).

### P3-08: JSON Schemas (K9)
- `main/schemas/{event_envelope,finding,assessment}.v1.json` are generated from the Pydantic models by `main/scripts/export_schemas.py` (`--check` for CI).
- `test_schemas.py` fails if they drift, validates one envelope of every event type in the Silverstone capture, and rejects a finding with driver 120.
- `jsonschema` was added as a dev dependency; the lockfile change was additions only.

### P3-09: Metrics and health (CH-27)
- `GET /api/metrics` (Prometheus text, no client library) exposes:
  - `pulse_consumer_lag{topic,partition}`
  - `pulse_consumer_up`
  - `pulse_stage_latency_seconds{stage=...}`: summary with p50/p95/p99, for `ingest_to_handled` and per-topic handler time
  - `pulse_producer_ack_latency_ms`
  - `pulse_producer_records_total{outcome}`
  - `pulse_producer_in_flight`
  - `pulse_dlq_total`
  - `pulse_gaps_total`
  - `pulse_lost_events_total`
  - `pulse_duplicates_dropped_total`
  - `pulse_late_after_gap_total`
  - `pulse_handler_errors_total`
  - `pulse_sia_decisions{state}`
- `/api/health` reports `kafka_consumer: {alive, error, rebuilt_records, rebuild_seconds, delivery, gaps_total, lost_events_total}` and turns `status` to DEGRADED if the consumer task died or Kafka disconnected.

### P3-10: Compose, JAR, benchmark
- `docker-compose.kafka.yml`:
  - default: 1 broker + Flink;
  - `resilience` profile: the 3-broker cluster;
  - `ui` profile: kafka-ui;
  - fixed project name `caliberv2`.
- `main/scripts/fetch_flink_jar.py` downloads the connector from Maven Central and checks a pinned SHA-256. The local JAR's SHA-1 matched Maven's published value. The download path itself was not exercised here: the JAR was already on this PC.
- Benchmark numbers: see "Measurements" below.

### Measurements (this PC: Windows 11, Docker Desktop, 1-broker demo, Flink 1.18.1 parallelism 1)
`python main/scripts/benchmark_e2e.py --speed 5 --seconds 60`. Each figure is the second run, so the Flink job was already running. "Live-phase gaps" counts gaps reported after the startup rebuild; the rebuild itself re-reads earlier benchmark runs whose first events were lost while a new job version was deploying.

| | Flink normaliser | Python fallback |
|---|---|---|
| End to end (raw publish → normaliser → Kafka → agents done), p50 / p95 / p99 | **314 / 460 / 671 ms** | **58 / 71 / 76 ms** |
| Producer ack (callers do not wait for it), p50 / p95 | 55 / 61 ms | 52 / 62 ms |
| Events published / s | 60.9 | 60.8 |
| Real-time factor (requested 5×) | **4.06** | **4.06** |
| Flink late records dropped | **0** | n/a |
| Live-phase sequence gaps | **0** | **0** |
| Repeats dropped by sequence | 12 | 28 |

- The Flink path is slower because the event-time stage holds each event until the watermark passes it, i.e. until the next event arrives. That is the cost of event-time correctness; the Python path stamps on arrival.
- RTF was 3.12–3.28 before P3-11 on both paths, so the shortfall from 5× was not Kafka or Flink. A same-timestamp `asyncio.sleep(0.002)` took about 15 ms on Windows' timer, with about 20 events per instant. It is now a plain yield. The rest of the shortfall is the same timer granularity on the paced waits.

**Partition sizing.** Silverstone 2023 at 1× has a mean of 14.0 events/s, p99 28/s and max 31/s (71,950 events over 5,151 s). At the 5× maximum replay speed that is at most 155 events/s, a tiny fraction of one partition's capacity. Hence 1 raw partition (ordering), and 3 for the driver-keyed downstream topics (consumer parallelism; one leader per broker in the resilience cluster).

**Failover and restart.**
- T2: one of 3 brokers stopped during ingest, **0 failed deliveries** (100/100).
- T3: two of 3 stopped, **0 of 3 writes acknowledged**. Correct: they cannot reach min ISR 2.
- CH-13 kill-and-restart: **921/921** canonical records of the killed run rebuilt.

### P3-11: Replay pacing
- `pulse/replay/controller.py`: events that share a timestamp no longer sleep 2 ms each, they yield. RTF at 5×: 3.28 → 4.06.

### Suite after Phase 3
`python -m pytest -q -p no:cacheprovider` (1-broker Kafka default, 3-broker resilience cluster and Flink all running, so nothing is skipped):
- Before this phase: 518 passed, 6 skipped (Flink tests skipped while Flink was stopped).
- Full run on the final Phase 3 tree: **530 passed, 1 failed, 0 skipped**.
  - The failure was order-dependent: `test_kafka_topics` empties the cluster and cancels the Flink job, so `test_13a` met a job seconds old with no checkpoint yet.
  - Fixed in that test's teardown: it redeploys the job and waits for its first checkpoint. Those two files then gave **19 passed**.
  - The next full run is recorded at the Phase 4 boundary.
- Frontend `tsc -b`: see Phase 6.

### Phase 3 open issues / decisions
- **Startup rebuild scans the whole retained log** (2.16M records, 68 s on this development cluster). It grows with retention (7 days). Options: a run index (first offset of each run), or a compacted "run start" topic. Not done.
- The Flink path's end-to-end p95 is about 0.46 s at 5× replay. That is inherent to waiting for the watermark (≈ the gap to the next event).
- Gaps found during the startup rebuild are reported to SIA too. They are real (those records are not in Kafka), but they belong to a past run.
- `fetch_flink_jar.py`'s download path was not exercised (the JAR was already present; checksum verified).

## Phase 4 continuation (2026-12-08)

### P4-C01: Scope agent integrity verdicts to the session and requested lap
- **Files:** `main/backend/pulse/agents_v2/tools.py`; existing regression `main/backend/tests/test_agents_v2.py`.
- **Why:** verdicts from another session could be selected, and an earlier lap was not considered when the requested lap had no verdict.
- **Before:** `test_driver_verdict_ignores_other_sessions_and_future_laps` failed: returned HEALTHY instead of SUSPECT.
- **After:** that test passed; earlier verdicts are eligible and future laps and other sessions are excluded.
- **Grounding check:** `test_grounding_hyphenated_driver_list_keeps_negative_values` passed before any production change and again after; the reported hyphen-list defect was not reproduced by this example. No grounding implementation change was made.
- **Validation:** both named tests passed together (`python -m pytest main/backend/tests/test_agents_v2.py::test_driver_verdict_ignores_other_sessions_and_future_laps main/backend/tests/test_agents_v2.py::test_grounding_hyphenated_driver_list_keeps_negative_values -q -p no:cacheprovider`). Full suite is blocked at collection by the missing `scripts.run_stack` module; other Phase 4 failures remain.

## Phase 5 continuation (2026-12-08)

### P5-C01: Avoid duplicated and unsupported pit labels
- **Files:** `main/scripts/eval_consequences.py`; existing regression tests in `main/backend/tests/test_phase5_evaluation.py`.
- **Why:** closed intervals counted boundary pit entries in adjacent windows; a capture without any pit entries was incorrectly treated as negative evidence. Windows now use an exclusive end and unavailable labels are excluded from scoring.
- **Before:** `test_mode_transition_never_counts_one_stop_twice` and `test_empty_pit_feed_does_not_create_negative_labels` failed.
- **After:** those two tests and `test_stop_saving_uses_field_controls_and_excludes_other_pitters` passed (3 passed; offline pytest, no cache provider).
- **Limit:** a pit entry anywhere in a capture is only a coarse availability signal, not proof of complete feed coverage. Six other Phase 5 tests remain failing; the evaluation has not been run on captures or validated end-to-end.

### P5-C02: Correct fault-injection ground truth and recovery reporting
- **File:** `main/scripts/sia_fault_injection.py`.
- **Why:** zero fault rate still injected a fault; session-level stale-feed faults were counted as zero; recovery could be reported without a detected outage. Stale detection is now limited to the outage window and recovery requires a later healthy observation.
- **Before:** `test_stale_session_cannot_claim_recovery_without_a_detection` and `test_zero_rate_does_not_inject_a_fault` failed.
- **After:** both tests pass (`python -m pytest main/backend/tests/test_phase5_evaluation.py::<test name> -q -p no:cacheprovider`); prior generated reports were not regenerated.

### P5-C03: Honest interval, probability and ablation scoring
- **File:** `main/scripts/eval_consequences.py`.
- **Why:** interval coverage used the wrong bounds, bootstrap samples with no probabilities were scored as zero error, and LLM replay misses could enter the ablation summary. Measured intervals now use recommendation net bounds; unscored probabilities return no Brier score; unverified LLM variants are excluded. The tyre-age baseline receives its own Brier score.
- **Before:** `test_coverage_uses_net_bounds_and_excludes_unobserved_stops`, `test_unscored_probabilities_cannot_make_brier_look_perfect`, and `test_cache_miss_is_excluded_from_llm_comparison` failed (missing functions).
- **After:** the offline Phase 5 test file reported 8 passed and 1 failed; the remaining failure is sequence-gap evidence. Capture evaluation and comparability of measured stop savings to net bounds remain UNVERIFIED.

### P5-C04: Generate gap evidence from omitted sequence numbers
- **File:** `main/scripts/sia_fault_injection.py`.
- **Why:** injected MISSING_DATA evidence claimed three missing records without identifying or simulating them. The harness now omits three numbers from a synthetic stream and feeds later arrivals through the runtime SequenceTracker; the detected numbers populate the evidence.
- **Before:** `test_gap_evidence_reports_sequence_numbers_actually_omitted` failed with missing `lost_seq`.
- **After:** `python -m pytest main/backend/tests/test_phase5_evaluation.py -q -p no:cacheprovider` passed (9 passed). This tests the tracker and SIA evidence in-process, not end-to-end Kafka delivery.

### P5-C05: Ignore driverless findings in driver evaluation
- **Files:** `main/scripts/eval_consequences.py`, `main/backend/tests/test_phase5_evaluation.py`.
- **Why:** deterministic capture evaluation stopped with a `DriverRow.driver_number` validation error after encountering a driverless pit-window finding.
- **Before:** `test_pit_findings_exclude_driverless_and_unrelated_triggers` failed because the filtering helper did not exist; the capture run failed on the driverless value.
- **After:** offline Phase 5 regression suite: 10 passed. Capture-wide validation remains pending.

### P5-C06: Deterministic capture evaluation (preliminary)
- **Command:** `.venv/Scripts/python.exe -c "import asyncio,sys; sys.path.insert(0,'main'); from scripts.eval_consequences import evaluate; print(asyncio.run(evaluate(0,11)))"` with `PULSE_LLM_MODE=replay`, `PULSE_TRANSPORT_MODE=MEMORY`; executed using an equivalent command that printed summary fields only, without overwriting existing reports.
- **Result:** 27 windows (9 VSC, 11 SC, 7 red), 17 with predictions, 250 scored decisions, 122 observed pitting drivers. System precision 0.264, recall 1.000, Brier 0.736; always-pit matched these figures. Tyre-age baseline precision 0.415, recall 0.591, Brier 0.328. Affected-driver recall 0.541. Reported interval coverage 0.197 on 66 stops, median width 3.7 s.
- **Limits:** observed pit choices are not ground truth for optimal strategy; pit-feed availability is coarse; comparability between net recommendation bounds and measured pit-loss savings is UNVERIFIED. No LLM ablation was performed. This is preliminary, not a claim of model quality.

### P4-C02: Restrict proposal grounding to driver evidence
- **Files:** `main/backend/pulse/agents_v2/graph.py`; existing regression `main/backend/tests/test_agents_v2.py::test_grounding_is_driver_specific_and_exact`.
- **Why:** field-wide evidence IDs allowed one driver to cite another, numeric matching accepted a different tool value in place of an interval bound, and uncited explanations could be accepted.
- **Before:** the regression failed with a non-deterministic proposal.
- **After:** the named offline regression passed. Broader agent verification remains in progress.

### P4-C03: Stable pit-window finding IDs across replay runs
- **File:** `main/backend/pulse/agents/tyre_strategy.py`.
- **Why:** random finding IDs changed across identical replays, breaking evidence continuity. IDs now derive from session, source identity, event type and time, and driver.
- **Before:** `test_stable_finding_ids_across_replay_runs` failed.
- **After:** the named regression plus `test_pit_exposure.py` passed (3 passed, offline). Existing finding IDs change for newly emitted pit-window findings; downstream migration and broader verification remain necessary.

### P4-C04: Advisory race-control notices respect replay mode
- **File:** `main/backend/pulse/agents_v2/runner.py`.
- **Why:** driverless unclassified notices were discarded; replay notices must never use live inference. The new interpretation is advisory, cites its source finding and creates no decisions.
- **Before:** `test_replay_notices_are_offline_and_unclassified_text_is_advisory` failed with no recorded run.
- **After:** the named offline test passed. Live provider behavior and classification quality remain unverified.

### P4-C05: Degrade malformed provider responses safely
- **Files:** `main/backend/pulse/llm/client.py`, `main/backend/tests/test_agents_v2.py`.
- **Why:** a provider response with no choices raised `IndexError` rather than the documented `LLMUnavailable(INVALID_OUTPUT)` fallback.
- **Before:** `test_llm_empty_choices_degrades_cleanly` failed with `IndexError`.
- **After:** the named regression passed; multi-account tests remain failing and the router is not yet implemented.

### P4-C06 — Account routing and provider failure handling, 2026-12-08

The [client](../main/backend/pulse/llm/client.py) retains cache-first replay and a single live [router](../main/backend/pulse/llm/router.py) for one to three configured accounts. The 30-second default covers duplicate-request queueing, provider waits, backoff and failover. A timeout may be billed twice if retried. Authentication failures disable one account until restart. A 429 uses provider timing or the local breaker when no usable timing exists. The first account remains the source of the legacy top-level quota fields. Inspect the accounts array for individual health. Concurrency controls and counters are process-local.

The expanded mocked suite first reproduced 12 failures, including untrimmed secondary-only credentials, missing failure counts and a hung request outliving its deadline. All 27 router checks subsequently passed. The original 23 agent-v2 cases and 27 router cases cover 50 tests, up from the earlier 27 combined. No live Groq calls were required.

### P4-C07 — Startup and deployment

The checkpoint included a launcher test but no implementation in Git history or the retained stashes. The [launcher](../main/scripts/run_stack.py) verifies the pinned connector for full mode, starts the selected brokers, checks Flink readiness and launches the backend. Demo mode disables Flink discovery. The backend image includes SIA and takes runtime credentials. See [operations](13-setup-configuration-operations.md) for the root build context, key precedence and isolated infrastructure.

### P4-C08 — Evidence and operator decisions

The browser test initially intercepted a Vite source module under /src/api/ as a backend request. Only root /api/ requests are now mocked. All browser assertions were retained. The dashboard labels demo data, accepts a recovered empty driver grid, and shows evidence for the selected assessment. The run list accepts an optional assessment_id and preserves unfiltered behavior. The drawer submits all pending driver choices and renders the server's response.

### Validation commands

From the repository root use Python 3.12, PULSE_LLM_MODE=replay, PULSE_TRANSPORT_MODE=MEMORY and a disposable PULSE_SIA_WAL_PATH. The integration tests access separate local Kafka and Flink services. Use a fresh Compose project and prefix as described in operations. Run in a disposable checkout because the FastF1 cache and full-race reports are tracked.

```powershell
$py = ".venv/Scripts/python.exe"
$test = @("-m", "pytest", "-q", "-p", "no:cacheprovider")
& $py @test main/backend/tests/test_llm_router.py
& $py @test main/backend/tests/test_agents_v2.py::test_duplicate_inputs_share_one_request_and_rotate_keys main/backend/tests/test_agents_v2.py::test_rate_limited_slot_cools_down_and_invalid_responses_degrade
& $py @test main/backend/tests/test_llm_router.py -k secondary-only
& $py @test main/backend/tests/test_agents_v2.py -k "client or replay_mode or 429 or budget or timeouts or invalid_output or empty_choices"
& $py @test main/backend/tests/test_agents_v2.py main/backend/tests/test_llm_router.py main/backend/tests/test_agents.py main/backend/tests/test_multi_agent_pipeline.py main/calibre_core/tests/test_agents_and_contracts.py
& $py @test --collect-only
& $py @test -ra --tb=short --durations=10
& $py @test -ra --tb=short main/backend/tests/test_agents_v2.py main/backend/tests/test_llm_router.py main/backend/tests/test_agents.py main/backend/tests/test_multi_agent_pipeline.py main/calibre_core/tests/test_agents_and_contracts.py main/backend/tests/test_run_stack.py main/backend/tests/test_api.py main/backend/tests/test_phase6_replay_and_api_isolation.py main/backend/tests/test_phase_j_security.py
.venv/Scripts/ruff.exe check --no-cache main/backend/pulse/llm main/backend/tests/test_llm_router.py main/scripts/run_stack.py
Push-Location main/backend
mypy --config-file pyproject.toml --python-executable ../../.venv/Scripts/python.exe --cache-dir=$env:TEMP/calibre-remediation-mypy --follow-imports=silent pulse/llm/router.py pulse/llm/client.py pulse/llm/budget.py ../scripts/run_stack.py pulse/agents_v2/runner.py pulse/agents_v2/graph.py pulse/agents/tyre_strategy.py pulse/main.py pulse/config.py pulse/api/router.py pulse/stream/flink/client.py
Pop-Location
docker build -f main/backend/Dockerfile -t calibre-remediation-check:local .
Push-Location main/frontend
npm run test
npm run typecheck
npm run build
$env:PLAYWRIGHT_CHANNEL = "msedge"
npm run test:e2e
Pop-Location
graphify update .
graphify affected GroqRouter --graph graphify-out/graph.json
```

The first five pytest commands returned 0 with 27, 2, 1, 7 and 68 passes, respectively. These selections overlap. An earlier offline run passed 572 tests with 17 infrastructure skips. The isolated Docker run exercised broker failures, checkpoint recovery and a full 71,950-event historical replay. All 12 replay stages reconciled with zero drops.

Frontend unit tests (5), typecheck, production build and Playwright (1) passed. The backend image started in production security mode with networking disabled, a synthetic secondary-only key and MEMORY transport. The health endpoint returned HTTP 200 without disclosing that key. Mypy passed all 11 selected files. Targeted Ruff passed. Comparing the complete touched Python files against the checkpoint yielded the same 41 existing Ruff diagnostics, with no new ones.


### Final verification, graph sync and publication prep

An earlier full repository run passed **594 tests** against the isolated Kafka and Flink stack in 11m54s. The final rerun, after clarifying the offline FastF1 schedule prerequisite and waiting for Kafka topic metadata to refresh after creation, ran on a fresh isolated three-broker Kafka/Flink stack: **595 passed, 0 failed, 0 skipped** in 5m30s. This includes restart-and-rebuild, both broker fault-injection tests, topic recreation, real Flink normalization and the full historical replay. The separate focused command returned **90 passed** in 3m04s. Earlier focused subsets had 27 router tests, both reported multi-account regressions, the secondary-only configuration test, and seven LLM-client tests pass.

The final Graphify incremental update ran on this worktree. The 5,283-node, 13,668-edge graph places GroqRouter with LLMClient and its RateBudget and CircuitBreaker dependencies. It links to the router regression tests. The client’s traced callers include the agent graph, runner, API and application startup. Graphify includes the assessment filter and evidence drawer and identifies the local stack launcher’s caller/test links. Graphify skips the Playwright TypeScript source and warns that its optional SQL tree-sitter parser is not installed. Those limits do not affect the Python dependency checks. The graph is local and ignored by Git.

The recovered reports under reports/full_race and the FastF1 HTTP cache were clean before verification. This run rewrote them. They are restored to their tracked versions before staging. The pre-existing SIA shared-memory SQLite file remains excluded and preserved. The three stash recovery commits remain intact, and main still points to 220f98e. No Claude settings, licenses or secrets are part of the staged change. The unique Groq branch remains at 10cc8f5. The empty adoring-kalam worktree directory was removed after its lock cleared.

The first Playwright invocation failed because its broad route mock intercepted Vite’s /src/api/integrity.ts module and returned 503. The mock now matches only /api/ endpoints. The unchanged end-to-end assertions pass, including demo recovery and a successful authenticated decision.
