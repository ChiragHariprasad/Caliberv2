# Phase K — Complete Evidence & Artifact Index

**Audit:** Phase K Independent Reproduction Audit (`E:\Caliberv2` · branch `pulse-phase-j-rc` · commit `fbc05d3`)  
**Status:** COMPLETE (`47/47` claims adjudicated; `0` tracked source/test/doc/benchmark modifications)

---

## 1. Primary Audit Reports (`reports/phase_k_independent_audit/`)

| Artifact | Scope & Purpose | Link |
|---|---|---|
| Executive Summary & 10-Q Final Verdict | Final determination (`PHASE K ACCEPTED WITH LIMITATIONS`), Q1–Q10 answers, Defect Register (`DEF-01..DEF-10`), Phase K.1/L roadmap | [AUDIT_EXECUTIVE_SUMMARY.md](AUDIT_EXECUTIVE_SUMMARY.md) |
| Release Identity & Environment Baseline | Git SHA `fbc05d3`, OS/CPU/RAM/Python/Node/Docker/Kafka/Flink/Java versions, redacted `.env` keys, lockfiles, pytest side-effects (`14` files), per-workstream classification | [RELEASE_AND_ENVIRONMENT.md](RELEASE_AND_ENVIRONMENT.md) |
| Workstream A — Kafka & Flink | KRaft cluster, `RF=3/MIN_ISR=2` + `RF=1` uncatalogued topic finding, Flink `1.18.1` `upsert-kafka` trace, `T1–T10`, Tier 1/2 throughput, `RPL-005` | [KAFKA_FLINK_REPRODUCTION.md](KAFKA_FLINK_REPRODUCTION.md) |
| Workstream B — SIA Core v3 | `276` SIA + `23` backend tests, B1–B5 controlled experiments, `ScopeClass` `NameError` & scope-bypass quarantine defect, Pattern P3, scalar-only fusion gap | [SIA_REPRODUCTION.md](SIA_REPRODUCTION.md) |
| Workstream C — Scientific Evaluation | `17`-race corpus & OpenF1/FastF1 provenance audit, strict causal reproduction (`0` JSON diffs), PI95 wrapper vs live `90.40%`, `is_wet` `"I"/"W"` & `"CHEQUERED FLAG"` bugs | [SCIENTIFIC_REPRODUCTION.md](SCIENTIFIC_REPRODUCTION.md) |
| Workstream D — Replay & Performance | Cold `seek(36321)` 7-boundary decomposition (`20.9037s`, `90.55%` SIA+WAL), `cProfile`, warm seeks `<1.5s`, `625/625` WAL restart recovery | [REPLAY_AND_PERFORMANCE.md](REPLAY_AND_PERFORMANCE.md) |
| Workstream E — Security Review | `SEC-001..SEC-007` fail-closed config, all `10` distinct POST routes (`401`/`200`), CORS allowlist, `64`-listener SSE cap (`429`), runtime `503`, ACL/PLAINTEXT posture | [SECURITY_REVIEW.md](SECURITY_REVIEW.md) |
| Workstream F — End-to-End Demo | Live Kafka+Flink+React+Chromium `13`-step walkthrough (`0` console/HTTP errors, `200` SSE events, `541/541` L15 chains & WAL restart, `#circuit-select` `1600x1000` overlap defect) | [END_TO_END_DEMONSTRATION.md](END_TO_END_DEMONSTRATION.md) |
| Workstream G — Research & Patentability | 8-domain prior art matrix, 6-point novelty analysis (`N1–N7`), Indian § 3(k)/2025 CRI & USPTO §§ 101/103 review, `RES-001..003`, Phase L hardware & paper plan | [RESEARCH_CONTRIBUTION_REVIEW.md](RESEARCH_CONTRIBUTION_REVIEW.md) |
| Claim Register (`47` Claims) | Machine-readable register (`GEN`, `SCI`, `RPL`, `KFK`, `SEC`, `SIA`, `RES`) with verdicts, confidence, commands, and artifacts | [CLAIM_REGISTER.csv](CLAIM_REGISTER.csv) |
| Reproduction Commands Reference | Shell command reference for baseline, Docker/Kafka, SIA, science, replay, security, and E2E stack | [REPRODUCTION_COMMANDS.md](REPRODUCTION_COMMANDS.md) |
| Artifact Index | This directory index | [ARTIFACT_INDEX.md](ARTIFACT_INDEX.md) |

---

## 2. Reproduced Benchmark JSONs (`benchmarks/`)

