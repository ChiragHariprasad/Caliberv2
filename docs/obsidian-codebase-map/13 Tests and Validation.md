---
title: Tests and Validation
tags: [caliber, tests, benchmarks, validation]
status: current
related: ["[[07 Agents and Fusion]]", "[[08 SIA Engine]]", "[[06 Streaming Kafka and Flink]]", "[[16 Gaps and Open Questions]]"]
---

# Tests and Validation

**TL;DR** — 288 test functions (backend 175, SIA 90, CALIBRE 23) plus Playwright browser scripts and benchmark scripts whose results are committed under `reports/benchmarks/`. Tests were not run for this documentation. Canvas: `Canvas/09 Test and Validation Map.canvas`. Narrative: [12-testing-validation-benchmarks](../12-testing-validation-benchmarks.md).

## Test file → subsystem

| Test file (`main/backend/tests/`) | Functions | Subsystem |
|---|---|---|
| `test_contracts.py` | 4 | [[05 PULSE Backend]] contracts |
| `test_agents.py`, `test_multi_agent_pipeline.py` | 4, 5 | [[07 Agents and Fusion]] |
| `test_fusion.py` | 10 | fusion policy |
| `test_phase3_f1_scientific.py`, `test_phase_i_scientific_semantics.py`, `test_baseline_comparison.py` | 5, 4, 3 | analytics models, evaluation |
| `test_integrity.py`, `test_phase_h_verification.py` | 12, 5 | [[08 SIA Engine]] integration, WAL, sink |
| `test_replay_processing.py`, `test_phase4_2_streaming.py`, `test_phase6_replay_and_api_isolation.py`, `test_phase_i_replay_and_durability.py` | 8, 20, 2, 2 | replay, SSE, isolation |
| `test_phase4_reliability.py`, `test_fault_injection.py` | 8, 2 | duplicates, restarts, Flink checkpoint |
| `test_phase3_contracts_and_integration.py`, `test_phase4_part_a_session_entry.py`, `test_circuits_and_operations.py` | 18, 6, 7 | UI data, sessions, circuits |
| `test_kafka_unit.py`, `test_kafka_integration_t1_t10.py` | 6, 10 | [[06 Streaming Kafka and Flink]] (T1–T10 need the cluster) |
| `test_api.py`, `test_phase_j_security.py`, `test_phase10_audit_regressions.py` | 13, 3, 5 | API, security |
| `test_live_timing_ingestion.py` | 6 | live SignalR |
| `test_simulator.py`, `test_browser_cockpit.py`, `test_acquisition_provenance.py` | 2, 1, 4 | simulator, screenshots, provenance |

| SIA tests (`main/sia_core_v3/tests/`) | Functions |
|---|---|
| `test_core.py` | 59 |
| `test_properties.py` | 14 |
| `test_formal_invariants.py` | 8 |
| `test_sia_durability_and_hardening.py` | 5 |
| `test_phase_j_sia_semantics.py` | 3 |
| `test_sia_domain_independence.py` | 1 |

CALIBRE: `test_agents_and_contracts.py` (9), `test_durable_platform.py` (8), `test_historical_scenarios.py` (6).

## Coverage gaps

- No test drives `main.py` topic→agent routing (→ [[07 Agents and Fusion#Routing gap]]).
- No React component tests; Dockerfile never built in tests.

## Benchmark evidence (files)

| File | Headline |
|---|---|
| `reports/benchmarks/baseline_comparison.json` | LORO: revised MAE 0.509 s, PI95 93.9 % (own subset) |
| `reports/benchmarks/ablation_study.json` | compound effects and track evolution matter most; gating FP 7 → 0 on 10 scenarios |
| `reports/benchmarks/phase_j_generalization.json` | unseen 2023–24 revised MAE 0.529 s, PI95 94.4 %; on identical laps previous-lap MAE 0.486 s |
| `reports/benchmarks/phase_j_kafka_sustained.json` | broker ≤ 83.8k msg/s; full pipeline 9.67 events/s |
| `reports/benchmarks/phase_j_replay_benchmarks.json` | cold seek 14.98 s; WAL recovery 0.75 s |
| `reports/benchmarks/phase_i_*.json`, `reports/benchmarks/kafka/*.json` | earlier runs, partition sweep, tuning matrix |
| `reports/phase_k_independent_audit/` | 47 claims, DEF-01…10, logs |

## Scripts that produce evidence (`main/scripts/`)

`run_baseline_comparison.py`, `run_phase_j_generalization.py`, `run_f1_scientific_eval.py`, `benchmark_*`, `profile_cold_seek.py`, browser: `verify_cockpit_browser.py`, `verify_e2e_streaming_browser.py`, `run_browser_system_validation.py`, `capture_ui_screenshots.py`, `verify_subsecond_smoothness.py`, `verify_suzuka_and_realtime_movement.py`; E2E: `python -m pulse.testing.run_e2e`.

Related: [[16 Gaps and Open Questions]]
