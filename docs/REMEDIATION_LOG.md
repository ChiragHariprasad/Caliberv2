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