| File | Description | Link |
|---|---|---|
| `kafka_sustained_reproduced.json` | Tier 1 (`zstd`/`gzip`/fan-in/drain) + Tier 2 (`1,416` processed, `1,187/1,187` WAL parity, per-agent latency, checkpoints, RSS) | [kafka_sustained_reproduced.json](benchmarks/kafka_sustained_reproduced.json) |
| `replay_benchmarks_reproduced.json` | Uncontended 3-trial cold `seek(36321)`, `disable_sia`, `4500`/`18000` scaling, warm seeks, `625/625` WAL restart, HTTP round-trips | [replay_benchmarks_reproduced.json](benchmarks/replay_benchmarks_reproduced.json) |
| `science_generalization_reproduced.json` | Full `17`-race LORO-5, External `2023–2024`, Walk-Forward, LORO-16, `2,000`-rep cluster bootstrap, lag-1 ACF | [science_generalization_reproduced.json](benchmarks/science_generalization_reproduced.json) |
| `science_baseline_reproduced.json` | `5`-race FastF1 6-baseline causal evaluation (`0` diffs vs Phase J) | [science_baseline_reproduced.json](benchmarks/science_baseline_reproduced.json) |
| `science_ablation_reproduced.json` | 7-component ablation (`pace`, `shrinkage`, `sia_gating_and_consequence_fusion`) | [science_ablation_reproduced.json](benchmarks/science_ablation_reproduced.json) |

---

## 3. Raw Evidence & Reference Snapshots (`raw/`)

| File | Description | Link |
|---|---|---|
| `original_phase_j_generalization.json` | Preserved Phase J baseline copy for exact diff verification | [original_phase_j_generalization.json](raw/original_phase_j_generalization.json) |
| `original_phase_j_replay_benchmarks.json` | Preserved Phase J replay benchmark copy | [original_phase_j_replay_benchmarks.json](raw/original_phase_j_replay_benchmarks.json) |
| `original_phase_j_kafka_sustained.json` | Preserved Phase J Kafka sustained benchmark copy | [original_phase_j_kafka_sustained.json](raw/original_phase_j_kafka_sustained.json) |
| `original_baseline_comparison.json` | Preserved Phase J baseline comparison copy | [original_baseline_comparison.json](raw/original_baseline_comparison.json) |
| `original_ablation_study.json` | Preserved Phase J ablation study copy | [original_ablation_study.json](raw/original_ablation_study.json) |
| `kafka_topic_inventory.csv` | Complete `78`-topic live Kafka broker census (`partitions`, `RF`, `ISR`, active/unused/test classification) | [kafka_topic_inventory.csv](raw/kafka_topic_inventory.csv) |
| `sia_experiments.json` | Controlled SIA B1–B5 experiment results (bitemporal, DAG/cycles, guard bands, quarantine, domain tests) | [sia_experiments.json](raw/sia_experiments.json) |
| `sia_followup_experiments.json` | Deep SIA probes (`ConsequenceFusionEngine`, `NameError` swallow trace, `WITHIN_UNCERTAINTY` float/Decimal sweep, `REPLAY` clock) | [sia_followup_experiments.json](raw/sia_followup_experiments.json) |
| `demo_walkthrough_results.json` | Structured results across all 13 live demo steps, seek timings, chain reconciliations, As-Of, and WAL recovery | [demo_walkthrough_results.json](raw/demo_walkthrough_results.json) |
| `demo_network_and_sse.json` | Captured browser console/network log (`401` API calls, `0` errors/warnings/400+, `200` SSE events across `7` types) | [demo_network_and_sse.json](raw/demo_network_and_sse.json) |
| `demo_infra_before_after.json` | Flink `1.18.1` job/vertices/checkpoints + KRaft quorum + consumer group lag before/after demo | [demo_infra_before_after.json](raw/demo_infra_before_after.json) |
| `demo_live_verdicts_before_shutdown.json` | All `541` live Silverstone L15 verdict dicts serialized prior to Step 13b restart recovery check | [demo_live_verdicts_before_shutdown.json](raw/demo_live_verdicts_before_shutdown.json) |

---

## 4. Execution & Test Logs (`logs/`)

