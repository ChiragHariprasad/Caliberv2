# Phase K Independent Audit — Workstream F: Live 13-Step End-to-End Demonstration

**Audit Mode:** Strictly Read-Only / Audit-Only (`AUDIT-ONLY`, zero tracked code/doc/benchmark modifications)  
**Target Baseline:** `E:\Caliberv2` · Branch `pulse-phase-j-rc` · Commit `fbc05d3`  
**Transport & Runtime Stack:** Live 3-Broker Kafka KRaft (`confluentinc/cp-kafka:7.7.0`) + Apache Flink `1.18.1` (`pulse-canonical-normalizer-v3`) + FastAPI/Uvicorn (`127.0.0.1:8000`) + Vite Production Preview (`127.0.0.1:5173`) + Playwright Headless Chromium (`1600x1000`, `1920x1080` layout check)  
**Isolation Posture:** Isolated `PULSE_SIA_WAL_PATH=E:\Caliberv2\reports\phase_k_independent_audit\logs\demo_sia_ledger.sqlite` (deleted prior to launch) + automated post-shutdown removal of stray `data/pulse_verdicts.sqlite*` created by [main.py:251](file:///E:/Caliberv2/backend/pulse/main.py#L251).  
**Primary Artifacts:**
- Walkthrough Script Log: [demo_script.log](logs/demo_script.log)
- Backend Uvicorn Log & Frontend Preview Log: [demo_backend.log](logs/demo_backend.log), [demo_frontend.log](logs/demo_frontend.log)
- Structured Capture JSONs: [demo_walkthrough_results.json](raw/demo_walkthrough_results.json), [demo_network_and_sse.json](raw/demo_network_and_sse.json), [demo_infra_before_after.json](raw/demo_infra_before_after.json), [demo_live_verdicts_before_shutdown.json](raw/demo_live_verdicts_before_shutdown.json)
- Isolated Demo SIA WAL (`27,021,312` bytes): [demo_sia_ledger.sqlite](logs/demo_sia_ledger.sqlite)
- Browser Captures (`25` PNGs): [screenshots/](screenshots/)

---

## 1. Executive Summary & Claim Verdicts (`GEN-007`, `KFK-009`)

Workstream F independently executed a fresh cold-WAL end-to-end startup of the complete PULSE stack in `KAFKA` + `PULSE_FLINK_REQUIRED=true` mode and drove all **13 Phase J demonstration steps** plus post-shutdown `SIAWALStore` process-restart recovery via Playwright Chromium. Earlier Workstream F script attempts exposed two harness bugs (`Replay & Audit` Playwright pointer intercept failing at `1600x1000`, and `verify_wal_restart_recovery` inspecting `.restore_engine()`/`.verdict_hash` instead of `.load_engine()`/`.content_hash`) and led to inspecting the underlying frontend CSS defect; the final clean full-stack run completed all Steps `1–13b` end-to-end cleanly (`exit 0`, zero console errors, zero console warnings, zero HTTP `>=400` responses across `401` REST calls, and `200` captured live SSE events).

| Claim ID | Original Claim | Expected Result | Observed Result (Phase K) | Verdict | Confidence |
|---|---|---|---|---|---|
| **`GEN-007`** | `13`-step browser walkthrough zero errors | All `13` steps pass with `0` console errors, `0` console warnings, `0` HTTP `>=400` | **`0` console errors, `0` warnings, `0` page errors, `0` HTTP `>=400`** (`401` API calls, `200` live SSE events) across all `13` steps + `0.3009s` WAL restart (`0` mismatches). **Caveats:** (1) Real UI CSS layout defect at `1600x1000` occludes `'Replay & Audit'` tab (`94.11 x 29.0 px` overlap under `#circuit-select`), blocking native mouse clicks without DOM `el.click()` fallback or `>=1920px` width; (2) hardcoded `"Live CAN-Bus & Transponder Streams"` / `"strictly never synthetic"` copy persists in `LAB ARCHIVE` modal; (3) `main.py:251` hardcodes `data/pulse_verdicts.sqlite`. | **PARTIALLY_REPRODUCED** | High |
| **`KFK-009`** | Live demonstration `541/541` SHA-256 chains verified (`0` breaks) | `541/541` chains verified, `0` breaks, `72395e...e69cec` hash match on `driver_position@...|10|1` | At Silverstone **Lap 15 (`seek target_lap=15 -> idx=31728`, `currentLap=14`)**, `GET /api/integrity/verify` returns **`541 / 541` (`verified=True`, `0` breaks)**; `As-Of (K_inf)` on `driver_position@...|10|1` returns `rev 11`, **`verdict_hash=72395eb054fd93401b6790ce3d9190319df4dc29e46117cc48533be7aae69cec`** (exact match); subprocess `SIAWALStore.load_engine()` restores **`541 / 541`** with **`0` mismatches**. Reconciles cleanly to `625/625` at midpoint `idx=36321` (`RPL-004`). | **REPRODUCED** *(with seek lap/index mapping noted)* | High |

---

## 2. Clean Startup Procedure & Infrastructure Baseline (`F1`)

1. **Pre-Launch Isolation Check:** Confirmed zero pre-existing `data/pulse_verdicts.sqlite*` files (`Pre-existing data/pulse_verdicts.sqlite*: []`), removed any prior `demo_sia_ledger.sqlite*`, and left pre-existing Kafka/Flink containers healthy (`urp_count=0`, Flink `pulse-canonical-normalizer-v3` `RUNNING`, `36/36` subtasks, `11,732` completed checkpoints, `0` failed, `{}` non-OK backpressure).
2. **Backend Startup (`uvicorn pulse.main:app --host 127.0.0.1 --port 8000`):**
   - Environment: `PULSE_TRANSPORT_MODE=KAFKA`, `PULSE_FLINK_REQUIRED=true`, `PULSE_ENV=development`, `PULSE_REQUIRE_CONTROL_AUTH=false`, `PULSE_SIA_WAL_PATH=E:\Caliberv2\reports\phase_k_independent_audit\logs\demo_sia_ledger.sqlite`.
   - Consumer group `pulse-backend-normalised-consumer-v2` drained pre-existing lag `3 -> 0` in `1.04s` (`1` active member).
   - Ready response: `transport=KAFKA`, `kafka_connected=True`, `flink_status=RUNNING`.
3. **Frontend Startup (`npm run preview -- --port 5173 --host 127.0.0.1`):**
   - Served fresh production build (`60` modules from `dist/`) cleanly; zero runtime startup errors ([demo_frontend.log](logs/demo_frontend.log)).

---

## 3. Step-by-Step Verification Matrix (`Steps 1–13b`)

| Step | Action Executed | Observed Facts (Live Run) | Primary Evidence / Screenshot |
|---:|---|---|---|
| **1** | Inspect Flink Dashboard (`localhost:8081`) & Kafka UI (`localhost:8080`) | Flink `1.18.1` (`Apache Flink Web Dashboard`): `1` TaskManager, `4` slots (`2` free), `pulse-canonical-normalizer-v3` `RUNNING` (`18` vertices / `36/36` tasks, `11,732` ckpts, `0` failed, `66ms` latest, `{}` non-OK backpressure). Kafka UI (`80` topics incl. `__consumer_offsets`/`__transaction_state`, `560` partitions, `3` KRaft brokers, `0` URP). | [step_01_flink_dashboard.png](screenshots/step_01_flink_dashboard.png), [step_01b_kafka_ui.png](screenshots/step_01b_kafka_ui.png), [demo_infra_before_after.json](raw/demo_infra_before_after.json) |
| **2** | Load `localhost:5173/`, switch from default Monaco Sim to Silverstone 2023 (`f1-2023-silverstone-race`) | Header updates from `SYNTHETIC SIM / SIMULATED DATA` to `LAB ARCHIVE / COMMON-CAUSE EXP`; `assumptions_bar` shows `Timing Baseline: Composed Jolpica Archive + Synthetic Telemetry Stream`, `Uncertainty Guard Band: +-0.05m (+-5cm)`. Renders `20` participant cards & `83` SVG track elements. **`[UI-DEFECT]` `#circuit-select` occludes `Replay & Audit` tab by `94.11 x 29.0 px` at `1600x1000`.** | [step_02_silverstone_loaded.png](screenshots/step_02_silverstone_loaded.png) |
| **3** | Set speed `5x`, click `Start` (`Play Replay`), stream `16s` | Advances to `idx=251 / 72642` (`lap=1`, `00:00:14`); EventSource sniffer captures `200` live SSE messages across all `7` event types (`DRIVER_STATE_UPDATED`, `REPLAY_STATUS_UPDATED`, `SESSION_STATE_UPDATED`, `TELEMETRY_UPDATED`, `TRACK_STATE_UPDATED`, `heartbeat`, `snapshot`). | [step_03_05_trackside_streaming_20drivers.png](screenshots/step_03_05_trackside_streaming_20drivers.png), [demo_network_and_sse.json](raw/demo_network_and_sse.json) |
| **4** | Open **Agents & Pipeline** + Diagnostics tab | Shows `REGISTERED AGENTS: 6 Active`, `REASONING BRIDGE: SIA Core v3 / J2 Evaluator Host`, `KAFKA`, `APACHE FLINK`, `344` events ingested (`353` API total), `45` findings (`41` integrity, `2` event-control, `2` track-state), `p95: 29.3ms`, **`0.00%` error rate**. Diagnostics confirms live Kafka + Flink checkpointing (`11,743` ckpts). | [step_04_agents_pipeline_runtime.png](screenshots/step_04_agents_pipeline_runtime.png), [step_04b_agents_pipeline_diagnostics.png](screenshots/step_04b_agents_pipeline_diagnostics.png) |
| **5** | Open **Trackside** `20` drivers & **Telemetry Inspection** modal | Renders `20` participant cards (`P1 #1 Max Verstappen`, speed `192.4 km/h`, compound/age `M 0L`) and `6` telemetry gauge cards (`VEHICLE SPEED 181.7 km/h`, `high_frequency_track_adapter · 120ms freshness`, throttle, brake, gear/RPM, DRS, tyre). **Source Finding:** Modal & shelf hardcode `"Live CAN-Bus & Transponder Streams"` & `"strictly never synthetic"` despite `LAB ARCHIVE` regime. | [step_05b_telemetry_modal.png](screenshots/step_05b_telemetry_modal.png) |
| **6 & 7** | Seek past **VSC (`40100`, L18)** -> **SC (`45000`, L20)**; inspect Tactical Strategy, Pace/Tyre, Evidence Drawer | Banner updates `Green Flag -> VIRTUAL SAFETY CAR DEPLOYED · SPEED REDUCTION ACTIVE -> Safety Car`. Strategy drawer shows `+10.5s VSC DELTA SAVING` -> `+12.8s SC DELTA SAVING` (API Agent 04 `net_time_saving_sec=13.0`, `calibration_status="PRIOR_UNMEASURED"`, `strategy_scope="ADVISORY_LOCAL_PIT_WINDOW_ONLY"`, `is_globally_optimal=False`, `9` explicit `model_limitations`). Agent 03 emits `PACE_DEVIATION` (`TYRE_THERMAL_DEGRADATION`, `CONFIRMED`, `STINT_ROLLING_CALIBRATED`, `source_provenance="LAB_COMPOSED_ARCHIVE"`, e.g., `#21` `+16.18s`). Impact cards & Evidence Drawer (`"Why this?"`) render `REV v2..v12` & `PROVISIONAL`/`REJECTED`/`CONFIRMED` badges cleanly. | [step_06_07_vsc_tactical_and_pace.png](screenshots/step_06_07_vsc_tactical_and_pace.png), [step_06_07_sc_tactical_drawer.png](screenshots/step_06_07_sc_tactical_drawer.png), [step_07b_sc_evidence_drawer.png](screenshots/step_07b_sc_evidence_drawer.png), [step_06_07_sc_trackside.png](screenshots/step_06_07_sc_trackside.png), [step_06_07_impact_cards.png](screenshots/step_06_07_impact_cards.png) |
| **8 & 9** | Run **LAB Scenario Fault Injector** drills + **SIA Logic Lab** (`3` views) | - `monaco_pit_bias`: **`SUSPECT / OPEN`**, `required_k=1`, witnesses `CONSTRAINT_VIOLATION`, `DIAGNOSIS_AMBIGUOUS`, `INSUFFICIENT_CORROBORATION`.<br>- `late_reference_fact`: **`DEGRADED / OPEN`**, `critical_origins=['S:F1_FOM_TIMING', 'S:PITWALL']`, witnesses `COMMON_CAUSE_EXPOSURE`, `LATE_EVIDENCE_ADMITTED`.<br>- `silent_feed_guard`: **`DEGRADED / OPEN`**, witness `CONSTRAINT_UNEVALUABLE`.<br>SIA Logic Lab rendered all `3` tabs (`Envelope`, `Provenance & Entanglement Graph`, `Deterministic SIA Evaluator`). | [step_08_09_lab_fault_monaco_bias.png](screenshots/step_08_09_lab_fault_monaco_bias.png), [step_08_09_lab_fault_silent_feed.png](screenshots/step_08_09_lab_fault_silent_feed.png), [step_09a_sia_logic_lab_envelope.png](screenshots/step_09a_sia_logic_lab_envelope.png), [step_09b_sia_logic_lab_provenance.png](screenshots/step_09b_sia_logic_lab_provenance.png), [step_09c_sia_logic_lab_evaluator.png](screenshots/step_09c_sia_logic_lab_evaluator.png) |
| **10** | Inspect **Integrity Board** (`5` active & `13` spec contracts) + Decision Inspector | Active (`5` contracts): `100` matrix cells (`20 HEALTHY`, `0 SUSPECT`, `40 UNKNOWN`, `40 DEGRADED`); All `13` Spec: `260` cells (`20 HEALTHY`, `0 SUSPECT`, `200 UNKNOWN`, `40 DEGRADED`). API at `idx=36321` reports **`625` verdicts (`599 FINAL`, `940` quarantined)**. Decision Inspector displays `driver_position@...|10|9` (`Rev 9`, `TUPLE_RESOLVED`, `FINAL`, `HEALTHY`, showing `LATE_EVIDENCE_ADMITTED 55.050s` and later atom timeline transition). | [step_10_integrity_board_5_contracts.png](screenshots/step_10_integrity_board_5_contracts.png), [step_10b_integrity_board_13_contracts.png](screenshots/step_10b_integrity_board_13_contracts.png), [step_10c_decision_inspector.png](screenshots/step_10c_decision_inspector.png) |
| **11 & 12** | Verify SHA-256 chains (`Re-verify All Chains`), Pause, Seek `L10` <-> `L15`, Resume | Pre-seek (`idx=321`): `21/21` chains. Cold Seek `L10` (`idx=20346`, `33.204s`): `341/341`. Seek `L15` (`idx=31728`, `24.779s`): **`541 / 541` Verified SHA-256 Chain, `0` Breaks**. Warm Backward `L15 -> L10` (`0.892s`): `341/341`; Warm Forward `L10 -> L15` (`4.437s`): `541/541`; `Play Stream` resumes smoothly (`idx=31728 -> 31744`, `lap=15`) with `0` timeouts/errors. | [step_12_seek_l10.png](screenshots/step_12_seek_l10.png), [step_11_hash_chain_verify.png](screenshots/step_11_hash_chain_verify.png), [step_12_seek_and_resume.png](screenshots/step_12_seek_and_resume.png) |
| **13** | Query **Bitemporal `As-Of (K)`** in UI + `SIAWALStore` process-restart WAL recovery | On `driver_position@f1-2023-silverstone-race|10|1` (`history_len=11`): `As-Of K0` (`14:00:02.550Z`) -> `rev 1, HEALTHY, verdict_hash=7cc4fec4...235feb3`; `As-Of K_inf` (`14:01:22.550Z`) -> `rev 11, HEALTHY`, **`verdict_hash=72395eb054fd93401b6790ce3d9190319df4dc29e46117cc48533be7aae69cec`** (exact match with live API & `VALIDATION_AND_BENCHMARKS.md:147`). After stopping `uvicorn`/`vite`, isolated subprocess `SIAWALStore.load_engine()` restored **`541 / 541` decisions (`0.3009s`), `atoms=2513, facts=261, quarantine=827, sia_assessments=3776`**, **`0 / 541` hash mismatches**. | [step_13_bitemporal_as_of_k0.png](screenshots/step_13_bitemporal_as_of_k0.png), [step_13_bitemporal_as_of_kinf.png](screenshots/step_13_bitemporal_as_of_kinf.png), [demo_sia_ledger.sqlite](logs/demo_sia_ledger.sqlite) |

---

## 4. Critical Verification Questions (Evidence Analysis)

### 4.1 Live Backend State vs. Static Fallback Data

**Verdict: UI renders genuinely dynamic backend REST + SSE state (not static `fallbackSnapshot`).**
1. Switching from Monaco (`f1-2026-monaco-sim`) to Silverstone (`f1-2023-silverstone-race`) triggered `POST /api/sessions/select` (`200`), dynamically updating the banner (`L24/78 -> L1/52`), circuit SVG (`83` elements), provenance badge (`SYNTHETIC SIM -> LAB ARCHIVE`), and agent/chain counters (`0 -> 21 -> 341 -> 541 -> 625 -> 781`).
2. `window.__pulseSseLog` captured **`200` live `/api/stream` events** across all `7` SSE channels (`snapshot`, `heartbeat`, `SESSION_STATE_UPDATED`, `DRIVER_STATE_UPDATED`, `TELEMETRY_UPDATED`, `TRACK_STATE_UPDATED`, `REPLAY_STATUS_UPDATED`), and Chromium logged **`401` API HTTP responses (`100%` `200 OK`)** across `22` unique endpoints ([demo_network_and_sse.json](raw/demo_network_and_sse.json)).
3. No `console` errors (`0`), `console` warnings (`0`), uncaught `pageerror` exceptions (`0`), or HTTP `>=400` responses (`0`) occurred. Backend stderr/stdout ([demo_backend.log](logs/demo_backend.log)) recorded zero `ERROR` or `Traceback` entries.

### 4.2 Chain Count Reconciliation (`541/541` vs `625/625` vs `21/341/781`)

Phase J documents (`VALIDATION_AND_BENCHMARKS.md:76,145`) quote `541/541` in the UI walkthrough and `625/625` in the replay/WAL benchmark. Direct execution reconciles these cleanly as **distinct deterministic cutoffs along the same Silverstone ledger** (not interchangeable numbers from different ledgers):

| Silverstone Replay Position | `currentLap` (Status API) | Decisions / Verified Chains | Ledger Atoms / Facts / Quarantine | Matching Phase J Reference |
|---|---:|---:|---|---|
| Pre-seek Monaco Init | — (`monaco-sim`) | **`0 / 0`** | `0 / 0 / 0` | Fresh startup prior to session switch |
| Live `5x` pre-seek (`idx=321`) | `1` | **`21 / 21`** | — | Dynamic stream growth (`20` drivers + `1` weather/track) |
| `Seek Lap: L10` (`idx=20346`) | `9` | **`341 / 341`** | — | `VALIDATION_AND_BENCHMARKS.md:146` (`341/341`) |
| **`Seek Lap: L15` (`idx=31728`)** | `14` | **`541 / 541`** | `2513` atoms / `261` facts / `827` quarantined (`280` `HEALTHY`, `261` `DEGRADED`) | **`KFK-009` / `GEN-007`: `541 / 541` chains** (`VALIDATION_AND_BENCHMARKS.md:145`) + Demo Step 13b WAL restore |
| **Midpoint `idx=36321` (`50.0%`)** | `17` | **`625 / 625`** | `2873` atoms / `303` facts / `940` quarantined (`599 FINAL`) | **`RPL-001` / `RPL-004`: `625 / 625`** (`phase_j_replay_benchmarks.json`) |
| Safety Car `idx=45000` (`61.9%`) | `20` | **`781 / 781`** | — | Step 6–7 Safety Car drill |

*(Note: Clicking `L10`/`L15` sets `ReplayStatus.currentIndex` to the exact `LAP_COMPLETED` boundary index `20346`/`31728`, where `ReplayStatus.currentLap` still displays `9`/`14` until the next lap's first telemetry packet increments `currentLap` to `10`/`15`.)*

### 4.3 Source Code & UI Defects Discovered

1. **Header Navigation Overlap Defect at `1600x1000` (Moderate UI Bug — [styles.css:77-83,148-158,1773](file:///E:/Caliberv2/frontend/src/styles.css#L148-L158)):**
   - **Observed Behavior:** At standard `1600x1000` desktop resolution ([step_02_silverstone_loaded.png](screenshots/step_02_silverstone_loaded.png)), `.broadcast-banner__center` (`flex: 1 1 240px; min-width: 0; justify-content: center`) houses `#circuit-select` (`.circuit-select-input { max-width: 520px }`, rendered `500 x 31 px` at `x=778.41..1278.41, y=15.30`), which physically **occludes the `'Replay & Audit'` tab button** (`x=746.22..872.52, y=16.30`, overlap **`94.11 x 29.0 px`**) inside `.broadcast-banner__left` (`min-width: 0` without `flex-shrink: 0`). Native pointer clicks to `Replay & Audit` strike `#circuit-select` instead, requiring DOM `el.click()` fallback unless viewport width is enlarged to `>=1920px` (at `1920x1080`, `#circuit-select` shifts to `x=937.77`, `overlap=False`). In addition, when the VSC yellow alert pill renders during caution phases ([step_06_07_vsc_tactical_and_pace.png](screenshots/step_06_07_vsc_tactical_and_pace.png)), the center flex container wraps vertically and overlaps adjacent `.regime-badge` / `#circuit-select` elements at `1600x1000`.
2. **Contradictory Telemetry Source Copy on `LAB ARCHIVE` Sessions (Minor Provenance UX Bug — [ParticipantShelf.tsx:57](file:///E:/Caliberv2/frontend/src/components/trackside/ParticipantShelf.tsx#L57), [DriverTelemetryModal.tsx:134,244](file:///E:/Caliberv2/frontend/src/components/DriverTelemetryModal.tsx#L134-L244)):**
   - While the header/assumptions bar accurately displays `LAB ARCHIVE / Composed Jolpica Archive + Synthetic Telemetry Stream`, [ParticipantShelf.tsx:57](file:///E:/Caliberv2/frontend/src/components/trackside/ParticipantShelf.tsx#L57) unconditionally renders `"Live CAN-Bus & Transponder Streams"`, and [DriverTelemetryModal.tsx:244](file:///E:/Caliberv2/frontend/src/components/DriverTelemetryModal.tsx#L244) unconditionally states `"All telemetry channels are acquired via calibrated timing loops and ECU packets. Missing channels are reported as UNAVAILABLE and are strictly never synthetic."`
3. **Hardcoded `data/pulse_verdicts.sqlite` in `KAFKA` Mode ([main.py:251](file:///E:/Caliberv2/backend/pulse/main.py#L251)):**
   - Setting `PULSE_SIA_WAL_PATH` isolates `SIAWALStore`, **but** `main.py:251` hardcodes `Path("data/pulse_verdicts.sqlite")` for `IdempotentVerdictSink` with no config override. Our harness verified creation and clean post-shutdown removal of those 3 files so zero stray DB files remained in `E:\Caliberv2\data/`.

---

## 5. Post-Walkthrough Cluster State & Cleanliness

| Health Metric | Before Walkthrough (`10:23:30Z`) | After Walkthrough (`10:27:16Z`) | Status |
|---|---|---|---|
| **Flink `pulse-canonical-normalizer-v3`** | `RUNNING` (`36/36` subtasks) | `RUNNING` (`36/36` subtasks) | **Healthy** |
| **Flink Checkpoints** | `11,732` (`0` failed, `66ms`) | `11,777` (`+45`, **`0` failed**, `60ms`) | **Healthy** |
| **Flink Non-OK Backpressure Vertices** | `{}` (`0` vertices) | `{}` (`0` vertices) | **Healthy** |
| **Kafka Under-Replicated Partitions** | `0` (`URP = 0`) | `0` (`URP = 0`) | **Healthy** |
| **KRaft Quorum** | `LeaderId=1`, `Voters=[1,2,3]`, `MaxFollowerLag=0` | `LeaderId=1`, `Voters=[1,2,3]`, `MaxFollowerLag=0` | **Healthy** |
| **Consumer Group (`pulse-backend-normalised-consumer-v2`)** | `3` idle lag (`-> 0` at connect) | `1` lag (`35` partitions) | **Normal** *(consumer shutdown offset lag)* |
| **Clean Workspace Cleanup (`E:\Caliberv2\data\`)** | No `pulse_verdicts.sqlite*` | No `pulse_verdicts.sqlite*` (`3` stray files removed cleanly) | **Clean** |
