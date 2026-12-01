---
title: Agents and Fusion
tags: [caliber, agents, fusion, analytics]
status: current
related: ["[[05 PULSE Backend]]", "[[08 SIA Engine]]", "[[13 Tests and Validation]]", "[[16 Gaps and Open Questions]]"]
---

# Agents and Fusion

**TL;DR** — Six deterministic agents: 01 Event Control, 02 Track State, 03 Vehicle Response (pace), 04 Tyre Strategy, 05 Consequence Fusion, 06 Integrity. Agents 03/04 use the statistical models in `analytics/pace_and_tyre.py`. Fusion confirms only with empirical calibration and positive integrity/corroboration evidence. Canvas: `Canvas/06 Agents and Fusion.canvas`. Narrative: [06-pulse-agents-and-fusion](../06-pulse-agents-and-fusion.md).

## Files and symbols

| Path | Agent | Key symbols | Emits |
|---|---|---|---|
| `main/backend/pulse/agents/base.py` | base | `BaseAgent.record_input/record_outcome/emit_finding/get_metrics` | — |
| `main/backend/pulse/agents/event_control.py` | 01 | `EventControlAgent.on_event` | `RACE_EVENT_LIFECYCLE`, `DRIVER_EVENT_EXPOSURE`, `DRIVER_RETIREMENT`, `STEWARD_ACTION`, `INCIDENT_TRACK_HAZARD` |
| `main/backend/pulse/agents/track_state.py` | 02 | `TrackStateAgent.on_event` | `WEATHER_STATE`, `WEATHER_TRANSITION`, `TRACK_CONDITION_STATE` |
| `main/backend/pulse/agents/vehicle_response.py` | 03 | `VehicleResponseAgent.on_event`, `_parse_interval`, `_parse_lap_seconds` | `PACE_DEVIATION` |
| `main/backend/pulse/agents/tyre_strategy.py` | 04 | `TyreStrategyAgent.on_event` | `DEGRADATION_ANALYSIS`, `PIT_WINDOW_OPPORTUNITY` |
| `main/backend/pulse/agents/fusion.py` | 05 | `ConsequenceFusionEngine.on_finding`, `_detect_conflicts`, `_has_positive_corroboration`, `_classify_v2_status`, `_publish_superseding_v2`, `_publish_pace_consequence_assessment` | PULSE `Assessment` (`impact-{session}-{driver}-v{n}`) |
| `main/backend/pulse/integrity/agent.py` | 06 | `IntegrityAgent.on_event` | `INTEGRITY_ASSESSMENT` → [[08 SIA Engine]] |
| `main/backend/pulse/analytics/pace_and_tyre.py` | models | `RollingCleanAirPaceEstimator`, `FuelCompensatedDegradationModel`, `PitWindowStrategySimulator`, `resolve_clean_air_status`, `estimate_fuel_burn_rate`, `safe_ols_slope` | — |

## Routing gap

`main.py` sends `driver_laps` (`LAP_COMPLETED`) only to Agents 03 and 06, and `race_events` (VSC/SC/green) to 01, 02, 04, 06 — not 03. Therefore in the running service:

- Agent 04's `LAP_COMPLETED` branch (degradation fit, pit-loss learning, `DEGRADATION_ANALYSIS`) never runs → pit-window findings use priors → fusion keeps them `PROVISIONAL` (`ADVISORY_PRIOR_UNMEASURED`).
- Agent 03's `vsc_active` never becomes true.

Tests and `pulse/testing/orchestrator.py` call agents directly, so this is untested [Code; Inferred effect]. Owner question in [[16 Gaps and Open Questions]].

## Fusion decision table (v2 pit-window)

```mermaid
flowchart TB
    A["PIT_WINDOW_OPPORTUNITY"] --> B{"SIA degraded, void, quarantined or contradiction?"}
    B -- yes --> R["REJECTED"]
    B -- no --> C{"No conflicts and empirical calibration?"}
    C -- yes --> D{"SIA healthy and final, or independent corroboration?"}
    D -- yes --> OK["CONFIRMED"]
    D -- no --> P1["PROVISIONAL - awaiting corroboration"]
    C -- no --> E{"Integrity not final?"}
    E -- yes --> P2["PROVISIONAL - hold verify integrity"]
    E -- no --> P3["PROVISIONAL - traffic risk or prior unmeasured"]
```

*How to read:* follow the questions; only one path reaches CONFIRMED [Code: `_classify_v2_status`].

## Model parameters worth remembering

| Parameter | Value | Where |
|---|---|---|
| Clean-air threshold | interval ≥ 1.8 s | `resolve_clean_air_status` |
| Baseline window | last ≤ 5 clean laps of stint | `predict_baseline` |
| Fast restart reset | lap < median − 6 s | `observe_lap` |
| Track evolution update | ≥ 4 cars, 0.2 s < |Δ| ≤ 5 s, clamp ±1.5 s | `_advance_track_evo` |
| Degradation fit | ≥ 5 inliers (±3.5 s), span ≥ 3 laps, slope clamp [−0.25, 0.5] | `_fit_stint` |
| Pit-loss sample accepted | 10–45 s | `record_pit_lap_observation` |
| Priors | fuel 0.06 s/lap; pit 21.5/11.0/8.5 s; slopes S .055 M .030 H .018 I .060 W .070 | constants |
| Emission cadence (03) | on class change, first, every 15th | `VehicleResponseAgent` |
| Fusion buffer | 25 findings per driver; history 500 | `ConsequenceFusionEngine` |

## Not AI

No ML, no LLM in decisions; `intelligence/groq_client.py` is never called [Code; History].

Related: [[05 PULSE Backend]] · [[13 Tests and Validation]]