- **Baseline & Environment (H & P0):** [git_log.txt](logs/git_log.txt), [pip_list.txt](logs/pip_list.txt), [non_t2_tests.log](logs/non_t2_tests.log) (`457/457`), [doc_check.log](logs/doc_check.log) (`12/12`), [frontend_build.log](logs/frontend_build.log) (`60` modules), [pytest_side_effects.log](logs/pytest_side_effects.log) (`14` mutated tracked files).
- **Kafka & Flink (A):** [kafka_verify.log](logs/kafka_verify.log), [kafka_flink_inspect.log](logs/kafka_flink_inspect.log), [kafka_consumer_groups.log](logs/kafka_consumer_groups.log), [kafka_topics_describe.log](logs/kafka_topics_describe.log), [kafka_t1_t10.log](logs/kafka_t1_t10.log), [kafka_t3_retest.log](logs/kafka_t3_retest.log), [kafka_sustained_reproduced.log](logs/kafka_sustained_reproduced.log).
- **SIA Core v3 (B):** [sia_tests.log](logs/sia_tests.log) (`276/276`), [sia_backend_integration.log](logs/sia_backend_integration.log) (`23/23`), [sia_experiments.log](logs/sia_experiments.log).
- **Scientific (C):** [science_reproduction.log](logs/science_reproduction.log), [science_tests.log](logs/science_tests.log) (`12/12`).
- **Replay & Performance (D):** [replay_tests.log](logs/replay_tests.log) (`10/10`), [replay_benchmark.log](logs/replay_benchmark.log), [replay_cold_seek_profile.log](logs/replay_cold_seek_profile.log).
- **Security (E):** [security_tests.log](logs/security_tests.log) (`3/3`), [security_live_probe.log](logs/security_live_probe.log), [security_infra_checks.log](logs/security_infra_checks.log).
- **End-to-End Demo (F):** [demo_script.log](logs/demo_script.log), [demo_backend.log](logs/demo_backend.log), [demo_frontend.log](logs/demo_frontend.log), [demo_sia_ledger.sqlite](logs/demo_sia_ledger.sqlite) (`27.0 MB` isolated demo WAL).

---

## 5. Browser Walkthrough Screenshots (`screenshots/`, `25` PNG Captures)

| Step(s) | Captured File(s) |
|---|---|
| Step 1 | [step_01_flink_dashboard.png](screenshots/step_01_flink_dashboard.png), [step_01b_kafka_ui.png](screenshots/step_01b_kafka_ui.png) |
| Step 2 | [step_02_silverstone_loaded.png](screenshots/step_02_silverstone_loaded.png) *(visually confirms `#circuit-select` overlap over `Replay & Audit` at `1600x1000`)* |
| Steps 3 & 5 | [step_03_05_trackside_streaming_20drivers.png](screenshots/step_03_05_trackside_streaming_20drivers.png), [step_05b_telemetry_modal.png](screenshots/step_05b_telemetry_modal.png) |
| Step 4 | [step_04_agents_pipeline_runtime.png](screenshots/step_04_agents_pipeline_runtime.png), [step_04b_agents_pipeline_diagnostics.png](screenshots/step_04b_agents_pipeline_diagnostics.png) |
| Steps 6 & 7 | [step_06_07_vsc_tactical_and_pace.png](screenshots/step_06_07_vsc_tactical_and_pace.png), [step_06_07_sc_tactical_drawer.png](screenshots/step_06_07_sc_tactical_drawer.png), [step_07b_sc_evidence_drawer.png](screenshots/step_07b_sc_evidence_drawer.png), [step_06_07_sc_trackside.png](screenshots/step_06_07_sc_trackside.png), [step_06_07_impact_cards.png](screenshots/step_06_07_impact_cards.png) |
| Steps 8 & 9 | [step_08_09_lab_fault_monaco_bias.png](screenshots/step_08_09_lab_fault_monaco_bias.png), [step_08_09_lab_fault_silent_feed.png](screenshots/step_08_09_lab_fault_silent_feed.png), [step_09a_sia_logic_lab_envelope.png](screenshots/step_09a_sia_logic_lab_envelope.png), [step_09b_sia_logic_lab_provenance.png](screenshots/step_09b_sia_logic_lab_provenance.png), [step_09c_sia_logic_lab_evaluator.png](screenshots/step_09c_sia_logic_lab_evaluator.png) |
| Step 10 | [step_10_integrity_board_5_contracts.png](screenshots/step_10_integrity_board_5_contracts.png), [step_10b_integrity_board_13_contracts.png](screenshots/step_10b_integrity_board_13_contracts.png), [step_10c_decision_inspector.png](screenshots/step_10c_decision_inspector.png) |
| Steps 11 & 12 | [step_12_seek_l10.png](screenshots/step_12_seek_l10.png), [step_11_hash_chain_verify.png](screenshots/step_11_hash_chain_verify.png), [step_12_seek_and_resume.png](screenshots/step_12_seek_and_resume.png) |
| Step 13 | [step_13_bitemporal_as_of_k0.png](screenshots/step_13_bitemporal_as_of_k0.png), [step_13_bitemporal_as_of_kinf.png](screenshots/step_13_bitemporal_as_of_kinf.png) |
