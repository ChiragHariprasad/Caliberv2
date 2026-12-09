# 06 — PULSE Agents, Analytics Models and Consequence Fusion

> **Terms.** A *finding* is one agent's conclusion about one event (e.g. "car 16 lost 0.6 s to traffic"). An *assessment* is the fusion agent's combined, versioned conclusion about a driver's competitive situation. *Interpretation* labels say whether information was **OBSERVED** (measured), **DERIVED** (calculated deterministically from observations), **INFERRED** (reasoned with assumptions) or **PREDICTED** (about the future). *Status* labels (`FindingStatus`) say how far a conclusion is supported: `OBSERVED`, `PROVISIONAL`, `CONFIRMED`, `REJECTED`, `SUPERSEDED`, `UNRESOLVED`, `WITHDRAWN` [Code: `main/backend/pulse/contracts.py`].

---

## 1. What the agents are (and are not)

The six "agents" are **deterministic Python classes** that react to events; they are not autonomous AI agents and contain no machine-learning or language models [Code: `main/backend/pulse/agents/`, `integrity/agent.py`]. Each derives from `BaseAgent`, which provides an output topic, a bus, transparency metrics (inputs, eligible inputs, findings emitted, no-finding / insufficient-data / failure counts, p50/p95 latency over the last 256 samples) and `emit_finding`, which publishes the finding and records it in the store [Code: `agents/base.py`].

| ID | Class | Model version | Output topic | Hears (normalised topics) |
|---|---|---|---|---|
| 01 | `EventControlAgent` — "Race Event & Control Intelligence" | 1.0.0 | `pulse.agent.event_context.findings.v1` | race_events |
| 02 | `TrackStateAgent` — "Track-State Intelligence" | 1.0.0 | `pulse.agent.track_state.findings.v1` | race_events, track_segments |
| 03 | `VehicleResponseAgent` — "Vehicle-Response Intelligence" | 2.0.0 | `pulse.agent.vehicle_response.findings.v1` | driver_laps, driver_state |
| 04 | `TyreStrategyAgent` — "Tyre Strategy & Degradation" | 2.0.0 | `pulse.agent.tyre_strategy.findings.v1` | race_events, driver_state, tyre_stints |
| 05 | `ConsequenceFusionEngine` — "Race Consequence & Forecast Intelligence" | 3.0.0 | `pulse.intelligence.driver_impact.v1` | all agent findings |
| 06 | `IntegrityAgent` — "SIA Integrity Engine" | 3.0.0 | `pulse.agent.integrity.findings.v1` | all five normalised topics |

[Code: class constructors; `main.py` subscriptions]

```mermaid
flowchart LR
    RE["race_events"] --> A1["01 Event Control"]
    RE --> A2["02 Track State"]
    RE --> A4["04 Tyre Strategy"]
    TS["track_segments"] --> A2
    DL["driver_laps"] --> A3["03 Vehicle Response"]
    DS["driver_state"] --> A3
    DS --> A4
    TY["tyre_stints"] --> A4
    RE --> A6["06 Integrity"]
    DL --> A6
    DS --> A6
    TS --> A6
    TY --> A6
    A1 --> F["05 Fusion"]
    A2 --> F
    A3 --> F
    A4 --> F
    A6 --> F
    F --> ST["StateStore and UI"]
```

*Figure 1 — Agent topology as wired in `main.py`.* **How to read it:** left nodes are normalised topics, middle nodes are agents, arrows are subscriptions. Note what is **absent**: `driver_laps → 04` and `race_events → 03`. Section 7 explains why this matters.

---

## 2. Agent 01 — Event Control

**Purpose.** Track race-control lifecycles (green flag, VSC, SC, yellow, red, chequered) and which drivers are exposed to them [Code: `agents/event_control.py`].

**How it works.** A pure mapping from event types to findings; no numeric model.

