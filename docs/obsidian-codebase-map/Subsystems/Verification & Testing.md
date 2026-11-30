---
subsystem: Verification & Testing
package: main/backend/tests/, main/calibre_core/tests/, main/sia_core_v3/tests/
file_count: 292
tags:
  - subsystem
---

# Verification & Testing

> E2E reliability orchestrator (`11` stages), `36` `test_*.py` suites (**`464` non-T2 + `10` Kafka `T1–T10` = `474` collected items**), operational benchmarks & Phase K independent audit.

- **Canonical Location:** `main/backend/tests/, main/calibre_core/tests/, main/sia_core_v3/tests/`
- **Total Mapped Artifacts:** 292 ({'REDUNDANT': 9, 'MAIN': 179, 'LEGACY': 104})
- **Navigation:** [[00 - Start Here]] · [[02 - System Architecture]] · [[Canvas/Test Coverage Graph.canvas]] · [[Canvas/Verification and Research Evidence.canvas]]

## Component Inventory

| File Note | Classification | Category | Size |
|---|---|---|---|
| [[Files/Redundant/redundant_reports/agent_metrics.csv|redundant/redundant_reports/agent_metrics.csv]] | `REDUNDANT` | Report | 896 B |
| [[Files/Backend/pulse/testing/__init__.py|main/backend/pulse/testing/__init__.py]] | `MAIN` | Source | 61 B |
| [[Files/Backend/pulse/testing/orchestrator.py|main/backend/pulse/testing/orchestrator.py]] | `MAIN` | Source | 64,758 B |
| [[Files/Backend/pulse/testing/run_e2e.py|main/backend/pulse/testing/run_e2e.py]] | `MAIN` | Source | 1,889 B |
| [[Files/Backend/tests/conftest.py|main/backend/tests/conftest.py]] | `MAIN` | Test | 534 B |
| [[Files/Backend/tests/test_acquisition_provenance.py|main/backend/tests/test_acquisition_provenance.py]] | `MAIN` | Test | 2,241 B |
| [[Files/Backend/tests/test_agents.py|main/backend/tests/test_agents.py]] | `MAIN` | Test | 3,302 B |
| [[Files/Backend/tests/test_api.py|main/backend/tests/test_api.py]] | `MAIN` | Test | 5,800 B |
| [[Files/Backend/tests/test_baseline_comparison.py|main/backend/tests/test_baseline_comparison.py]] | `MAIN` | Test | 6,186 B |
| [[Files/Backend/tests/test_browser_cockpit.py|main/backend/tests/test_browser_cockpit.py]] | `MAIN` | Test | 1,269 B |
| [[Files/Backend/tests/test_circuits_and_operations.py|main/backend/tests/test_circuits_and_operations.py]] | `MAIN` | Test | 8,479 B |
| [[Files/Backend/tests/test_contracts.py|main/backend/tests/test_contracts.py]] | `MAIN` | Test | 3,453 B |
| [[Files/Backend/tests/test_fault_injection.py|main/backend/tests/test_fault_injection.py]] | `MAIN` | Test | 8,647 B |
| [[Files/Backend/tests/test_fusion.py|main/backend/tests/test_fusion.py]] | `MAIN` | Test | 20,647 B |
| [[Files/Backend/tests/test_integrity.py|main/backend/tests/test_integrity.py]] | `MAIN` | Test | 10,917 B |
| [[Files/Backend/tests/test_kafka_integration_t1_t10.py|main/backend/tests/test_kafka_integration_t1_t10.py]] | `MAIN` | Test | 27,583 B |
| [[Files/Backend/tests/test_kafka_unit.py|main/backend/tests/test_kafka_unit.py]] | `MAIN` | Test | 5,277 B |
| [[Files/Backend/tests/test_live_timing_ingestion.py|main/backend/tests/test_live_timing_ingestion.py]] | `MAIN` | Test | 9,598 B |
| [[Files/Backend/tests/test_multi_agent_pipeline.py|main/backend/tests/test_multi_agent_pipeline.py]] | `MAIN` | Test | 8,875 B |
| [[Files/Backend/tests/test_phase10_audit_regressions.py|main/backend/tests/test_phase10_audit_regressions.py]] | `MAIN` | Test | 5,035 B |
| [[Files/Backend/tests/test_phase3_contracts_and_integration.py|main/backend/tests/test_phase3_contracts_and_integration.py]] | `MAIN` | Test | 11,959 B |
| [[Files/Backend/tests/test_phase3_f1_scientific.py|main/backend/tests/test_phase3_f1_scientific.py]] | `MAIN` | Test | 10,875 B |
| [[Files/Backend/tests/test_phase4_2_streaming.py|main/backend/tests/test_phase4_2_streaming.py]] | `MAIN` | Test | 12,730 B |
| [[Files/Backend/tests/test_phase4_part_a_session_entry.py|main/backend/tests/test_phase4_part_a_session_entry.py]] | `MAIN` | Test | 7,024 B |
| [[Files/Backend/tests/test_phase4_reliability.py|main/backend/tests/test_phase4_reliability.py]] | `MAIN` | Test | 13,506 B |
| [[Files/Backend/tests/test_phase6_replay_and_api_isolation.py|main/backend/tests/test_phase6_replay_and_api_isolation.py]] | `MAIN` | Test | 5,792 B |
| [[Files/Backend/tests/test_phase_h_verification.py|main/backend/tests/test_phase_h_verification.py]] | `MAIN` | Test | 12,756 B |
| [[Files/Backend/tests/test_phase_i_replay_and_durability.py|main/backend/tests/test_phase_i_replay_and_durability.py]] | `MAIN` | Test | 2,012 B |
| [[Files/Backend/tests/test_phase_i_scientific_semantics.py|main/backend/tests/test_phase_i_scientific_semantics.py]] | `MAIN` | Test | 6,140 B |
| [[Files/Backend/tests/test_phase_j_security.py|main/backend/tests/test_phase_j_security.py]] | `MAIN` | Test | 9,849 B |
| [[Files/Backend/tests/test_replay_processing.py|main/backend/tests/test_replay_processing.py]] | `MAIN` | Test | 7,329 B |
| [[Files/Backend/tests/test_simulator.py|main/backend/tests/test_simulator.py]] | `MAIN` | Test | 1,108 B |
| [[Files/Redundant/redundant_reports/capture_manifest.json|redundant/redundant_reports/capture_manifest.json]] | `REDUNDANT` | Report | 671 B |
| [[Files/Redundant/redundant_reports/data_quality_report.json|redundant/redundant_reports/data_quality_report.json]] | `REDUNDANT` | Report | 680 B |
| [[Files/Redundant/redundant_reports/phase4_report.json|redundant/redundant_reports/phase4_report.json]] | `REDUNDANT` | Report | 48,839 B |
| [[Files/Redundant/redundant_reports/phase4_report.md|redundant/redundant_reports/phase4_report.md]] | `REDUNDANT` | Report | 8,718 B |
| [[Files/Redundant/redundant_reports/pipeline_trace.json|redundant/redundant_reports/pipeline_trace.json]] | `REDUNDANT` | Report | 4,744 B |
| [[Files/Redundant/redundant_reports/prediction_evaluation.csv|redundant/redundant_reports/prediction_evaluation.csv]] | `REDUNDANT` | Report | 308 B |
| [[Files/Redundant/redundant_reports/race_event_evaluation.csv|redundant/redundant_reports/race_event_evaluation.csv]] | `REDUNDANT` | Report | 2,206 B |
| [[Files/Reports/benchmarks/ablation_study.json|reports/benchmarks/ablation_study.json]] | `MAIN` | Report & Evidence | 3,175 B |
| [[Files/Reports/benchmarks/baseline_comparison.json|reports/benchmarks/baseline_comparison.json]] | `MAIN` | Report & Evidence | 55,700 B |
| [[Files/Reports/benchmarks/kafka/baseline_benchmark.json|reports/benchmarks/kafka/baseline_benchmark.json]] | `MAIN` | Report & Evidence | 6,007 B |
| [[Files/Reports/benchmarks/kafka/benchmark_partition_sweep.json|reports/benchmarks/kafka/benchmark_partition_sweep.json]] | `MAIN` | Report & Evidence | 3,601 B |
| [[Files/Reports/benchmarks/kafka/benchmark_tuning_matrix.json|reports/benchmarks/kafka/benchmark_tuning_matrix.json]] | `MAIN` | Report & Evidence | 3,003 B |
| [[Files/Reports/benchmarks/phase_i_kafka_sustained.json|reports/benchmarks/phase_i_kafka_sustained.json]] | `MAIN` | Report & Evidence | 3,721 B |
| [[Files/Reports/benchmarks/phase_i_replay_benchmarks.json|reports/benchmarks/phase_i_replay_benchmarks.json]] | `MAIN` | Report & Evidence | 1,190 B |
| [[Files/Reports/benchmarks/phase_j_generalization.json|reports/benchmarks/phase_j_generalization.json]] | `MAIN` | Report & Evidence | 364,062 B |
| [[Files/Reports/benchmarks/phase_j_kafka_sustained.json|reports/benchmarks/phase_j_kafka_sustained.json]] | `MAIN` | Report & Evidence | 2,986 B |
| [[Files/Reports/benchmarks/phase_j_replay_benchmarks.json|reports/benchmarks/phase_j_replay_benchmarks.json]] | `MAIN` | Report & Evidence | 4,016 B |
| [[Files/Reports/browser-validation/screenshots/01_cockpit_overview.png|reports/browser-validation/screenshots/01_cockpit_overview.png]] | `MAIN` | Screenshot | 168,277 B |
| [[Files/Reports/browser-validation/screenshots/02_replay_running.png|reports/browser-validation/screenshots/02_replay_running.png]] | `MAIN` | Screenshot | 167,511 B |
| [[Files/Reports/browser-validation/screenshots/03_replay_paused.png|reports/browser-validation/screenshots/03_replay_paused.png]] | `MAIN` | Screenshot | 169,112 B |
| [[Files/Reports/browser-validation/screenshots/04_replay_seek.png|reports/browser-validation/screenshots/04_replay_seek.png]] | `MAIN` | Screenshot | 169,082 B |
| [[Files/Reports/browser-validation/screenshots/05_replay_reset.png|reports/browser-validation/screenshots/05_replay_reset.png]] | `MAIN` | Screenshot | 166,339 B |
| [[Files/Reports/browser-validation/screenshots/06_race_control_view.png|reports/browser-validation/screenshots/06_race_control_view.png]] | `MAIN` | Screenshot | 100,563 B |
| [[Files/Reports/browser-validation/screenshots/07_agent_operations_view.png|reports/browser-validation/screenshots/07_agent_operations_view.png]] | `MAIN` | Screenshot | 188,765 B |
| [[Files/Reports/browser-validation/screenshots/08_pipeline_lab_view.png|reports/browser-validation/screenshots/08_pipeline_lab_view.png]] | `MAIN` | Screenshot | 101,253 B |
| [[Files/Reports/browser-validation/screenshots/09_driver_telemetry_modal.png|reports/browser-validation/screenshots/09_driver_telemetry_modal.png]] | `MAIN` | Screenshot | 166,807 B |
| [[Files/Reports/browser-validation/screenshots/10_evidence_drawer.png|reports/browser-validation/screenshots/10_evidence_drawer.png]] | `MAIN` | Screenshot | 200,502 B |
| [[Files/Reports/browser-validation/screenshots/11_silverstone_session.png|reports/browser-validation/screenshots/11_silverstone_session.png]] | `MAIN` | Screenshot | 163,429 B |
| [[Files/Reports/browser-validation/screenshots/12_monaco_restored.png|reports/browser-validation/screenshots/12_monaco_restored.png]] | `MAIN` | Screenshot | 163,765 B |
| [[Files/Reports/e2e_report.json|reports/e2e_report.json]] | `MAIN` | Report & Evidence | 12,393 B |
| [[Files/Reports/f1_scientific_eval.json|reports/f1_scientific_eval.json]] | `MAIN` | Report & Evidence | 5,374 B |
| [[Files/Reports/full_race/agent_metrics.csv|reports/full_race/agent_metrics.csv]] | `MAIN` | Report & Evidence | 896 B |
| [[Files/Reports/full_race/capture_manifest.json|reports/full_race/capture_manifest.json]] | `MAIN` | Report & Evidence | 671 B |
| [[Files/Reports/full_race/data_quality_report.json|reports/full_race/data_quality_report.json]] | `MAIN` | Report & Evidence | 680 B |
| [[Files/Reports/full_race/e2e_report.json|reports/full_race/e2e_report.json]] | `MAIN` | Report & Evidence | 5,658 B |
| [[Files/Reports/full_race/e2e_report.md|reports/full_race/e2e_report.md]] | `MAIN` | Report & Evidence | 931 B |
| [[Files/Reports/full_race/phase4_report.json|reports/full_race/phase4_report.json]] | `MAIN` | Report & Evidence | 48,934 B |
| [[Files/Reports/full_race/phase4_report.md|reports/full_race/phase4_report.md]] | `MAIN` | Report & Evidence | 8,746 B |
| [[Files/Reports/full_race/pipeline_trace.json|reports/full_race/pipeline_trace.json]] | `MAIN` | Report & Evidence | 4,746 B |
| [[Files/Reports/full_race/prediction_evaluation.csv|reports/full_race/prediction_evaluation.csv]] | `MAIN` | Report & Evidence | 308 B |
| [[Files/Reports/full_race/race_event_evaluation.csv|reports/full_race/race_event_evaluation.csv]] | `MAIN` | Report & Evidence | 2,206 B |
| [[Files/Reports/full_race/source_coverage.csv|reports/full_race/source_coverage.csv]] | `MAIN` | Report & Evidence | 991 B |
| [[Files/Reports/full_race/stage_reconciliation.csv|reports/full_race/stage_reconciliation.csv]] | `MAIN` | Report & Evidence | 781 B |
| [[Files/Legacy/historical_results/benchmark_run_1/agent_metrics.csv|legacy/historical_results/benchmark_run_1/agent_metrics.csv]] | `LEGACY` | Historical Report | 811 B |
| [[Files/Legacy/historical_results/benchmark_run_1/capture_manifest.json|legacy/historical_results/benchmark_run_1/capture_manifest.json]] | `LEGACY` | Historical Report | 671 B |
| [[Files/Legacy/historical_results/benchmark_run_1/data_quality_report.json|legacy/historical_results/benchmark_run_1/data_quality_report.json]] | `LEGACY` | Historical Report | 680 B |
| [[Files/Legacy/historical_results/benchmark_run_1/phase4_report.json|legacy/historical_results/benchmark_run_1/phase4_report.json]] | `LEGACY` | Historical Report | 46,216 B |
| [[Files/Legacy/historical_results/benchmark_run_1/phase4_report.md|legacy/historical_results/benchmark_run_1/phase4_report.md]] | `LEGACY` | Historical Report | 8,643 B |
| [[Files/Legacy/historical_results/benchmark_run_1/pipeline_trace.json|legacy/historical_results/benchmark_run_1/pipeline_trace.json]] | `LEGACY` | Historical Report | 4,740 B |
| [[Files/Legacy/historical_results/benchmark_run_1/prediction_evaluation.csv|legacy/historical_results/benchmark_run_1/prediction_evaluation.csv]] | `LEGACY` | Historical Report | 308 B |
| [[Files/Legacy/historical_results/benchmark_run_1/race_event_evaluation.csv|legacy/historical_results/benchmark_run_1/race_event_evaluation.csv]] | `LEGACY` | Historical Report | 2,206 B |
| [[Files/Legacy/historical_results/benchmark_run_1/source_coverage.csv|legacy/historical_results/benchmark_run_1/source_coverage.csv]] | `LEGACY` | Historical Report | 991 B |
| [[Files/Legacy/historical_results/benchmark_run_1/stage_reconciliation.csv|legacy/historical_results/benchmark_run_1/stage_reconciliation.csv]] | `LEGACY` | Historical Report | 785 B |
| [[Files/Legacy/historical_results/benchmark_run_10/agent_metrics.csv|legacy/historical_results/benchmark_run_10/agent_metrics.csv]] | `LEGACY` | Historical Report | 811 B |
| [[Files/Legacy/historical_results/benchmark_run_10/capture_manifest.json|legacy/historical_results/benchmark_run_10/capture_manifest.json]] | `LEGACY` | Historical Report | 671 B |
| [[Files/Legacy/historical_results/benchmark_run_10/data_quality_report.json|legacy/historical_results/benchmark_run_10/data_quality_report.json]] | `LEGACY` | Historical Report | 680 B |
| [[Files/Legacy/historical_results/benchmark_run_10/phase4_report.json|legacy/historical_results/benchmark_run_10/phase4_report.json]] | `LEGACY` | Historical Report | 46,320 B |
| [[Files/Legacy/historical_results/benchmark_run_10/phase4_report.md|legacy/historical_results/benchmark_run_10/phase4_report.md]] | `LEGACY` | Historical Report | 8,642 B |
| [[Files/Legacy/historical_results/benchmark_run_10/pipeline_trace.json|legacy/historical_results/benchmark_run_10/pipeline_trace.json]] | `LEGACY` | Historical Report | 4,742 B |
| [[Files/Legacy/historical_results/benchmark_run_10/prediction_evaluation.csv|legacy/historical_results/benchmark_run_10/prediction_evaluation.csv]] | `LEGACY` | Historical Report | 308 B |
| [[Files/Legacy/historical_results/benchmark_run_10/race_event_evaluation.csv|legacy/historical_results/benchmark_run_10/race_event_evaluation.csv]] | `LEGACY` | Historical Report | 2,206 B |
| [[Files/Legacy/historical_results/benchmark_run_10/stage_reconciliation.csv|legacy/historical_results/benchmark_run_10/stage_reconciliation.csv]] | `LEGACY` | Historical Report | 784 B |
| [[Files/Legacy/historical_results/benchmark_run_2/agent_metrics.csv|legacy/historical_results/benchmark_run_2/agent_metrics.csv]] | `LEGACY` | Historical Report | 811 B |
| [[Files/Legacy/historical_results/benchmark_run_2/capture_manifest.json|legacy/historical_results/benchmark_run_2/capture_manifest.json]] | `LEGACY` | Historical Report | 671 B |
| [[Files/Legacy/historical_results/benchmark_run_2/data_quality_report.json|legacy/historical_results/benchmark_run_2/data_quality_report.json]] | `LEGACY` | Historical Report | 680 B |
| [[Files/Legacy/historical_results/benchmark_run_2/phase4_report.json|legacy/historical_results/benchmark_run_2/phase4_report.json]] | `LEGACY` | Historical Report | 46,419 B |
| [[Files/Legacy/historical_results/benchmark_run_2/phase4_report.md|legacy/historical_results/benchmark_run_2/phase4_report.md]] | `LEGACY` | Historical Report | 8,641 B |
| [[Files/Legacy/historical_results/benchmark_run_2/pipeline_trace.json|legacy/historical_results/benchmark_run_2/pipeline_trace.json]] | `LEGACY` | Historical Report | 4,740 B |
| [[Files/Legacy/historical_results/benchmark_run_2/prediction_evaluation.csv|legacy/historical_results/benchmark_run_2/prediction_evaluation.csv]] | `LEGACY` | Historical Report | 308 B |
| [[Files/Legacy/historical_results/benchmark_run_2/race_event_evaluation.csv|legacy/historical_results/benchmark_run_2/race_event_evaluation.csv]] | `LEGACY` | Historical Report | 2,206 B |
| [[Files/Legacy/historical_results/benchmark_run_2/source_coverage.csv|legacy/historical_results/benchmark_run_2/source_coverage.csv]] | `LEGACY` | Historical Report | 991 B |
| [[Files/Legacy/historical_results/benchmark_run_2/stage_reconciliation.csv|legacy/historical_results/benchmark_run_2/stage_reconciliation.csv]] | `LEGACY` | Historical Report | 783 B |
| [[Files/Legacy/historical_results/benchmark_run_3/agent_metrics.csv|legacy/historical_results/benchmark_run_3/agent_metrics.csv]] | `LEGACY` | Historical Report | 811 B |
| [[Files/Legacy/historical_results/benchmark_run_3/capture_manifest.json|legacy/historical_results/benchmark_run_3/capture_manifest.json]] | `LEGACY` | Historical Report | 671 B |
| [[Files/Legacy/historical_results/benchmark_run_3/data_quality_report.json|legacy/historical_results/benchmark_run_3/data_quality_report.json]] | `LEGACY` | Historical Report | 680 B |
| [[Files/Legacy/historical_results/benchmark_run_3/phase4_report.json|legacy/historical_results/benchmark_run_3/phase4_report.json]] | `LEGACY` | Historical Report | 46,424 B |
| [[Files/Legacy/historical_results/benchmark_run_3/phase4_report.md|legacy/historical_results/benchmark_run_3/phase4_report.md]] | `LEGACY` | Historical Report | 8,642 B |
| [[Files/Legacy/historical_results/benchmark_run_3/pipeline_trace.json|legacy/historical_results/benchmark_run_3/pipeline_trace.json]] | `LEGACY` | Historical Report | 4,740 B |
| [[Files/Legacy/historical_results/benchmark_run_3/prediction_evaluation.csv|legacy/historical_results/benchmark_run_3/prediction_evaluation.csv]] | `LEGACY` | Historical Report | 308 B |
| [[Files/Legacy/historical_results/benchmark_run_3/race_event_evaluation.csv|legacy/historical_results/benchmark_run_3/race_event_evaluation.csv]] | `LEGACY` | Historical Report | 2,206 B |
| [[Files/Legacy/historical_results/benchmark_run_3/source_coverage.csv|legacy/historical_results/benchmark_run_3/source_coverage.csv]] | `LEGACY` | Historical Report | 991 B |
| [[Files/Legacy/historical_results/benchmark_run_3/stage_reconciliation.csv|legacy/historical_results/benchmark_run_3/stage_reconciliation.csv]] | `LEGACY` | Historical Report | 784 B |
| [[Files/Legacy/historical_results/benchmark_run_4/agent_metrics.csv|legacy/historical_results/benchmark_run_4/agent_metrics.csv]] | `LEGACY` | Historical Report | 811 B |
| [[Files/Legacy/historical_results/benchmark_run_4/capture_manifest.json|legacy/historical_results/benchmark_run_4/capture_manifest.json]] | `LEGACY` | Historical Report | 671 B |
| [[Files/Legacy/historical_results/benchmark_run_4/data_quality_report.json|legacy/historical_results/benchmark_run_4/data_quality_report.json]] | `LEGACY` | Historical Report | 680 B |
| [[Files/Legacy/historical_results/benchmark_run_4/phase4_report.json|legacy/historical_results/benchmark_run_4/phase4_report.json]] | `LEGACY` | Historical Report | 47,475 B |
| [[Files/Legacy/historical_results/benchmark_run_4/phase4_report.md|legacy/historical_results/benchmark_run_4/phase4_report.md]] | `LEGACY` | Historical Report | 8,640 B |
| [[Files/Legacy/historical_results/benchmark_run_4/pipeline_trace.json|legacy/historical_results/benchmark_run_4/pipeline_trace.json]] | `LEGACY` | Historical Report | 4,740 B |
| [[Files/Legacy/historical_results/benchmark_run_4/prediction_evaluation.csv|legacy/historical_results/benchmark_run_4/prediction_evaluation.csv]] | `LEGACY` | Historical Report | 308 B |
| [[Files/Legacy/historical_results/benchmark_run_4/race_event_evaluation.csv|legacy/historical_results/benchmark_run_4/race_event_evaluation.csv]] | `LEGACY` | Historical Report | 2,206 B |
| [[Files/Legacy/historical_results/benchmark_run_4/stage_reconciliation.csv|legacy/historical_results/benchmark_run_4/stage_reconciliation.csv]] | `LEGACY` | Historical Report | 782 B |
| [[Files/Legacy/historical_results/benchmark_run_5/agent_metrics.csv|legacy/historical_results/benchmark_run_5/agent_metrics.csv]] | `LEGACY` | Historical Report | 811 B |
| [[Files/Legacy/historical_results/benchmark_run_5/capture_manifest.json|legacy/historical_results/benchmark_run_5/capture_manifest.json]] | `LEGACY` | Historical Report | 671 B |
| [[Files/Legacy/historical_results/benchmark_run_5/data_quality_report.json|legacy/historical_results/benchmark_run_5/data_quality_report.json]] | `LEGACY` | Historical Report | 680 B |
| [[Files/Legacy/historical_results/benchmark_run_5/phase4_report.json|legacy/historical_results/benchmark_run_5/phase4_report.json]] | `LEGACY` | Historical Report | 46,314 B |
| [[Files/Legacy/historical_results/benchmark_run_5/phase4_report.md|legacy/historical_results/benchmark_run_5/phase4_report.md]] | `LEGACY` | Historical Report | 8,641 B |
| [[Files/Legacy/historical_results/benchmark_run_5/pipeline_trace.json|legacy/historical_results/benchmark_run_5/pipeline_trace.json]] | `LEGACY` | Historical Report | 4,740 B |
| [[Files/Legacy/historical_results/benchmark_run_5/prediction_evaluation.csv|legacy/historical_results/benchmark_run_5/prediction_evaluation.csv]] | `LEGACY` | Historical Report | 308 B |
| [[Files/Legacy/historical_results/benchmark_run_5/race_event_evaluation.csv|legacy/historical_results/benchmark_run_5/race_event_evaluation.csv]] | `LEGACY` | Historical Report | 2,206 B |
| [[Files/Legacy/historical_results/benchmark_run_5/stage_reconciliation.csv|legacy/historical_results/benchmark_run_5/stage_reconciliation.csv]] | `LEGACY` | Historical Report | 783 B |
| [[Files/Legacy/historical_results/benchmark_run_6/agent_metrics.csv|legacy/historical_results/benchmark_run_6/agent_metrics.csv]] | `LEGACY` | Historical Report | 811 B |
| [[Files/Legacy/historical_results/benchmark_run_6/capture_manifest.json|legacy/historical_results/benchmark_run_6/capture_manifest.json]] | `LEGACY` | Historical Report | 671 B |
| [[Files/Legacy/historical_results/benchmark_run_6/data_quality_report.json|legacy/historical_results/benchmark_run_6/data_quality_report.json]] | `LEGACY` | Historical Report | 680 B |
| [[Files/Legacy/historical_results/benchmark_run_6/phase4_report.json|legacy/historical_results/benchmark_run_6/phase4_report.json]] | `LEGACY` | Historical Report | 46,321 B |
| [[Files/Legacy/historical_results/benchmark_run_6/phase4_report.md|legacy/historical_results/benchmark_run_6/phase4_report.md]] | `LEGACY` | Historical Report | 8,638 B |
| [[Files/Legacy/historical_results/benchmark_run_6/pipeline_trace.json|legacy/historical_results/benchmark_run_6/pipeline_trace.json]] | `LEGACY` | Historical Report | 4,742 B |
| [[Files/Legacy/historical_results/benchmark_run_6/prediction_evaluation.csv|legacy/historical_results/benchmark_run_6/prediction_evaluation.csv]] | `LEGACY` | Historical Report | 308 B |
| [[Files/Legacy/historical_results/benchmark_run_6/race_event_evaluation.csv|legacy/historical_results/benchmark_run_6/race_event_evaluation.csv]] | `LEGACY` | Historical Report | 2,206 B |
| [[Files/Legacy/historical_results/benchmark_run_6/stage_reconciliation.csv|legacy/historical_results/benchmark_run_6/stage_reconciliation.csv]] | `LEGACY` | Historical Report | 780 B |
| [[Files/Legacy/historical_results/benchmark_run_7/agent_metrics.csv|legacy/historical_results/benchmark_run_7/agent_metrics.csv]] | `LEGACY` | Historical Report | 811 B |
| [[Files/Legacy/historical_results/benchmark_run_7/capture_manifest.json|legacy/historical_results/benchmark_run_7/capture_manifest.json]] | `LEGACY` | Historical Report | 671 B |
| [[Files/Legacy/historical_results/benchmark_run_7/data_quality_report.json|legacy/historical_results/benchmark_run_7/data_quality_report.json]] | `LEGACY` | Historical Report | 680 B |
| [[Files/Legacy/historical_results/benchmark_run_7/phase4_report.json|legacy/historical_results/benchmark_run_7/phase4_report.json]] | `LEGACY` | Historical Report | 47,682 B |
| [[Files/Legacy/historical_results/benchmark_run_7/phase4_report.md|legacy/historical_results/benchmark_run_7/phase4_report.md]] | `LEGACY` | Historical Report | 8,642 B |
| [[Files/Legacy/historical_results/benchmark_run_7/pipeline_trace.json|legacy/historical_results/benchmark_run_7/pipeline_trace.json]] | `LEGACY` | Historical Report | 4,742 B |
| [[Files/Legacy/historical_results/benchmark_run_7/prediction_evaluation.csv|legacy/historical_results/benchmark_run_7/prediction_evaluation.csv]] | `LEGACY` | Historical Report | 308 B |
| [[Files/Legacy/historical_results/benchmark_run_7/race_event_evaluation.csv|legacy/historical_results/benchmark_run_7/race_event_evaluation.csv]] | `LEGACY` | Historical Report | 2,206 B |
| [[Files/Legacy/historical_results/benchmark_run_7/stage_reconciliation.csv|legacy/historical_results/benchmark_run_7/stage_reconciliation.csv]] | `LEGACY` | Historical Report | 784 B |
| [[Files/Legacy/historical_results/benchmark_run_8/agent_metrics.csv|legacy/historical_results/benchmark_run_8/agent_metrics.csv]] | `LEGACY` | Historical Report | 811 B |
| [[Files/Legacy/historical_results/benchmark_run_8/capture_manifest.json|legacy/historical_results/benchmark_run_8/capture_manifest.json]] | `LEGACY` | Historical Report | 671 B |
| [[Files/Legacy/historical_results/benchmark_run_8/data_quality_report.json|legacy/historical_results/benchmark_run_8/data_quality_report.json]] | `LEGACY` | Historical Report | 680 B |
| [[Files/Legacy/historical_results/benchmark_run_8/phase4_report.json|legacy/historical_results/benchmark_run_8/phase4_report.json]] | `LEGACY` | Historical Report | 44,754 B |
| [[Files/Legacy/historical_results/benchmark_run_8/phase4_report.md|legacy/historical_results/benchmark_run_8/phase4_report.md]] | `LEGACY` | Historical Report | 8,642 B |
| [[Files/Legacy/historical_results/benchmark_run_8/pipeline_trace.json|legacy/historical_results/benchmark_run_8/pipeline_trace.json]] | `LEGACY` | Historical Report | 4,742 B |
| [[Files/Legacy/historical_results/benchmark_run_8/prediction_evaluation.csv|legacy/historical_results/benchmark_run_8/prediction_evaluation.csv]] | `LEGACY` | Historical Report | 308 B |
| [[Files/Legacy/historical_results/benchmark_run_8/race_event_evaluation.csv|legacy/historical_results/benchmark_run_8/race_event_evaluation.csv]] | `LEGACY` | Historical Report | 2,206 B |
| [[Files/Legacy/historical_results/benchmark_run_8/stage_reconciliation.csv|legacy/historical_results/benchmark_run_8/stage_reconciliation.csv]] | `LEGACY` | Historical Report | 784 B |
| [[Files/Legacy/historical_results/benchmark_run_9/agent_metrics.csv|legacy/historical_results/benchmark_run_9/agent_metrics.csv]] | `LEGACY` | Historical Report | 811 B |
| [[Files/Legacy/historical_results/benchmark_run_9/capture_manifest.json|legacy/historical_results/benchmark_run_9/capture_manifest.json]] | `LEGACY` | Historical Report | 671 B |
| [[Files/Legacy/historical_results/benchmark_run_9/data_quality_report.json|legacy/historical_results/benchmark_run_9/data_quality_report.json]] | `LEGACY` | Historical Report | 680 B |
| [[Files/Legacy/historical_results/benchmark_run_9/phase4_report.json|legacy/historical_results/benchmark_run_9/phase4_report.json]] | `LEGACY` | Historical Report | 46,851 B |
| [[Files/Legacy/historical_results/benchmark_run_9/phase4_report.md|legacy/historical_results/benchmark_run_9/phase4_report.md]] | `LEGACY` | Historical Report | 8,638 B |
| [[Files/Legacy/historical_results/benchmark_run_9/pipeline_trace.json|legacy/historical_results/benchmark_run_9/pipeline_trace.json]] | `LEGACY` | Historical Report | 4,742 B |
| [[Files/Legacy/historical_results/benchmark_run_9/prediction_evaluation.csv|legacy/historical_results/benchmark_run_9/prediction_evaluation.csv]] | `LEGACY` | Historical Report | 308 B |
| [[Files/Legacy/historical_results/benchmark_run_9/race_event_evaluation.csv|legacy/historical_results/benchmark_run_9/race_event_evaluation.csv]] | `LEGACY` | Historical Report | 2,206 B |
| [[Files/Legacy/historical_results/benchmark_run_9/stage_reconciliation.csv|legacy/historical_results/benchmark_run_9/stage_reconciliation.csv]] | `LEGACY` | Historical Report | 780 B |
| [[Files/Reports/phase_k_independent_audit/ARTIFACT_INDEX.md|reports/phase_k_independent_audit/ARTIFACT_INDEX.md]] | `MAIN` | Report & Evidence | 11,080 B |
| [[Files/Reports/phase_k_independent_audit/AUDIT_EXECUTIVE_SUMMARY.md|reports/phase_k_independent_audit/AUDIT_EXECUTIVE_SUMMARY.md]] | `MAIN` | Report & Evidence | 29,362 B |
| [[Files/Reports/phase_k_independent_audit/benchmarks/kafka_sustained_reproduced.json|reports/phase_k_independent_audit/benchmarks/kafka_sustained_reproduced.json]] | `MAIN` | Report & Evidence | 8,986 B |
| [[Files/Reports/phase_k_independent_audit/benchmarks/replay_benchmarks_reproduced.json|reports/phase_k_independent_audit/benchmarks/replay_benchmarks_reproduced.json]] | `MAIN` | Report & Evidence | 4,022 B |
| [[Files/Reports/phase_k_independent_audit/benchmarks/science_ablation_reproduced.json|reports/phase_k_independent_audit/benchmarks/science_ablation_reproduced.json]] | `MAIN` | Report & Evidence | 3,175 B |
| [[Files/Reports/phase_k_independent_audit/benchmarks/science_baseline_reproduced.json|reports/phase_k_independent_audit/benchmarks/science_baseline_reproduced.json]] | `MAIN` | Report & Evidence | 55,700 B |
| [[Files/Reports/phase_k_independent_audit/benchmarks/science_generalization_reproduced.json|reports/phase_k_independent_audit/benchmarks/science_generalization_reproduced.json]] | `MAIN` | Report & Evidence | 364,062 B |
| [[Files/Reports/phase_k_independent_audit/CLAIM_REGISTER.csv|reports/phase_k_independent_audit/CLAIM_REGISTER.csv]] | `MAIN` | Report & Evidence | 31,913 B |
| [[Files/Reports/phase_k_independent_audit/END_TO_END_DEMONSTRATION.md|reports/phase_k_independent_audit/END_TO_END_DEMONSTRATION.md]] | `MAIN` | Report & Evidence | 19,716 B |
| [[Files/Reports/phase_k_independent_audit/KAFKA_FLINK_REPRODUCTION.md|reports/phase_k_independent_audit/KAFKA_FLINK_REPRODUCTION.md]] | `MAIN` | Report & Evidence | 31,321 B |
| [[Files/Reports/phase_k_independent_audit/logs/demo_backend.log|reports/phase_k_independent_audit/logs/demo_backend.log]] | `MAIN` | Report & Evidence | 47,526 B |
| [[Files/Reports/phase_k_independent_audit/logs/demo_frontend.log|reports/phase_k_independent_audit/logs/demo_frontend.log]] | `MAIN` | Report & Evidence | 181 B |
| [[Files/Reports/phase_k_independent_audit/logs/demo_script.log|reports/phase_k_independent_audit/logs/demo_script.log]] | `MAIN` | Report & Evidence | 246,553 B |
| [[Files/Reports/phase_k_independent_audit/logs/demo_sia_ledger.sqlite|reports/phase_k_independent_audit/logs/demo_sia_ledger.sqlite]] | `MAIN` | Report & Evidence | 27,021,312 B |
| [[Files/Reports/phase_k_independent_audit/logs/doc_check.log|reports/phase_k_independent_audit/logs/doc_check.log]] | `MAIN` | Report & Evidence | 168 B |
| [[Files/Reports/phase_k_independent_audit/logs/frontend_build.log|reports/phase_k_independent_audit/logs/frontend_build.log]] | `MAIN` | Report & Evidence | 1,182 B |
| [[Files/Reports/phase_k_independent_audit/logs/git_log.txt|reports/phase_k_independent_audit/logs/git_log.txt]] | `MAIN` | Report & Evidence | 2,224 B |
| [[Files/Reports/phase_k_independent_audit/logs/kafka_consumer_groups.log|reports/phase_k_independent_audit/logs/kafka_consumer_groups.log]] | `MAIN` | Report & Evidence | 16,489 B |
| [[Files/Reports/phase_k_independent_audit/logs/kafka_flink_inspect.log|reports/phase_k_independent_audit/logs/kafka_flink_inspect.log]] | `MAIN` | Report & Evidence | 14,206 B |
| [[Files/Reports/phase_k_independent_audit/logs/kafka_sustained_reproduced.log|reports/phase_k_independent_audit/logs/kafka_sustained_reproduced.log]] | `MAIN` | Report & Evidence | 19,878 B |
| [[Files/Reports/phase_k_independent_audit/logs/kafka_t1_t10.log|reports/phase_k_independent_audit/logs/kafka_t1_t10.log]] | `MAIN` | Report & Evidence | 5,754 B |
| [[Files/Reports/phase_k_independent_audit/logs/kafka_t3_retest.log|reports/phase_k_independent_audit/logs/kafka_t3_retest.log]] | `MAIN` | Report & Evidence | 2,276 B |
| [[Files/Reports/phase_k_independent_audit/logs/kafka_topics_describe.log|reports/phase_k_independent_audit/logs/kafka_topics_describe.log]] | `MAIN` | Report & Evidence | 67,263 B |
| [[Files/Reports/phase_k_independent_audit/logs/kafka_verify.log|reports/phase_k_independent_audit/logs/kafka_verify.log]] | `MAIN` | Report & Evidence | 1,198 B |
| [[Files/Reports/phase_k_independent_audit/logs/non_t2_tests.log|reports/phase_k_independent_audit/logs/non_t2_tests.log]] | `MAIN` | Report & Evidence | 118,776 B |
| [[Files/Reports/phase_k_independent_audit/logs/pip_list.txt|reports/phase_k_independent_audit/logs/pip_list.txt]] | `MAIN` | Report & Evidence | 37,115 B |
| [[Files/Reports/phase_k_independent_audit/logs/pytest_side_effects.log|reports/phase_k_independent_audit/logs/pytest_side_effects.log]] | `MAIN` | Report & Evidence | 2,936 B |
| [[Files/Reports/phase_k_independent_audit/logs/replay_benchmark.log|reports/phase_k_independent_audit/logs/replay_benchmark.log]] | `MAIN` | Report & Evidence | 33,074 B |
| [[Files/Reports/phase_k_independent_audit/logs/replay_cold_seek_profile.log|reports/phase_k_independent_audit/logs/replay_cold_seek_profile.log]] | `MAIN` | Report & Evidence | 11,224 B |
| [[Files/Reports/phase_k_independent_audit/logs/replay_tests.log|reports/phase_k_independent_audit/logs/replay_tests.log]] | `MAIN` | Report & Evidence | 5,344 B |
| [[Files/Reports/phase_k_independent_audit/logs/science_reproduction.log|reports/phase_k_independent_audit/logs/science_reproduction.log]] | `MAIN` | Report & Evidence | 30,148 B |
| [[Files/Reports/phase_k_independent_audit/logs/science_tests.log|reports/phase_k_independent_audit/logs/science_tests.log]] | `MAIN` | Report & Evidence | 5,944 B |
| [[Files/Reports/phase_k_independent_audit/logs/security_infra_checks.log|reports/phase_k_independent_audit/logs/security_infra_checks.log]] | `MAIN` | Report & Evidence | 1,035 B |

*Showing top 200 of 291 indexed files; see [[03 - Complete File Index]] and [[Audit/File Inventory.csv]].*
