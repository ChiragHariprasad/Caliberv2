# Phase K Independent Audit — Workstream C: Scientific Reproduction & Methodology Audit

**Audit Scope:** Datasets (`C1`), Methodology & Causal Hygiene (`C2`), Independent Benchmark Reproduction (`C3`), Scientific Evidence Assessment (`C4`), and Claims `SCI-001` through `SCI-008`  
**Target Repository State:** `E:\Caliberv2` · branch `pulse-phase-j-rc` · commit `fbc05d3` · **AUDIT-ONLY MODE** (zero edits to tracked source code, tests, docs, or `reports/benchmarks/*.json`)  
**Python Environment:** Python `3.13.12`, `fastf1==3.9.0`, `pytest==9.1.1`, `PYTHONPATH=E:\Caliberv2;E:\Caliberv2\backend;E:\Caliberv2\sia_core_v3`

---

## Executive Summary

All Phase I/J scientific benchmarks and test suites reproduce **deterministically with 0 JSON value diffs** (excluding `generated_at_utc`) against the archived reference outputs in `reports/phase_k_independent_audit/raw/original_*.json`, and all `12/12` scientific unit/regression tests pass in `2.84s`.

At the same time, direct inspection of the data loaders, estimator wrappers, ablation harness, and raw captures uncovered **four material methodological and implementation findings** that must be understood when interpreting the headline results:

1. **Benchmark PI95 Wrapper vs. Live Runtime Estimator (`~94.3%` vs. `~90.4%`):** The `93.91%`–`94.41%` 95% prediction interval (`PI95`) coverage reported for `revised_pulse` in [`baseline_comparison.json`](file:///E:/Caliberv2/reports/benchmarks/baseline_comparison.json) and [`phase_j_generalization.json`](file:///E:/Caliberv2/reports/benchmarks/phase_j_generalization.json) is produced by a benchmark-only conformal/Student-t wrapper in [`evaluate_all_baselines_on_race()`](file:///E:/Caliberv2/backend/pulse/analytics/baseline_comparison.py#L436-L462) (`revised_err_pool` shared across drivers, `0.75` scaling, `8.0s` cap). By contrast, [`RollingCleanAirPaceEstimator.predict_baseline()`](file:///E:/Caliberv2/backend/pulse/analytics/pace_and_tyre.py#L288-L380)—which is used both by the ablation study (`PI95 = 89.94%`, width `2.5523s`) and by live [`VehicleResponseAgent`](file:///E:/Caliberv2/backend/pulse/agents/vehicle_response.py#L185-L191)—achieves **`90.40%` PI95 across all 16 races** (`89.94%` on FastF1-5, `90.55%` on OpenF1-11).
2. **`is_wet` Compound Normalization Bug (`baseline_comparison.py:217` & `generalization_phase_j.py:233`):** Both loaders normalize `compound` via [`normalize_compound()`](file:///E:/Caliberv2/backend/pulse/analytics/pace_and_tyre.py#L44-L61) into `{"S","M","H","I","W","UNKNOWN"}` and then check `comp in {"INTERMEDIATE", "WET"}`, which is always `False`. Across LORO-16, **`448` predicted Intermediate/Wet laps (`192` in `2024_canada`, `194` in `2024_brazil`, `28` in `2023_netherlands`, `23` in `2022_japanese_grand_prix`, `10` in `2022_monaco_grand_prix`, `1` in `2024_great_britain`) where rainfall was `False` were misclassified as `Dry`**. Fixing this classification in-memory shifts `Wet / Rain` LORO-16 from `n=791, MAE=1.1016s, PI95=91.28%` (`SCI-007`) to **`n=1,239, MAE=0.9104s, PI95=93.38% [91.84%, 94.79%]`**.
3. **New Bug Found — `"CHEQUERED FLAG"` Matches `"RED FLAG"` Substring ([`generalization_phase_j.py:93,101`](file:///E:/Caliberv2/backend/pulse/analytics/generalization_phase_j.py#L90-L119)):** Because `"RED FLAG"` is a literal substring of `"CHEQUERED FLAG"`, `_build_neutralised_intervals()` sets `had_red_flag = True` and `had_sc_or_vsc = True` on **all 11 OpenF1 races** (even purely clean green races `2024_great_britain` and `2024_monza`) and opens an unclosed `[chequered_ts, +inf)` neutralised interval that spuriously drops **`180` final-lap finishes** behind the race leader and collapses `by_interruption_regime` into zero `"Clean Green Race"` rows.
4. **Honest Performance Scope (No Universal Superiority):** `revised_pulse` does **not** beat `previous_lap` on point MAE over strict common-support calibrated laps (`0.5239s` vs `0.4868s` across LORO-16 `n=6,154`; `0.5089s` vs `0.4740s` on `"Steady Green"` `n=5,790`), and its paired common-support MAE edge over `existing_fuel_compensated` narrows to `-0.0031s` (CI `[-0.0143, +0.0051]`) in `2024`. Its genuine contribution is **tail-risk control and PI calibration across unaligned/regime-transition windows** (cutting unaligned LORO-16 RMSE `2.3170s -> 1.0300s`, post-restart `<=5`-lap MAE `1.9416s -> 0.7616s`, and abstaining on `50` LORO-5 / `41` External unstable laps where `existing` incurred `18.0788s` / `7.1413s` MAE).

---

## 1. Reproduced Artifacts, Commands & Verification Diffs

To avoid overwriting tracked `reports/benchmarks/*.json` (which `scripts/run_baseline_comparison.py` and `scripts/run_phase_j_generalization.py` write directly), all benchmark functions were invoked from an isolated scratch runner (`reproduce_science.py` in conversation scratch space) writing solely to the owned Phase K paths.

| Artifact | Producer / Command | Result / Diff vs. `raw/original_*.json` |
|---|---|---|
| [`science_baseline_reproduced.json`](file:///E:/Caliberv2/reports/phase_k_independent_audit/benchmarks/science_baseline_reproduced.json) | `run_full_validation_suite("data/fastf1_cache")` (`14.30s`) | **0 diffs** vs. [`original_baseline_comparison.json`](file:///E:/Caliberv2/reports/phase_k_independent_audit/raw/original_baseline_comparison.json) (excluding `generated_at_utc`) |
| [`science_ablation_reproduced.json`](file:///E:/Caliberv2/reports/phase_k_independent_audit/benchmarks/science_ablation_reproduced.json) | `run_full_validation_suite("data/fastf1_cache")` (split `ablation_study` payload) | **0 diffs** vs. [`original_ablation_study.json`](file:///E:/Caliberv2/reports/phase_k_independent_audit/raw/original_ablation_study.json) (excluding `generated_at_utc`) |
| [`science_generalization_reproduced.json`](file:///E:/Caliberv2/reports/phase_k_independent_audit/benchmarks/science_generalization_reproduced.json) | `run_extended_generalization_suite("data/fastf1_cache", "data/openf1_cache", n_boot=2000)` (`73.25s`) | **0 diffs** vs. [`original_phase_j_generalization.json`](file:///E:/Caliberv2/reports/phase_k_independent_audit/raw/original_phase_j_generalization.json) (excluding `generated_at_utc`) |
| [`science_reproduction.log`](file:///E:/Caliberv2/reports/phase_k_independent_audit/logs/science_reproduction.log) | stdout/stderr capture of `reproduce_science.py` | Exit `0` |
| [`science_tests.log`](file:///E:/Caliberv2/reports/phase_k_independent_audit/logs/science_tests.log) | `python -m pytest backend\tests\test_phase3_f1_scientific.py backend\tests\test_baseline_comparison.py backend\tests\test_phase_i_scientific_semantics.py -v --tb=short` | **`12 passed, 0 failed, 0 skipped`** (`1` FastF1 `.enable_cache` FutureWarning) in **`2.84s`** |

> [!NOTE]
> Running FastF1 reads (`fastf1==3.9.0`) updates SQLite journal/cache state inside `data/fastf1_cache/fastf1_http_cache.sqlite` (also noted in `pytest_side_effects.log` #11); no tracked Python source, test, doc, or `reports/benchmarks/*.json` file was modified by Workstream C.

---

## 2. Dataset Audit (`C1`)

### 2.1 `data/f1_corpus/` (10 Directories, `corpus_manifest.json`)

Manifest ID: `calibre-10-race-controversy-corpus-v1` (generated `2026-11-13T18:20:28Z`, [`corpus_manifest.json`](file:///E:/Caliberv2/data/f1_corpus/corpus_manifest.json)). All 10 directories contain `manifest.json`, `session_metadata.json`, `entry_list.json`, `laps.json`, `race_control_log.json`, and `weather.json`. **Only the 6 FastF1 races contain per-lap `lap_time_seconds`; the 4 Jolpica fallback directories contain summary/pitstop rows only (`valid_lap_time_seconds = 0`) and are excluded from pace modeling.**

| Race Dir | Year / Rd | Circuit (`circuit_key`) | Source Origin (`version`) | `data_regime` | Drivers | Raw Rows (`laps.json`) | Valid `lap_time_seconds` | RC Rows | Weather Rows |
|---|---:|---|---|---|---:|---:|---:|---:|---:|
| `2021_great_britain` | 2021 R10 | `silverstone` (`silverstone_2021`) | `F1_FOM_TIMING` (`fastf1 3.9.0`) | `PUBLIC` | 20 | 970 | **949** | 66 | 184 |
| `2021_belgium` | 2021 R12 | `spa` (`spa_2021`) | `F1_FOM_TIMING` (`fastf1 3.9.0`) | `PUBLIC` | 20 | 60 | **58** | 33 | 290 |
| `2021_saudi_arabia` | 2021 R21 | `jeddah` (`jeddah_2021`) | `F1_FOM_TIMING` (`fastf1 3.9.0`) | `PUBLIC` | 20 | 845 | **802** | 98 | 193 |
| `2021_abu_dhabi` | 2021 R22 | `yas_marina` (`yas_marina_2021`) | `F1_FOM_TIMING` (`fastf1 3.9.0`) | `PUBLIC` | 20 | 1,000 | **998** | 74 | 157 |
| `2022_monaco` | 2022 R07 | `monaco` (`monaco_2022`) | `F1_FOM_TIMING` (`fastf1 3.9.0`) | `PUBLIC` | 20 | 1,179 | **1,158** | 168 | 245 |
| `2022_japan` | 2022 R18 | `suzuka` (`suzuka_2022`) | `F1_FOM_TIMING` (`fastf1 3.9.0`) | `PUBLIC` | 20 | 507 | **485** | 41 | 255 |
| `2023_australia` | 2023 R03 | `albert_park` (`albert_park_2023`) | `JOLPICA_F1_ERGAST` (fallback) | `PUBLIC` | 20 | 85 | **0** | 2 | 1 |
| `2023_austria` | 2023 R09 | `red_bull_ring` (`red_bull_ring_2023`) | `JOLPICA_F1_ERGAST` (fallback) | `PUBLIC` | 20 | 83 | **0** | 2 | 1 |
| `2023_las_vegas` | 2023 R21 | `las_vegas` (`las_vegas_2023`) | `JOLPICA_F1_ERGAST` (fallback) | `PUBLIC` | 20 | 51 | **0** | 2 | 1 |
| `2024_united_states` | 2024 R19 | `cota` (`cota_2024`) | `JOLPICA_F1_ERGAST` (fallback) | `PUBLIC` | 20 | 43 | **0** | 2 | 1 |

**Caveat:** `declared_source_origin="F1_FOM_TIMING"` in the 6 FastF1 `session_metadata.json` files reflects FastF1's upstream public archive wrapper rather than a commercial FOM/FIA institutional license; Jolpica fallback directories carry synthetic/summary placeholder `weather.json` (`1` row) and `race_control_log.json` (`2` rows).

---

### 2.2 `data/fastf1_cache/` (6 Races, FastF1 `v3.9.0`, Offline Mode)

Loaded via [`load_fastf1_causal_laps()`](file:///E:/Caliberv2/backend/pulse/analytics/baseline_comparison.py#L119-L265) from `data/fastf1_cache/` (`2021/`, `2022/`, `fastf1_http_cache.sqlite`). Exclusions in the loader occur for `LapTime is NaT` or `lap_sec <= 35.0 or lap_sec >= 300.0` (0 out-of-range in FastF1). Target evaluation windows further require `not neutralised`, `not is_pit`, `lap_number >= 2`, and `clean_air_status == CLEAN_AIR_CONFIRMED`.

| Race (`session_id`) | Split | Drivers | Total Laps | Raw Laps | Excl. `NaT` LapTime | Retained Records | Missing Raw (`Pos` / `TyreLife` / `IsAcc=F`) | Clean Air (`CONF` / `TRAF` / `UNK`) | Pit / Neut / Lap1 | Target Green Clean | Weather (`Rain>0` / Total) | SC/VSC / RF | `is_wet` (Bug / True `I\|W`) |
|---|---|---:|---:|---:|---:|---:|---|---|---:|---:|---|---|---|
| `2021_british_grand_prix` | Calib | 20 | 52 | 970 | 21 | **949** | 1 / 0 / 103 | 470 / 461 / 18 | 64 / 37 / 19 | **469** | 0 / 184 | Yes / Yes | 0 / 0 |
| `2021_saudi_arabian_grand_prix` | Calib | 20 | 50 | 845 | 43 | **802** | 4 / 0 / 315 | 428 / 354 / 20 | 57 / 248 / 20 | **291** | 0 / 193 | Yes / Yes | 0 / 0 |
| `2022_monaco_grand_prix` | Calib | 20 | 64 | 1,179 | 21 | **1,158** | 1 / 161 / 212 | 571 / 587 / 0 | 104 / 93 / 20 | **502** | 107 / 245 | Yes / No | 451 / 397 (`114` rec missed; `27` target) |
| `2021_abu_dhabi_grand_prix` | Holdout | 19¹ | 58 | 1,000 | 2 | **998** | 2 / 0 / 182 | 586 / 393 / 19 | 61 / 125 / 19 | **513** | 0 / 157 | Yes / No | 0 / 0 |
| `2022_japanese_grand_prix` | Holdout | 20 | 29 | 507 | 22 | **485** | 3 / 0 / 104 | 234 / 235 / 16 | 65 / 36 / 18 | **233** | 250 / 255 | Yes / Yes | 436 / 485 (`49` rec missed; `29` target) |
| `2021_belgian_grand_prix` | Edge | 20 | 3 | 60 | 2 | **58** | 0 / 0 / 40 | 13 / 45 / 0 | 38 / 18 / 20 | **13** (`0` pred) | 244 / 290 | Yes / Yes | 58 / 0 (`UNKNOWN` cmpd) |

¹ *Note on 2021 Abu Dhabi:* `19` drivers have laps in `session.laps` (Nikita Mazepin DNS); `LapStartTime`, `Compound`, `Stint` have `0` missing values across all 6 FastF1 races (`2022_monaco` has `35` `"UNKNOWN"` normalized compounds and `161` missing `TyreLife` entries). Note also that `load_fastf1_causal_laps` does **not** filter on `IsAccurate == False`, instead relying on `LapTime` validity + neutralisation + pit + clean-air gates.

---

### 2.3 `data/openf1_cache/` (11 Offline JSON Bundles, `2023–2024`)

Loaded via [`load_openf1_causal_laps()`](file:///E:/Caliberv2/backend/pulse/analytics/generalization_phase_j.py#L122-L278) from `data/openf1_cache/*.json` (schema keys: `drivers`, `laps`, `name`, `pit`, `race_control`, `session_key`, `stints`, `weather`, `year`; `meeting_key` is absent/`null`). Per `METHODOLOGY.md`, `2023 Monaco` was excluded during acquisition because `/pit` was unavailable.

| File (`session_id`) | `session_key` | Drivers | Total Laps | Raw Laps | Excl. (`None` / Range) | Missing `date_start` | Retained | Clean Air (`CONF` / `TRAF` / `UNK`) | Pit / Neut* / Lap1 | Target Green Clean | Weather (`Rain>0`/Tot) | RC Rows | True SC/VSC / RF *(Reported)* | `is_wet` (Bug / True `I\|W`) |
|---|---:|---:|---:|---:|---|---:|---:|---|---:|---:|---:|---|---|---|
| `2023_austria` | 9118 | 20 | 72 | 1,355 | 4 / 0 | 2 | **1,351** | 808 / 543 / 0 | 123 / 121* / 18 | **761** | 3 / 153 | 212 | Yes / **No** *(Yes)* | 0 / 0 |
| `2023_great_britain` | 9126 | 20 | 53 | 974 | 4 / 0 | 0 | **970** | 443 / 527 / 0 | 48 / 141* / 20 | **367** | 0 / 151 | 46 | Yes / **No** *(Yes)* | 0 / 0 |
| `2023_netherlands` | 9149 | 20 | 72 | 1,344 | 4 / 17 | 1 | **1,323** | 624 / 699 / 0 | 171 / 152* / 19 | **551** | 48 / 209 | 78 | Yes / Yes *(Yes)* | 303 / 310 (`160` rec; `57` target) |
| `2023_singapore` | 9165 | 19² | 63 | 1,091 | 8 / 0 | 1 | **1,083** | 454 / 629 / 0 | 50 / 111* / 17 | **397** | 0 / 176 | 76 | Yes / **No** *(Yes)* | 0 / 0 |
| `2023_japan` | 9173 | 20 | 54 | 886 | 7 / 1 | 1 | **878** | 562 / 316 / 0 | 83 / 122* / 19 | **492** | 0 / 158 | 73 | Yes / **No** *(Yes)* | 0 / 0 |
| `2024_saudi_arabia` | 9480 | 20 | 50 | 902 | 2 / 0 | 0 | **900** | 440 / 460 / 0 | 38 / 72* / 20 | **392** | 0 / 146 | 68 | Yes / **No** *(Yes)* | 0 / 0 |
| `2024_monaco` | 9523 | 20 | 78 | 1,237 | 20 / 0 | 0 | **1,217** | 582 / 635 / 0 | 30 / 16* / 0³ | **573** | 0 / 200 | 122 | Yes / Yes *(Yes)* | 0 / 0 |
| `2024_canada` | 9531 | 20 | 70 | 1,272 | 5 / 0 | 0 | **1,267** | 551 / 716 / 0 | 104 / 198* / 20 | **452** | 31 / 113 | 130 | Yes / **No** *(Yes)* | 331 / 827 (`499` rec; `215` target) |
| `2024_great_britain` | 9558 | 20 | 52 | 962 | 3 / 0 | 1 | **959** | 543 / 416 / 0 | 90 / 18* / 18 | **510** | 51 / 147 | 110 | **No** / **No** *(Yes/Yes)* | 407 / 234 (`12` rec; `1` target) |
| `2024_monza` | 9590 | 20 | 53 | 1,009 | 1 / 0 | 0 | **1,008** | 604 / 404 / 0 | 60 / 19* / 20 | **566** | 0 / 133 | 61 | **No** / **No** *(Yes/Yes)* | 0 / 0 |
| `2024_brazil` | 9636 | 20 | 69 | 1,137 | 5 / 16 | 1 | **1,116** | 578 / 538 / 0 | 51 / 161* / 17 | **474** | 117 / 201 | 111 | Yes / Yes *(Yes)* | 311 / 1,116 (`311` rec; `196` target) |

² `2023_singapore` had 19 starters (Stroll DNS after qualifying crash).  
³ `2024_monaco` had 20 Lap-1 rows with `lap_duration == None` (red-flag restart on Lap 1), so all 20 Lap-1 rows were excluded at `lap_duration is None`.  
\* **Neutralised counts inflated by `"CHEQUERED FLAG"` bug:** `18, 17, 17, 12, 15, 18, 16, 15, 18, 19, 15` final-lap rows (total **`180` observations**) were spuriously marked `neutralised=True` across the 11 races (accounting for **all** `18` neutralised rows in `2024_great_britain` and **all** `19` in `2024_monza`). Notice also `CLEAN_AIR_UNKNOWN = 0` across all 11 OpenF1 races because `pos` and `interval_sec` are synthesized from `date_start` crossing order, and the few rows with missing `date_start` were pit/lap-1 laps (`is_pit=True` forces `TRAFFIC_AFFECTED`).

---

### 2.4 `captures/` (13 Directories) & [`backend/pulse/sessions/registry.py`](file:///E:/Caliberv2/backend/pulse/sessions/registry.py)

`SESSION_REGISTRY` defines **12 entries**: 10 replayable sessions + 2 geometry previews (`f1-2026-suzuka-preview`, `f1-unloaded-preview`, `availability_status="NO_SESSION_DATA"`, `data_regime="PREVIEW"`). `captures/` holds **13 directories**: the 10 matching `capture_id`s plus **3 byte-identical legacy/alias directories**:

| Capture Dir (`captures/`) | Registry `session_id` | Regime / Classification | Licence Ref | `envelopes.jsonl` Lines | `sha256` (first 16 hex) | Duplicate Of / Notes |
|---|---|---|---|---:|---|---|
| `f1-2026-monaco-sim` | `f1-2026-monaco-sim` | `SYNTHETIC` / `SYNTHETIC_SIMULATOR` | `PULSE-SYNTHETIC-SIM-INTERNAL` | 72,926 | `8e6699a613dbb401` | 1 Hz sim (`POSITION_UPDATE` 71,960, `LAP_COMPLETED` 889) |
| `pulse-sim-monaco-v1` | *(alias)* | `SYNTHETIC` / `SYNTHETIC_SIMULATOR` | `PULSE-SYNTHETIC-SIM-INTERNAL` | 72,926 | `8e6699a613dbb401` | Exact duplicate of `f1-2026-monaco-sim` |
| `pulse-sim-v1` | *(alias)* | `SYNTHETIC` / `SYNTHETIC_SIMULATOR` | `PULSE-SYNTHETIC-SIM-INTERNAL` | 72,926 | `8e6699a613dbb401` | Exact duplicate of `f1-2026-monaco-sim` |
| `f1-2023-silverstone-race` | `f1-2023-silverstone-race` | `LAB` / `LAB_HYBRID_CAPTURE` | `CC-BY-NC-4.0 / PULSE-LAB` | 72,642 | `d88dd2b68b0f31e2` | Hybrid Jolpica + synthetic pos (`telemetry_status.json` UNAVAILABLE) |
| `pulse-capture-f1-2023-silverstone-race-v1` | *(alias)* | `LAB` / `LAB_HYBRID_CAPTURE` | `CC-BY-NC-4.0 / PULSE-LAB` | 72,642 | `d88dd2b68b0f31e2` | Exact duplicate `envelopes.jsonl` of `f1-2023-silverstone-race` |
| `f1-2026-suzuka-race` | `f1-2026-suzuka-race` | `SYNTHETIC` / `SYNTHETIC_SIMULATOR` | `PULSE-SYNTHETIC-SIM-INTERNAL` | 72,617 | `df58e4811e24edf6` | 1 Hz sim (`POSITION_UPDATE` 71,960, `LAP_COMPLETED` 580) |
| `f1-2021-abu-dhabi` | `f1-2021-abu-dhabi` | `LAB` / `LAB_SYNTHETIC_CAPTURE` | `PULSE-LAB-REPLAY-INTERNAL` | 24,523 | `a94a5e48e6f80deb` | 600s windowed sim (`DRIVER_TELEMETRY` 23,980, `LAP_COMPLETED` 140) |
| `f1-2021-belgium` | `f1-2021-belgium` | `LAB` / `LAB_SYNTHETIC_CAPTURE` | `PULSE-LAB-REPLAY-INTERNAL` | 24,528 | `70d60f111ac815d8` | 600s windowed sim (`DRIVER_TELEMETRY` 23,980, `LAP_COMPLETED` 137) |
| `f1-2021-saudi-arabia` | `f1-2021-saudi-arabia` | `LAB` / `LAB_SYNTHETIC_CAPTURE` | `PULSE-LAB-REPLAY-INTERNAL` | 24,418 | `ee2888b2a22facfd` | 600s windowed sim (`DRIVER_TELEMETRY` 23,980, `LAP_COMPLETED` 109) |
| `f1-2023-australia` | `f1-2023-australia` | `LAB` / `LAB_SYNTHETIC_CAPTURE` | `PULSE-LAB-REPLAY-INTERNAL` | 24,527 | `a733c7e4a74f61f6` | 600s windowed sim (`DRIVER_TELEMETRY` 23,980, `LAP_COMPLETED` 140) |
| `f1-2023-austria` | `f1-2023-austria` | `LAB` / `LAB_SYNTHETIC_CAPTURE` | `PULSE-LAB-REPLAY-INTERNAL` | 24,731 | `de586f64f7fbceea` | 600s windowed sim (`DRIVER_TELEMETRY` 23,980, `LAP_COMPLETED` 197) |
| `f1-2023-las-vegas` | `f1-2023-las-vegas` | `LAB` / `LAB_SYNTHETIC_CAPTURE` | `PULSE-LAB-REPLAY-INTERNAL` | 24,445 | `2d0fda060d93c1e5` | 600s windowed sim (`DRIVER_TELEMETRY` 23,980, `LAP_COMPLETED` 120) |
| `f1-2024-united-states` | `f1-2024-united-states` | `LAB` / `LAB_SYNTHETIC_CAPTURE` | `PULSE-LAB-REPLAY-INTERNAL` | 24,498 | `e933731d43220246` | 600s windowed sim (`DRIVER_TELEMETRY` 23,980, `LAP_COMPLETED` 139) |

**Licensing & Non-Official Feed Audit:**
- **Raw Envelope Claim vs. Runtime Override:** Every line across all `13` `captures/*/envelopes.jsonl` files still stores `"source": {"provider": "FIA_OFFICIAL_TIMING", "adapter": "high_frequency_track_adapter", ...}`, and `session_info.json` stores `"source": "FIA_OFFICIAL_TIMING_AND_TELEMETRY"`. At runtime, [`ReplayController._load_session_envelopes()`](file:///E:/Caliberv2/backend/pulse/replay/controller.py#L146-L167) intercepts `"FIA_OFFICIAL_TIMING"` / `"FIA_OFFICIAL_TIMING_AND_TELEMETRY"` / `"JOLPICA_F1_AND_FIA_OFFICIAL"`, preserves it in `payload["_legacy_source_claim"]`, and rewrites `source.provider` to `"PULSE_SYNTHETIC_SIM"` or `"LAB_COMPOSED_ARCHIVE"` with `meta.licence_reference`.
- **Non-Official Feed Distinction:** No dataset in the repository originates from an authorized live FIA stewards or F1TV/FOM telemetry feed. Scientific evaluations use offline public third-party archives (`FastF1 3.9.0` for `2021–2022`, `OpenF1` REST historical cache for `2023–2024`), and replay captures are synthetic/composed lab artifacts (`LAB` / `SYNTHETIC`). Note also a minor residual discrepancy: `capture_manifest.json` in `f1-2026-monaco-sim` and `f1-2026-suzuka-race` sets `is_synthetic=true` & `data_regime="SYNTHETIC"`, whereas `scripts/generate_all_sessions_telemetry.py` generates the 7 windowed races with 500ms synthetic telemetry tagged `LAB`.

---

## 3. Methodology Audit (`C2`)

Inspection of [`pace_and_tyre.py`](file:///E:/Caliberv2/backend/pulse/analytics/pace_and_tyre.py), [`baseline_comparison.py`](file:///E:/Caliberv2/backend/pulse/analytics/baseline_comparison.py), and [`generalization_phase_j.py`](file:///E:/Caliberv2/backend/pulse/analytics/generalization_phase_j.py) verified the following design invariants and discrepancies:

1. **Splits & Out-of-Sample Isolation:**
   - *Calibration (Development) Split (3 FastF1 races):* `2021 British GP`, `2021 Saudi Arabian GP`, `2022 Monaco GP`. Phase I heuristic thresholds (`fast_restart_recovery` `-6.0s` drop reset, `±4.0s` single-lap outlier gate, `>5.0s` track-evo gate, `8.0s` conformal pool trim, Student-t + `0.75` scaling) were chosen here.
   - *Temporal Holdout (2 FastF1 races):* `2021 Abu Dhabi GP`, `2022 Japanese GP`.
   - *External Generalization (`2023–2024`, 11 OpenF1 races):* Zero parameters tuned on 2023–2024; `circuit_normalized_regression` (`beta_age=-0.07343, beta_prog=1.0, half_w95=3.473`) is fit solely on the 3 calibration races for external evaluation, and refit inside each training fold for LORO-5, LORO-16, and 15-fold chronological Walk-Forward (`train = chrono_full[:idx]`, `test = chrono_full[idx]`).
2. **Strict Causality & Zero Future Leakage:**
   - Within every race, records are sorted in crossing order `(LapNumber, completion_time)` and [`evaluate_all_baselines_on_race()`](file:///E:/Caliberv2/backend/pulse/analytics/baseline_comparison.py#L368-L526) calls `predict_baseline()` strictly before `observe_lap()`.
   - Inter-car intervals use same-lap prior `LapStartTime` / `date_start` timestamps (`t < my_start`), never peeking future laps. Prefix invariance is verified by `test_zero_future_leakage_across_all_6_baselines` and `test_openf1_causal_loader_no_leakage_and_stint_bootstrap`.
   - **Caveat 1 — Reconstructed Intervals & Known `total_laps`:** Neither FastF1 nor OpenF1 stores raw transponder gap-to-car-ahead at every lap crossing, so `interval_sec` is reconstructed from lap-start time gaps on the same lap (approximating start-line gap rather than mid-lap proximity), and `total_laps` is passed from the race max lap count (known post-hoc for shortened races like `2022 Japan` `29` laps or `2021 Belgium` `3` laps rather than scheduled race distance `53`/`44`).
   - **Caveat 2 — Temporal Leakage in `_ablate_shrinkage_on_races` ([`baseline_comparison.py:688-756`](file:///E:/Caliberv2/backend/pulse/analytics/baseline_comparison.py#L688-L756)):** Unlike the 6-model pace evaluator, `_ablate_shrinkage_on_races()` contains dead setup code (`deg` at lines 701–715 is populated and never read) and then populates `d_local` with `o_recs[:12]` across *all* stints of other drivers in the race—including stints finishing at laps `28–64`—while testing earlier stints starting as early as lap `2–17`. Thus the shrinkage ablation (`-0.2079s` on `n=277` laps) uses non-causal session-wide pool information from later stints rather than strictly causal prefix pooling.
3. **Warmup, Restart Reset & Missing Data:**
   - `Lap <= 1`, neutralised laps, and pit-in/pit-out laps never enter target evaluation or clean baseline learning.
   - `fast_restart_recovery=True` triggers an immediate window reset (`stint_laps.clear(); stint_laps.append(...)`) when `lap_sec < cur_med - 6.0`, forcing abstention (`SINGLE_LAP_INIT`) until `>= 2` post-restart clean laps exist, and `_advance_track_evo` skips median field shifts `> 5.0s`.
   - [`resolve_clean_air_status()`](file:///E:/Caliberv2/backend/pulse/analytics/pace_and_tyre.py#L75-L105) separates `CLEAN_AIR_CONFIRMED`, `TRAFFIC_AFFECTED`, and `CLEAN_AIR_UNKNOWN`; `revised_pulse` trains and evaluates strictly on `CLEAN_AIR_CONFIRMED`, whereas `existing_fuel_compensated` trained permissively on `!= TRAFFIC_AFFECTED`.
4. **Unit of Independence & 2,000-Replicate Cluster Bootstrap:**
   - Within-stint lap residuals exhibit strong positive lag-1 autocorrelation (`+0.3997` LORO-5, `+0.3800` LORO-16, `+0.3736` External-11, `+0.3840` Walk-Forward for `revised_pulse`), invalidating i.i.d. standard errors.
   - [`cluster_bootstrap_metrics()`](file:///E:/Caliberv2/backend/pulse/analytics/generalization_phase_j.py#L319-L413) resamples `n_boot = 2000` replicates (seed `42`) with stint `(session_id, driver_number, stint_id)` as the primary cluster (`cluster_by="stint"`), plus a `session`-level check on LORO-5 (`n_clusters = 5`: MAE CI `[0.3774, 0.6970]` vs. stint `[0.4568, 0.5658]`, PI95 CI `[93.42%, 94.51%]`). Note: stratifications (`_stratify`) cap `n_boot = min(n_boot, 1000)`, and session-level bootstrap is not run on LORO-16 or External-11 (where `n_clusters` would be `16` and `11`).
5. **Mandatory Code Findings `(a)`, `(b)`, `(c)` and New Bug `(d)`:**

   - **(a) `is_wet` Compound Normalization Bug ([`baseline_comparison.py:217`](file:///E:/Caliberv2/backend/pulse/analytics/baseline_comparison.py#L217), [`generalization_phase_j.py:233`](file:///E:/Caliberv2/backend/pulse/analytics/generalization_phase_j.py#L233)):**
     - Both loaders normalize `comp = normalize_compound(...)` (`"I"`, `"W"`, etc.) first, then compute `is_wet = bool(cur_rainfall or comp in {"INTERMEDIATE", "WET"})`. Because `comp` is never `"INTERMEDIATE"` or `"WET"`, `is_wet` reduces to `cur_rainfall` alone.
     - **Quantified Impact (LORO-16, in-memory fix `is_wet or comp in {"I", "W"}`):**

     | Bucket / Regime | `revised_pulse` `n` (Clusters) | MAE (`s`) `[95% CI]` | RMSE (`s`) | PI95 `[95% CI]` | Mean Width (`s`) |
     |---|---:|---:|---:|---:|---:|
     | `Wet / Rain` **(Original Buggy)** | `791` (`157`) | `1.1016` `[0.9530, 1.2777]` | `2.1056` | **`91.28%`** `[89.14%, 93.25%]` | `5.4227` |
     | `Wet / Rain` **(Fixed `I`/`W`)** | `1,239` (`184`) | **`0.9104`** `[0.8031, 1.0357]` | **`1.7642`** | **`93.38%`** `[91.84%, 94.79%]` | `5.1775` |
     | `Dry` **(Original Buggy)** | `5,363` (`480`) | `0.4387` `[0.4076, 0.4712]` | `0.7506` | `94.72%` `[94.07%, 95.36%]` | `2.9601` |
     | `Dry` **(Fixed `I`/`W`)** | `4,915` (`413`) | `0.4264` `[0.3957, 0.4580]` | `0.7374` | `94.51%` `[93.86%, 95.16%]` | `2.7975` |

     *Interpretation:* The headline `91.28%` wet under-coverage (`SCI-007`) was exacerbated by omitting `448` damp/drying-track `I`/`W` target laps (`192` Canada, `194` Brazil, `28` Netherlands, `23` Japan, `10` Monaco, `1` Britain) where `rainfall==0`. Even when fixed, wet MAE (`0.9104s`) remains >`2x` dry MAE (`0.4264s`) and PI95 (`93.38%`) stays below nominal `95%`.

   - **(b) Fuel Ablation (`no_fuel_comp` vs. `full_revised` in [`ablation_study.json`](file:///E:/Caliberv2/reports/benchmarks/ablation_study.json)):**
     - `full_revised` (`n=1,560`): `MAE = 0.5094s`, `RMSE = 0.9043s`, `median_ae = 0.2820s`, `PI95 = 89.94%`.
     - `no_fuel_comp` (`n=1,560`): `MAE = 0.5141s` (`+0.0047s`), `RMSE = 0.8968s` (**`-0.0075s` slightly lower RMSE**), `median_ae = 0.3105s` (`+0.0285s`), `PI95 = 90.32%`.
     - **Why the impact is tiny/mixed:** [`RollingCleanAirPaceEstimator`](file:///E:/Caliberv2/backend/pulse/analytics/pace_and_tyre.py#L313-L318) predicts from a 5-lap rolling median (`lag ~2–3 laps`, `~0.12–0.18s` fuel correction), and in uncompensated stints where tyre degradation matches or exceeds fuel burn, subtracting fuel burn slightly over-predicts pace improvement on worn tyres (raising RMSE slightly from `0.8968s` to `0.9043s` while lowering median AE from `0.3105s` to `0.2820s`). Thus, fuel normalization's true value lies in [`FuelCompensatedDegradationModel`](file:///E:/Caliberv2/backend/pulse/analytics/pace_and_tyre.py#L496-L725) (recovering positive tyre wear slopes for pit strategy), **not** 1-step rolling median pace MAE.

   - **(c) Ablation PI95 vs. Main Evaluation PI95 Wrapper (Live Agent Discrepancy):**
     - Point predictions between ablation `full_revised` and LORO-5 `revised_pulse` have **`0 / 2008` differences** (`MAE = 0.5094s`, `RMSE = 0.9043s`, `n = 1,560`).
     - Confidence intervals have **`1,560 / 1,560` differences**:
       - [`_run_ablation_variant_on_race()`](file:///E:/Caliberv2/backend/pulse/analytics/baseline_comparison.py#L650-L665) reads `pred.ci95_low_sec` / `pred.ci95_high_sec` straight from `RollingCleanAirPaceEstimator.predict_baseline()` (`2.6 * sigma` or per-driver `q95` over `maxlen=40`), yielding **`PI95 = 89.94%`** (mean width `2.5523s`) on FastF1-5, **`90.55%`** (`2.5500s`) on OpenF1-11, and **`90.40%`** (`2.5506s`) across all 16 races.
       - [`evaluate_all_baselines_on_race()`](file:///E:/Caliberv2/backend/pulse/analytics/baseline_comparison.py#L436-L451) overrides those intervals with an external wrapper (Student-t `_T_975_BY_DF`, `0.75` sigma factor, race-wide cross-driver `revised_err_pool` `maxlen=60` trimmed `<= 8.0s`, `8.0s` cap), lifting coverage to **`93.91%`** (`3.2772s`) on LORO-5 and **`94.28%`** (`3.2766s`) on LORO-16.
       - **Operational Consequence:** [`VehicleResponseAgent.on_event()`](file:///E:/Caliberv2/backend/pulse/agents/vehicle_response.py#L185-L290) calls `self.pace_estimator.predict_baseline()` directly without the benchmark wrapper. Live UI/API uncertainty bands therefore operate at **`~90.4%` empirical coverage**, not the `94.3%`–`94.4%` coverage reported in benchmark tables.

   - **(d) New Bug — `"CHEQUERED FLAG"` Substring Matching `"RED FLAG"` ([`generalization_phase_j.py:93,101`](file:///E:/Caliberv2/backend/pulse/analytics/generalization_phase_j.py#L90-L119)):**
     - `"RED FLAG" in msg` matches `"CHEQUERED FLAG"` (`CHEQUE[RED FLAG]`). Because `is_deploy` checks `"RED FLAG" in msg` and `active_start is None` at the end of the race, `"CHEQUERED FLAG"` sets `saw_red = True` on all 11 OpenF1 races and appends `[chequered_ts, inf)` to `neut_intervals`, dropping `180` post-leader final laps and mislabeling clean races (`2024_great_britain`, `2024_monza`) as Red-Flag races in `by_interruption_regime`.

---

## 4. Scientific Benchmark Reproduction (`C3`) & Claims `SCI-001`..`SCI-008`

### 4.1 Reproduced Core Benchmark Tables

**Table 1 — Multi-Season Generalization (`science_generalization_reproduced.json`, `n_boot=2000`):**

| Protocol / Split | Model | `n` (`Clusters`) | MAE (`s`) `[95% Stint CI]` | RMSE (`s`) `[95% Stint CI]` | PI95 `[95% Stint CI]` | Mean Width (`s`) | Lag-1 Signed ACF |
|---|---|---:|---:|---:|---:|---:|---:|
| **LORO-5** (`2021–2022`) | `revised_pulse` | 1,560 (154) | **`0.5094`** `[0.4568, 0.5658]` | **`0.9043`** `[0.7647, 1.0507]` | **`93.91%`** `[92.83%, 94.97%]` | 3.2772 | `+0.3997` (1,349 pairs) |
| *LORO-5 (session boot)* | `revised_pulse` | 1,560 (5) | `0.5094` `[0.3774, 0.6970]` | `0.9043` `[0.6419, 1.1826]` | `93.91%` `[93.42%, 94.51%]` | 3.2772 | — |
| *LORO-5* | `existing_fuel_comp` | 1,610 (157) | `1.5057` `[1.2167, 1.8200]` | `5.1145` `[4.1891, 6.0485]` | `92.48%` `[90.96%, 93.96%]` | 17.5433 | `+0.6941` |
| *LORO-5* | `previous_lap` | 1,866 (194) | `0.8046` `[0.6462, 1.0030]` | `3.6967` `[2.2805, 4.9985]` | `93.46%` `[92.17%, 94.62%]` | 13.7789 | `-0.1412` |
| **External `2023–2024`** *(11 races, 0 tuning)* | `revised_pulse` | 4,594 (407) | **`0.5288`** `[0.4855, 0.5740]` | **`1.0694`** `[0.9048, 1.2424]` | **`94.41%`** `[93.69%, 95.12%]` | 3.2765 | `+0.3736` (4,021 pairs) |
| *External `2023–2024`* | `existing_fuel_comp` | 4,635 (409) | `0.6082` `[0.5423, 0.6820]` | `1.6573` `[1.2392, 2.0774]` | `90.72%` `[89.73%, 91.72%]` | 3.2057 | `+0.5942` |
| *External `2023–2024`* | `previous_lap` | 5,302 (449) | `0.5842` `[0.5300, 0.6455]` | `1.5648` `[1.2186, 1.9697]` | `91.87%` `[90.97%, 92.72%]` | 4.1824 | `-0.0303` |
| **Walk-Forward** *(15 folds, unaligned)* | `revised_pulse` | 5,781 (529) | **`0.5327`** `[0.4982, 0.5730]` | **`1.0446`** `[0.9139, 1.1969]` | **`94.34%`** `[93.70%, 94.96%]` | 3.3463 | `+0.3840` (5,036 pairs) |
| *Walk-Forward (unaligned)* | `existing_fuel_comp` | 5,855 (533) | `0.7460` `[0.6642, 0.8399]` | `2.4711` `[1.9951, 2.9679]` | `90.88%` `[89.99%, 91.71%]` | 5.0665 | `+0.6565` |
| *Walk-Forward (unaligned)* | `previous_lap` | 6,732 (604) | `0.6400` `[0.5817, 0.7035]` | `2.0792` `[1.5334, 2.6601]` | `92.22%` `[91.45%, 93.00%]` | 5.9982 | `-0.1206` |
| **LORO-16** *(unaligned)* | `revised_pulse` | 6,154 (561) | **`0.5239`** `[0.4882, 0.5595]` | **`1.0300`** `[0.9033, 1.1661]` | **`94.28%`** `[93.68%, 94.87%]` | 3.2766 | `+0.3800` (5,370 pairs) |
| *LORO-16 Strict 6-Way Common* | `previous_lap` | 6,154 (561) | **`0.4868`** `[0.4507, 0.5249]` | `1.0527` `[0.9109, 1.2002]` | `93.37%` `[92.61%, 94.15%]` | 6.1731 | `-0.1769` |
| *LORO-16 Strict 6-Way Common* | `rolling_5_median` | 6,154 (561) | `0.6434` `[0.5908, 0.6962]` | `1.2659` `[1.1296, 1.4036]` | `90.04%` `[88.97%, 91.07%]` | 2.7881 | `+0.5814` |
| *LORO-16 Strict 6-Way Common* | `rolling_clean_air` | 6,154 (561) | `0.6535` `[0.6022, 0.7046]` | `1.2790` `[1.1436, 1.4162]` | `89.81%` `[88.79%, 90.75%]` | 2.8310 | `+0.6054` |
| *LORO-16 Strict 6-Way Common* | `existing_fuel_comp` | 6,154 (561) | `0.6575` `[0.6033, 0.7147]` | `2.0957` `[1.7877, 2.3945]` | `91.21%` `[90.40%, 92.02%]` | 5.5112 | `+0.1681` |
| *LORO-16 Strict 6-Way Common* | `circuit_regression` | 6,154 (561) | `1.1586` `[1.0218, 1.2946]` | `2.0506` `[1.7842, 2.2939]` | `86.43%` `[84.72%, 88.17%]` | 5.7931 | `+0.8957` |

**Table 2 — Abstention Decomposition, 2024 Narrowing & Regime Slices (`science_generalization_reproduced.json`):**
- **LORO-5 Abstentions (`50` laps predicted by `existing`, abstained by `revised`):** `21` in `2022_monaco`, `17` in `2021_british`, `11` in `2021_saudi_arabia`, `1` in `2022_japanese` (`15` within `<=5` post-restart laps; worst `existing` error = `63.643s` on Verstappen Lap 6 Japan `110.761s` vs `174.404s`!). On those `50` laps, `existing` suffered **`MAE = 18.0788s`**, `RMSE = 21.4002s`, `mean width = 151.9292s`; on the `1,560` common laps, paired `revised - existing` MAE delta = **`-0.4651s`** `[-0.6343, -0.3159]`.
- **External `2023–2024` Abstentions (`41` laps):** `20` in `2023_netherlands`, `11` in `2024_canada`, `4` in `2024_great_britain`, `3` in `2024_brazil`, `2` in `2023_singapore`, `1` in `2024_monaco`. On those `41` laps, `existing` suffered **`MAE = 7.1413s`**, `RMSE = 10.9538s`, `mean width = 38.7888s`; on the `4,594` common laps, paired `revised - existing` delta = **`-0.0211s`** `[-0.0455, -0.0031]` (`0.5288s` vs `0.5499s`), PI95 `+3.66` pp (`90.75% -> 94.41%`).
- **2024 Paired Narrowing (LORO-16 `by_season`):** Paired common-support `revised - existing` MAE delta shrinks monotonically: **`2021`** `-0.5812s [-0.8485, -0.3764]` (`n=1,029`) -> **`2022`** `-0.2401s [-0.3998, -0.0861]` (`n=531`) -> **`2023`** `-0.0426s [-0.0905, -0.0059]` (`n=2,093`) -> **`2024`** **`-0.0031s [-0.0143, +0.0051]`** (`n=2,501`; `revised 0.6719s` vs `existing 0.6750s`, CI crosses `0`!). However, `2024` `revised` still raises PI95 substantially (`93.36%`, width `4.0093s`, vs `existing 88.45%` unaligned / `88.40%` common-support and `previous_lap 91.59%` unaligned) and reduces unaligned RMSE (`1.3507s` vs `existing 1.4020s` and `previous_lap 1.7114s`).
- **Post-Restart vs. Steady Green (`by_post_restart_window`):**
  - `Post-Restart (<=5 laps)`: Unaligned `revised` (`n=364`) `MAE = 0.7616s, RMSE = 2.1290s, PI95 = 94.78%` vs. `previous_lap` (`n=542`) `MAE = 1.9416s, RMSE = 7.4084s, PI95 = 86.90%` and `existing` (`n=386`) `MAE = 2.2101s, RMSE = 7.1585s, PI95 = 90.67%`. On `strict_6way_common_support` (`n=364`), `previous_lap` `MAE = 0.6896s` (`PI95 = 94.23%`) vs. `revised` `0.7616s` (`94.78%`).
  - `Steady Green`: Unaligned `previous_lap` (`n=6,626`) `MAE = 0.5352s, RMSE = 1.1482s, PI95 = 92.73%` vs. `revised` (`n=5,790`) `MAE = 0.5089s, RMSE = 0.9180s, PI95 = 94.25%`. On `strict_6way_common_support` (`n=5,790`), `previous_lap` `MAE = 0.4740s` (`RMSE = 0.9529s, PI95 = 93.32%`) vs. `revised` `0.5089s` (`RMSE = 0.9180s, PI95 = 94.25%`).
- **2021 Belgian Grand Prix Edge Case:** Total `58` retained records across Laps `1–3` (`20` on L1, `20` on L2, `18` on L3; `38` pit laps, `18` neutralised laps, `45` `TRAFFIC_AFFECTED`, `13` `CLEAN_AIR_CONFIRMED`, all `UNKNOWN` compound). Exactly `13` Lap-2 clean-air green-flagged records qualify as `n_target_laps = 13`, and **all 6 models abstain cleanly (`n_predicted = 0`)** because each driver has at most 1 observation before L2/pit/neutralisation, emitting zero fabricated pace or strategy estimates.
- **Ablation (`science_ablation_reproduced.json`):**
  - Pace (`n_target=2,008`): `full_revised` (`n=1,560`, `MAE=0.5094s, RMSE=0.9043s, PI95=89.94%`), `no_clean_air_filter` (`n=1,758`, `MAE=0.5452s, RMSE=1.4542s` [`+60.8%`]), `no_fuel_comp` (`n=1,560`, `MAE=0.5141s, RMSE=0.8968s`), `no_track_evo` (`n=1,560`, `MAE=0.6418s` [`+26.0%`], `RMSE=1.1256s`), `no_compound_effects` (`n=1,742`, `MAE=0.9829s` [`+93.0%`], `RMSE=3.8053s, PI95=86.68%`).
  - Shrinkage (`n=277`): `0.6851s -> 0.4772s` (`delta = -0.2079s`, subject to Section 3 Caveat 2 non-causal cross-stint pooling).
  - SIA + Consequence Fusion Gate (`10` synthetic unit scenarios): `FPR 0.875 (7/8) -> 0.0 (0/8)`, precision `0.2222 -> 1.0`, recall `1.0 -> 1.0` (synthetic test-harness probe, not live race telemetry).

---

### 4.2 Claim-by-Claim Verification (`SCI-001` through `SCI-008`)

| Claim ID | Original Claim | Expected | Actual Reproduced | Verdict | Confidence | Notes / Limitations |
|---|---|---|---|---|---|---|
| **SCI-001** | 17-race evaluation `2021–2024` | 17 races (6 FastF1 + 11 OpenF1) | `total_races_loaded=17` (`6` FastF1 `2021–2022` incl. `2021 Belgium` edge case + `11` OpenF1 `2023–2024`; `16` full races) | **REPRODUCED** | **High** | Offline public caches; `2023 Monaco` excluded due to missing OpenF1 `/pit`; `2024`–`2023` non-official archives |
| **SCI-002** | External `2023–2024`: `n=4594 MAE=0.5288 RMSE=1.0694 PI95=94.41%` | `MAE=0.5288s, RMSE=1.0694s, PI95=94.41%` | `n_predicted=4,594` (`407` clusters), `MAE=0.5288s [0.4855, 0.5740]`, `RMSE=1.0694s [0.9048, 1.2424]`, `PI95=94.41% [93.69%, 95.12%]` | **REPRODUCED** | **High** | Zero-tuning holdout; `PI95` uses benchmark wrapper (raw `predict_baseline()` gets `90.55%` on these `4,594` laps) |
| **SCI-003** | Walk-forward: `n=5781 MAE=0.5327 PI95=94.34%` | `MAE=0.5327s, PI95=94.34%` | `n_predicted=5,781` (`529` clusters across 15 chronological folds), `MAE=0.5327s [0.4982, 0.5730]`, `RMSE=1.0446s`, `PI95=94.34% [93.70%, 94.96%]` | **REPRODUCED** | **High** | Identical numbers on both unaligned `walk_forward_summary` and `walk_forward_common_support`; `2021 Britain` excluded as fold 0 seed |
| **SCI-004** | LORO-5: `n=1560 MAE=0.5094 PI95=93.91%` | `MAE=0.5094s, PI95=93.91%` | `n_predicted=1,560` (`154` stints / `5` sessions), `MAE=0.5094s [0.4568, 0.5658]` (session CI `[0.3774, 0.6970]`), `RMSE=0.9043s`, `PI95=93.91% [92.83%, 94.97%]` | **REPRODUCED** | **High** | Reconciles `baseline_comparison.json` & `phase_j_generalization.json`; raw `predict_baseline()` (ablation `full_revised`) has identical `MAE/RMSE` but `PI95=89.94%` |
| **SCI-005** | 2000-replicate block bootstrap | Stint-clustered bootstrap CIs computed | Inspected `cluster_bootstrap_metrics(..., n_boot=2000, seed=42)` over `(session_id, driver_number, stint_id)` + session check on LORO-5 | **REPRODUCED** | **High** | Appropriate for lag-1 dependence; `_stratify` caps `n_boot` at `1000`, and `session`-level bootstrap not computed on LORO-16 / External-11 |
| **SCI-006** | Lag-1 residual autocorrelation `+0.38` to `+0.40` | ACF within reported range | LORO-5 `+0.3997` (`1,349` pairs), LORO-16 `+0.3800` (`5,370` pairs), External `+0.3736`, Walk-Forward `+0.3840` | **REPRODUCED** | **High** | Confirms non-i.i.d. residual correlation (`|err|` ACF `+0.3436`–`+0.4371`) |
| **SCI-007** | Wet-weather `PI95` under-coverage `91.28%` | `PI95=91.28%` for wet laps | As-coded LORO-16 `by_weather["Wet / Rain"]`: `n=791`, `MAE=1.1016s`, `PI95=91.28% [89.14%, 93.25%]` | **PARTIALLY REPRODUCED** | **High** | Code reproduces `91.28%` verbatim, **but** `is_wet` bug (`comp in {"INTERMEDIATE","WET"}` after `normalize_compound`) drops `448` `I`/`W` laps; true `Wet/Rain` (`n=1,239`) gives `MAE=0.9104s, PI95=93.38% [91.84%, 94.79%]` |
| **SCI-008** | Previous-lap baseline lower point MAE on steady green | `previous_lap MAE=0.4868 vs revised 0.5239` | LORO-16 `strict_6way_common_support` (`n=6,154`): `previous_lap 0.4868s vs revised 0.5239s`; `Steady Green` slice (`n=5,790`): `previous_lap 0.4740s vs revised 0.5089s` | **PARTIALLY REPRODUCED** | **High** | Qualitative claim (naive lag-1 wins point MAE on calibrated common laps) is **confirmed**, **but** quoted pair `0.4868 vs 0.5239` is all LORO-16 6-way common laps (`n=6,154`), not `Steady Green` (`n=5,790`: `0.4740 vs 0.5089`) |

---

## 5. Scientific Evidence Evaluation (`C4`)

| Dimension | Empirical Assessment (Facts Only, No Overclaiming) |
|---|---|
| **Point Prediction** | `revised_pulse` achieves `0.5094–0.5327s` MAE across LORO-5, LORO-16, Walk-Forward, and External `2023–2024` (`18.2%`–`29.3%` lower MAE than unaligned `previous_lap` on LORO-5 / Walk-Forward). **However, on strict common-support calibrated laps (`n=6,154` or Steady Green `n=5,790`), 1-step `previous_lap` achieves lower point MAE (`0.4868s` vs `0.5239s`; `0.4740s` vs `0.5089s`)**, and in `2024` the paired delta vs `existing_fuel_compensated` shrinks to `-0.0031s` (`95%` CI crosses `0`). |
| **Tail Risk & Abstention** | **Strongest advantage of `revised_pulse`:** Across LORO-16 unaligned evaluations, `revised_pulse` cuts RMSE by **`55.5%` vs `previous_lap`** (`2.3170s -> 1.0300s`) and **`65.2%` vs `existing_fuel_compensated`** (`2.9635s -> 1.0300s`), primarily via `fast_restart_recovery` abstaining on `50` LORO-5 / `41` External unstable transition laps (`existing` MAE `18.08s` / `7.14s`) and rejecting `CLEAN_AIR_UNKNOWN` laps (`coverage_fraction` `77.7%–83.0%` of target green clean laps vs `92.9%–95.8%` for `previous_lap`). |
| **PI95 Calibration** | Within the benchmark wrapper, `revised_pulse` maintains tight calibration (`93.91%–94.41%`, width `3.28–3.35s`) vs. `existing` (`90.72%–92.48%`, width `3.21–17.54s`) and `previous_lap` (`91.87%–93.46%`, width `4.18–13.78s`). **However, the live `RollingCleanAirPaceEstimator.predict_baseline()` method itself yields only `89.94%–90.55%` (`90.40%` overall)** because the conformal/Student-t pooling wrapper lives only inside `baseline_comparison.py`. |
| **Regime Robustness & Restart** | Consistent MAE (`~0.36–0.76s`) across dry, street/technical/high-speed, top-4/midfield, and post-restart (`<=5` laps: `0.7616s` vs `1.9416s` unaligned `previous_lap`) regimes, plus clean `0/13` abstention on `2021 Belgium`. **Caveats:** Wet/crossover pace remains ~`2x` harder (`0.9104s` MAE, `93.38%` PI95 once `is_wet` is fixed; `1.1016s` / `91.28%` as-coded), and `by_interruption_regime` in `phase_j_generalization.json` is invalid due to the `"CHEQUERED FLAG"`/`"RED FLAG"` bug. |
| **Evidence Quality** | Main 6-model pace comparison is genuinely causal (`predict` before `observe`), externally tested on 11 unseen `2023–2024` races, and uncertainty-quantified via 2,000-rep stint-clustered bootstrap. Evidence quality is **high for causal point/tail behavior on offline public timing archives**, **medium for live PI calibration** (wrapper/live mismatch), **low/compromised for interruption-regime stratification and shrinkage ablation** (`"CHEQUERED FLAG"` bug & non-causal cross-stint shrinkage pooling), and **synthetic-probe-only** for `sia_gating_and_consequence_fusion` (`10` constructed scenarios). |
