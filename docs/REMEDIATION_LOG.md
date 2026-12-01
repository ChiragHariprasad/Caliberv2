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

## Phase 3 (IN PROGRESS, stopped by usage limit, 2026-12-02): NOT verified as a whole

Committed as work in progress. The full suite has **not** been run on this state, so expect breakage. Done and tested individually:
- **CH-04:** root cause: `AdminClient` defines `__len__`, so `bool(admin)` is False and `ensure_topics` always returned early. Fixed; startup now creates and then *requires* every topic. `test_kafka_topics.py` on an empty 1-broker cluster: before, 0 topics created; after, passes.
- **Topic diet:** a single catalogue in `pulse/topics.py` (21 → 17 topics): one raw topic `pulse.raw.events.v1`, 5 canonical, 5 agent, 1 intelligence, 1 DLQ. The `calibre.*`, feature, ops and unused intelligence topics are gone. Deleted `DriverSlots`, `TransactionalProcessor`, `CalibreConsumer`, `UnifiedKafkaBroker`, `IdempotentVerdictSink`, `calibre_core/kafka_io.py`, and three stale benchmark scripts.
- Keys are `session:driver` with murmur2 (the same as Flink's sink), and 3 driver partitions. The producer is asynchronous and idempotent with a bounded in-flight window. The consumer is at-most-once (commits before processing; `test_amo...` fails with commit-after and passes with commit-before). Per-stream `stream_seq`, with gaps sent to MISSING_DATA atoms (new SIA contract `stream_completeness`) and to `gaps_total`, and duplicates dropped. Handler errors follow an explicit SKIP_AND_DLQ policy; the `bench-`/`diag-` filters are removed; pause uses partition pause/resume; startup rebuilds from offset 0; `/metrics` serves Prometheus text; `/api/health` reports consumer death.
- Compose: a 1-broker default (`localhost:9092`) and a 3-broker `resilience` profile. T1, T2, T3, T7, the gap test and the AMO test passed against real brokers. The Flink JAR comes from `main/scripts/fetch_flink_jar.py` (SHA-256 pinned, matches the Maven SHA-1).
- Flink: the job is now a template rendered from `pulse/routing.py` (the same table as the Python normalizer), with an event-time temporal join stamping `race_state` and the job name hashed from its SQL. The job-ID failure now surfaces sql-client `[ERROR]` lines.

**Open, where I stopped:** `test_normalizer_parity.py`. All 17 events arrive with matching topic and key, but Flink stamps everything after the SC as `VSC`: the versioned view (`ROW_NUMBER ... ORDER BY event_ts DESC`) does not version per change. Next step: build the versioned table from an upsert-kafka changelog keyed by run, or use an append-only versioned stream. Also not yet done: the CH-13 kill-and-restart test, K9 JSON Schemas, benchmark numbers, docstring wording, the full suite, and Phases 4–6.