| Input event | Finding type | Interpretation / status |
|---|---|---|
| `SESSION_STARTED` | `RACE_EVENT_LIFECYCLE` (GREEN_FLAG, ACTIVE) | OBSERVED / CONFIRMED |
| `VSC_DEPLOYED` | lifecycle (VSC, ACTIVE) + one `DRIVER_EVENT_EXPOSURE` per affected driver | lifecycle OBSERVED/CONFIRMED; exposure DERIVED/PROVISIONAL |
| `VSC_ENDING`, `VSC_ENDED`, `SAFETY_CAR_*`, `RED_FLAG`, `YELLOW_FLAG`, green variants, `SESSION_CHEQUERED` | `RACE_EVENT_LIFECYCLE` | OBSERVED / CONFIRMED |
| `DRIVER_RETIRED` | `DRIVER_RETIREMENT` | OBSERVED / CONFIRMED |
| `STEWARD_DECISION`, `PENALTY` | `STEWARD_ACTION` | OBSERVED / CONFIRMED |
| `RACE_CONTROL_MESSAGE` / `NOTICE` | keyword-classified lifecycle, retirement, steward action, `INCIDENT_TRACK_HAZARD`, or neutralisation | OBSERVED / CONFIRMED |

Exposure levels: the event's subject driver (or the first listed affected driver) is `CRITICAL_OPPORTUNITY` with pit window `OPEN`; others `HIGH_TRAFFIC_RISK` / `EVALUATE`, unless the event payload provides `driver_exposures` [Code]. These are rule-of-thumb labels, not computed probabilities.

---

## 3. Agent 02 — Track State

**Purpose.** Sector and weather conditions, explicitly *without* inferring grip from lap times (docstring) [Code: `agents/track_state.py`].

- `WEATHER_OBSERVATION` → `WEATHER_STATE`, or `WEATHER_TRANSITION` if rain risk changes by more than 15 percentage points or track temperature by more than 2 °C; surface-water risk `ELEVATED` above 50 % rain risk. Needs air or track temperature, else `INSUFFICIENT_DATA`.
- `TRACK_STATUS_UPDATE` / `SEGMENT_STATUS_UPDATE` → `TRACK_CONDITION_STATE` with surface state from keywords (wet/damp/rain/inter → `WET_OR_DAMP`; dry/clear/green → `DRY`).
- `VSC_DEPLOYED`, `VSC_ENDED`, `SESSION_STARTED` → `TRACK_CONDITION_STATE` that marks a sector (default "sector-2" when the event has no segment) `VSC_CONTROLLED` or `CLEAR`.

---

## 4. Agent 03 — Vehicle Response (pace)

**Purpose.** Decide whether a lap was normal, slow because of traffic, slow because of tyre wear, or an outlier — against a *causal* baseline (one computed only from earlier laps) [Code: `agents/vehicle_response.py`].

**Step by step for one `LAP_COMPLETED`:**

1. Parse interval to the car ahead ("+1.2s" → 1.2; "1 LAP" → none), tyre age, lap time.
2. Resolve clean-air status: pit lap → traffic; interval ≥ 1.8 s → clean; interval < 1.8 s → traffic; leader → clean; otherwise **unknown** [Code: `analytics/pace_and_tyre.py::resolve_clean_air_status`].
3. Ask the `RollingCleanAirPaceEstimator` for a baseline **before** looking at this lap.
4. Pace delta = lap time − baseline; z-score = delta / max(uncertainty, 0.25 s); slow outlier if delta > max(0.35 s, 1.5 × uncertainty).
5. Classify: `DIRTY_AIR_IMPEDED` (in traffic and > 0.2 s slow, INFERRED) → `TYRE_THERMAL_DEGRADATION` (slow outlier, not neutralised, tyre age ≥ 10 or calibrated slope > 0.03 s/lap, DERIVED) → `PACE_OUTLIER_SLOW` (DERIVED) → `BASELINE_INITIALIZING` → `NOMINAL_PACING` (OBSERVED).
6. Feed the lap into both the pace estimator and the degradation model.
7. Emit `PACE_DEVIATION` only when the classification changes, on the first event, or every 15th event per driver. Status `CONFIRMED` requires a calibrated baseline with ≥ 5 samples and known clean-air status.

---

## 5. Agent 04 — Tyre Strategy

**Purpose.** Learn tyre degradation and pit-lane time loss from the race itself and advise on the pit window when a neutralisation starts [Code: `agents/tyre_strategy.py`].

| Input | Action |
|---|---|
| `PIT_ENTRY` | mark current stint "in pit" |
| `PIT_EXIT`, `TYRE_FITTED` | open a new stint with the new compound |
| `LAP_COMPLETED` | update field state (position, gap, interval); learn pit loss from pit-in/pit-out laps; update pace and degradation models; emit `DEGRADATION_ANALYSIS` (DERIVED, CONFIRMED) when the stint has ≥ 5 usable laps, every 5 further laps, if the estimate is driver-calibrated |
| `VSC_DEPLOYED`, `SAFETY_CAR_DEPLOYED` | for the subject driver, else up to 6 affected drivers, else the first 4 known drivers: evaluate the pit window and emit `PIT_WINDOW_OPPORTUNITY` — CONFIRMED/PREDICTED only if degradation **and** pit loss are empirically calibrated, otherwise PROVISIONAL/INFERRED |

The pit-window finding includes `net_time_saving_sec`, three scenarios (optimistic +1.5σ, expected, conservative −1.5σ), projected re-entry position, `strategy_scope = ADVISORY_LOCAL_PIT_WINDOW_ONLY`, `is_globally_optimal = False`, and an explicit list of model limitations [Code: `analytics/pace_and_tyre.py::evaluate_pit_window`].

---

## 6. The analytics models behind Agents 03 and 04

All models live in `main/backend/pulse/analytics/pace_and_tyre.py` [Code].

### 6.1 Priors (explicitly labelled `PRIOR_UNMEASURED` when used)

| Quantity | Prior |
|---|---|
| Fuel effect | 100 kg usable fuel × 0.035 s/kg spread over race distance, clamped 0.045–0.095 s/lap (0.060 s/lap if race length unknown) |
| Pit loss (green / VSC / SC) | 21.5 s / 11.0 s / 8.5 s, ±3.0 s |
| Degradation slope (S / M / H / I / W) | 0.055 / 0.030 / 0.018 / 0.060 / 0.070 s per lap, SE 0.060 |

### 6.2 `RollingCleanAirPaceEstimator`

- **Prediction (causal):** median of the last ≤ 5 clean-air laps of the *current stint*, each adjusted for fuel burn (later laps are faster as fuel burns) and for cumulative *track evolution* (a field-wide shift: median lap-to-lap change across ≥ 4 cars when 0.2 s < |shift| ≤ 5 s). Uncertainty from the median absolute deviation (×1.4826, floor 0.25 s); 95 % half-width = max(95th percentile of past absolute errors, 2.2σ) once 15 errors exist, otherwise 2.6σ·√(1+1/n). Fallbacks: single-lap initialisation (±1.5 s), session compound pool, or `INITIALIZING` (no baseline).
- **Learning:** only confirmed clean-air, green-flag laps after lap 1, between 35 s and 300 s. A lap more than 6 s faster than the window median (e.g. first flying lap after a standing restart) resets the window — the "fast restart recovery" fix for an earlier bug where a 160 s restart lap was averaged with 93 s laps [Code; Doc: PULSE-ADR-013].

### 6.3 `FuelCompensatedDegradationModel`

Per stint: discard laps more than 3.5 s from the stint median; require ≥ 5 laps spanning ≥ 3 laps of tyre age; regress fuel-corrected lap time on tyre age (ordinary least squares), clamp the slope to [−0.25, 0.50] s/lap. Combine with the compound prior and other drivers' stints of the same compound by **inverse-variance weighting** (a shrinkage estimate). Labels: `DRIVER_STINT_CALIBRATED`, `SESSION_POOL_CALIBRATED`, `INSUFFICIENT_SAMPLES`, `PRIOR_UNMEASURED`.

### 6.4 `PitWindowStrategySimulator`

Learns pit loss = (in-lap − baseline) + (out-lap − baseline) when between 10 and 45 s; projects re-entry by counting cars whose gap to the leader is smaller than the driver's gap plus pit loss (needs ≥ 2 known gaps); net saving = (green loss − neutralised loss) + a small tyre-age advantage; total uncertainty combines pit-loss uncertainty and slope uncertainty over the horizon.

---

## 7. A wiring gap that limits what runs in the live service

> **Superseded on 2026-12-10** ([20](20-merge-reconciliation.md) §2.3). Agents 03 and 04 now share one `PaceTyreModel` (`pulse/analytics/pace_tyre_model.py`) that observes each lap once, and routing lives in `pulse/routing.py`; both agents receive laps and neutralisation events. Fusion counts corroboration by model lineage, so A3 and A4 no longer corroborate each other. This section and §10 describe the earlier state.

Reading `main.py` (normalised-topic handlers) shows [Code: `main/backend/pulse/main.py` lines 125–171]:

1. `LAP_COMPLETED` is routed to `pulse.norm.driver_laps.v1` by both the Python normaliser and the Flink job, and that handler calls **Agents 03 and 06 only**. Agent 04's whole `LAP_COMPLETED` branch — degradation regression, pit-loss learning, field-gap state, `DEGRADATION_ANALYSIS` — therefore never executes in the running service.
2. VSC/SC/green-flag events arrive on `pulse.norm.race_events.v1`, whose handler calls Agents 01, 02, 04 and 06 — **not Agent 03**. Agent 03's neutralisation flag (`vsc_active`) never becomes true in the running service, so laps under VSC are not excluded from its learning.

**Effect [Inferred from code, not observed by running]:** pit-window advisories in the live service use the generic priors (`PRIOR_UNMEASURED`), so fusion classifies them `PROVISIONAL` with recommendation `ADVISORY_PRIOR_UNMEASURED`; they cannot reach `CONFIRMED`.

**Why tests did not catch it:** unit tests, the live-ingestion test and the end-to-end verifier call agents directly with their own routing (the verifier explicitly sends `LAP_COMPLETED` to Agent 04 using the `driver_laps` topic name) [Code: `pulse/testing/orchestrator.py::_stage_verify_agent_4_historical`, `tests/test_live_timing_ingestion.py`]. The `driver_laps` routing has been unchanged since the first commit [History: `git show 8404aee:backend/pulse/main.py`]; the agents were rewritten to depend on laps later (`0017377`). Whether this was intended is an **owner question**.

---

## 8. Agent 05 — Consequence Fusion

### 8.1 State

Per `(session, driver)` a bounded buffer of the last 25 findings; the latest integrity alert per `(session, driver)` or `(session, −1)` for session-wide alerts (later alerts overwrite earlier ones, across contracts — Phase K DEF-03); latest and historical assessments (≤ 500) [Code: `agents/fusion.py`].

### 8.2 Assessment lifecycle

```mermaid
stateDiagram-v2
    [*] --> V1_PROVISIONAL: DRIVER_EVENT_EXPOSURE or first PIT_WINDOW finding
    V1_PROVISIONAL --> V2: PIT_WINDOW_OPPORTUNITY
    V2 --> CONFIRMED: no conflicts, empirical calibration, SIA healthy and final or independent corroboration
    V2 --> PROVISIONAL: otherwise
    V2 --> REJECTED: SIA degraded, void or quarantined, or contradiction
    V1_PROVISIONAL --> SUPERSEDED: when v2 is emitted
    CONFIRMED --> [*]
    PROVISIONAL --> [*]
    REJECTED --> [*]
```

*Figure 2 — Pit-window assessment versions.* **How to read it:** a neutralisation first produces a provisional version 1 (`impact-{session}-{driver}-v1`); the strategy finding produces version 2, which supersedes version 1 and receives one of three statuses. If the strategy finding arrives *before* the exposure finding, fusion reconstructs version 1 retroactively so the supersession link is still valid [Code: `on_finding`].

### 8.3 Conflict detection

`_detect_conflicts` produces reason codes: `SIA_INTEGRITY_<STATE>`, `SIA_EVIDENCE_NOT_FINALIZED`, `CONTRADICTING_EVIDENCE_REJECTED`, `CONFLICTING_DOMAIN_EVIDENCE` (e.g. the same lap seen as both clean and in traffic), `MISSING_TELEMETRY_COVERAGE`, `TRAFFIC_REENTRY_VS_PIT_WINDOW_CONFLICT` (a recent traffic finding contradicts a pit opportunity), `PACE_BASELINE_INITIALIZING`, `INSUFFICIENT_SAMPLE_SIZE` (< 5), `UNCALIBRATED_PRIOR_BASELINE`, `UPSTREAM_PROVISIONAL_EVIDENCE`, `CLEAN_AIR_UNKNOWN_MISSING_INTERVAL` [Code].

### 8.4 Classification policy (version 2)

| Condition (evaluated in order) | Status | Recommendation |
|---|---|---|
| SIA `DEGRADED`/`VOID`/`QUARANTINED` or contradicting evidence | `REJECTED` | `REJECTED_INTEGRITY_BREACH` |
| No conflicts **and** empirical calibration **and** (SIA healthy & final **or** independent corroboration) | `CONFIRMED` | `PIT_WINDOW_FAVOURABLE` |
| Integrity not healthy/final | `PROVISIONAL` | `HOLD_VERIFY_INTEGRITY` |
| Traffic or domain conflict | `PROVISIONAL` | `EVALUATE_WITH_TRAFFIC_RISK` |
| Prior (uncalibrated) | `PROVISIONAL` | `ADVISORY_PRIOR_UNMEASURED` |
| Otherwise | `PROVISIONAL` | `AWAITING_CORROBORATION` |

"Independent corroboration" means a calibrated pace finding with ≥ 2 samples in the buffer, or findings from ≥ 2 different agents in `CONFIRMED`/`OBSERVED` state [Code: `_has_positive_corroboration`]. **A missing integrity alert never grants confirmation** (fix `a130ef7`) [History].

### 8.5 Pace consequence assessments

Each `PACE_DEVIATION` produces a new version for that driver: `REJECTED` on integrity breach; `OBSERVED` if the finding is observed, conflict-free and clean-air status known; `CONFIRMED` if conflict-free, calibrated and SIA healthy & final; otherwise `PROVISIONAL` [Code: `_publish_pace_consequence_assessment`].

### 8.6 What the "forecast" is

The `Forecast` object has a fixed horizon of 2 laps; its position-change range is a **fixed rule** — (0, 1) for provisional v1, (0, 0) for v2, (−1, 0) when in traffic — and the gap range is saving ± uncertainty. It is not a statistical forecast of positions [Code]. Older documents' "1–3 lap forecasting" should be read in this light.

---

## 9. Agent 06 — Integrity

Covered in [07-sia-integrity-engine.md](07-sia-integrity-engine.md) §8. In brief: it translates events into SIA evidence, evaluates the five runtime contracts, and emits `INTEGRITY_ASSESSMENT` findings whose `integrity_state` and `finality_status` fusion uses as above.

---

## 10. Design decisions, evidence, limitations

- Decisions: [04](04-decision-log.md) D09–D12, D24.
- Tests: `test_agents.py`, `test_multi_agent_pipeline.py`, `test_fusion.py` (10 functions), `test_phase3_f1_scientific.py`, `test_phase_i_scientific_semantics.py`, `test_baseline_comparison.py`.
- Benchmarks: [12](12-testing-validation-benchmarks.md) §5.
- Limitations: routing gap (§7); conformal interval wrapper exists only in the evaluation harness (DEF-07); integrity alerts collapsed to one per driver; forecasts are rules; agents share one process; the Groq LLM client is never invoked.
