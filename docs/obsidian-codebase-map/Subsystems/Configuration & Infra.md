---
subsystem: Configuration & Infra
package: Root & main/docker/
file_count: 107
tags:
  - subsystem
---

# Configuration & Infra

> Environment settings (`PULSE_*`), pytest/pyright config, Docker Compose KRaft+Flink cluster, standalone `f1_live.py` / `f1_ui.py` SignalR tools & canonical documentation.

- **Canonical Location:** `Root & main/docker/`
- **Total Mapped Artifacts:** 109 ({'MAIN': 42, 'REDUNDANT': 42, 'LEGACY': 25})
- **Navigation:** [[00 - Start Here]] · [[02 - System Architecture]] · [[Canvas/Infrastructure and Execution.canvas]] · [[Canvas/Master Architecture.canvas]]

## Component Inventory

| File Note | Classification | Category | Size |
|---|---|---|---|
| [[Files/Root/.env|.env]] | `MAIN` | Root Config | 293 B |
| [[Files/Root/f1_live.py|f1_live.py]] | `MAIN` | Root Live SignalR CLI | 9,808 B |
| [[Files/Root/f1_ui.py|f1_ui.py]] | `MAIN` | Root Live SignalR Viewer (:8000) | 16,373 B |
| [[Files/Root/.env.example|.env.example]] | `MAIN` | Root Config | 576 B |
| [[Files/Root/.gitignore|.gitignore]] | `MAIN` | Root Config | 460 B |
| [[Files/Root/CHANGELOG.md|CHANGELOG.md]] | `MAIN` | Documentation | 11,121 B |
| [[Files/Root/docker-compose.kafka.yml|docker-compose.kafka.yml]] | `MAIN` | Root Config | 3,744 B |
| [[Files/Documentation/architecture/AGENT_ARCHITECTURE.md|docs/architecture/AGENT_ARCHITECTURE.md]] | `MAIN` | Documentation | 7,102 B |
| [[Files/Documentation/architecture/ARCHITECTURE_HISTORY.md|docs/architecture/ARCHITECTURE_HISTORY.md]] | `MAIN` | Documentation | 9,736 B |
| [[Files/Documentation/architecture/CURRENT_ARCHITECTURE.md|docs/architecture/CURRENT_ARCHITECTURE.md]] | `MAIN` | Documentation | 11,902 B |
| [[Files/Documentation/architecture/KAFKA_ARCHITECTURE.md|docs/architecture/KAFKA_ARCHITECTURE.md]] | `MAIN` | Documentation | 8,371 B |
| [[Files/Documentation/decisions/DECISION_LOG.md|docs/decisions/DECISION_LOG.md]] | `MAIN` | Documentation | 11,050 B |
| [[Files/Documentation/DOCUMENTATION_INDEX.md|docs/DOCUMENTATION_INDEX.md]] | `MAIN` | Documentation | 3,790 B |
| [[Files/Documentation/METHODOLOGY.md|docs/METHODOLOGY.md]] | `MAIN` | Documentation | 8,774 B |
| [[Files/Documentation/research/RESEARCH_AND_PRIOR_ART.md|docs/research/RESEARCH_AND_PRIOR_ART.md]] | `MAIN` | Documentation | 13,867 B |
| [[Files/Documentation/research/SCIENTIFIC_FOUNDATIONS.md|docs/research/SCIENTIFIC_FOUNDATIONS.md]] | `MAIN` | Documentation | 20,218 B |
| [[Files/Documentation/screenshots/01_trackside_mission_control.png|docs/screenshots/01_trackside_mission_control.png]] | `MAIN` | Screenshot | 219,253 B |
| [[Files/Documentation/screenshots/02_trackside_tactical_drawer.png|docs/screenshots/02_trackside_tactical_drawer.png]] | `MAIN` | Screenshot | 228,599 B |
| [[Files/Documentation/screenshots/03_trackside_consequence_feed.png|docs/screenshots/03_trackside_consequence_feed.png]] | `MAIN` | Screenshot | 169,943 B |
| [[Files/Documentation/screenshots/04_driver_telemetry_modal.png|docs/screenshots/04_driver_telemetry_modal.png]] | `MAIN` | Screenshot | 288,192 B |
| [[Files/Documentation/screenshots/05_tactical_evidence_drawer.png|docs/screenshots/05_tactical_evidence_drawer.png]] | `MAIN` | Screenshot | 329,672 B |
| [[Files/Documentation/screenshots/06_integrity_board_matrix.png|docs/screenshots/06_integrity_board_matrix.png]] | `MAIN` | Screenshot | 190,778 B |
| [[Files/Documentation/screenshots/07_decision_inspector_atoms.png|docs/screenshots/07_decision_inspector_atoms.png]] | `MAIN` | Screenshot | 377,007 B |
| [[Files/Documentation/screenshots/08_decision_inspector_crypto_revisions.png|docs/screenshots/08_decision_inspector_crypto_revisions.png]] | `MAIN` | Screenshot | 365,108 B |
| [[Files/Documentation/screenshots/09_sia_logic_lab_superposition.png|docs/screenshots/09_sia_logic_lab_superposition.png]] | `MAIN` | Screenshot | 169,217 B |
| [[Files/Documentation/screenshots/10_sia_logic_lab_entanglement_graph.png|docs/screenshots/10_sia_logic_lab_entanglement_graph.png]] | `MAIN` | Screenshot | 171,798 B |
| [[Files/Documentation/screenshots/11_sia_logic_lab_contextuality_dag.png|docs/screenshots/11_sia_logic_lab_contextuality_dag.png]] | `MAIN` | Screenshot | 150,423 B |
| [[Files/Documentation/screenshots/12_sia_logic_lab_state_algebra_tree.png|docs/screenshots/12_sia_logic_lab_state_algebra_tree.png]] | `MAIN` | Screenshot | 159,692 B |
| [[Files/Documentation/screenshots/13_agents_pipeline_runtime.png|docs/screenshots/13_agents_pipeline_runtime.png]] | `MAIN` | Screenshot | 213,734 B |
| [[Files/Documentation/screenshots/14_agents_pipeline_findings_drawer.png|docs/screenshots/14_agents_pipeline_findings_drawer.png]] | `MAIN` | Screenshot | 281,426 B |
| [[Files/Documentation/screenshots/15_agents_pipeline_target_archetypes.png|docs/screenshots/15_agents_pipeline_target_archetypes.png]] | `MAIN` | Screenshot | 234,689 B |
| [[Files/Documentation/screenshots/16_agents_pipeline_topology.png|docs/screenshots/16_agents_pipeline_topology.png]] | `MAIN` | Screenshot | 174,413 B |
| [[Files/Documentation/screenshots/17_replay_audit_verifier.png|docs/screenshots/17_replay_audit_verifier.png]] | `MAIN` | Screenshot | 176,247 B |
| [[Files/Documentation/screenshots/18_replay_audit_as_of_query.png|docs/screenshots/18_replay_audit_as_of_query.png]] | `MAIN` | Screenshot | 177,335 B |
| [[Files/Documentation/screenshots/19_replay_audit_scenarios_lab.png|docs/screenshots/19_replay_audit_scenarios_lab.png]] | `MAIN` | Screenshot | 178,008 B |
| [[Files/Documentation/screenshots/20_historical_abu_dhabi_controversy.png|docs/screenshots/20_historical_abu_dhabi_controversy.png]] | `MAIN` | Screenshot | 227,019 B |
| [[Files/Documentation/screenshots/21_historical_silverstone_replay.png|docs/screenshots/21_historical_silverstone_replay.png]] | `MAIN` | Screenshot | 228,322 B |
| [[Files/Documentation/screenshots/22_preview_suzuka_empty_state.png|docs/screenshots/22_preview_suzuka_empty_state.png]] | `MAIN` | Screenshot | 246,583 B |
| [[Files/Redundant/verified_duplicate_assets/docs_screenshots_top10/01_trackside_mission_control.png|redundant/verified_duplicate_assets/docs_screenshots_top10/01_trackside_mission_control.png]] | `REDUNDANT` | Screenshot | 219,253 B |
| [[Files/Redundant/verified_duplicate_assets/docs_screenshots_top10/02_driver_telemetry_modal.png|redundant/verified_duplicate_assets/docs_screenshots_top10/02_driver_telemetry_modal.png]] | `REDUNDANT` | Screenshot | 288,192 B |
| [[Files/Redundant/verified_duplicate_assets/docs_screenshots_top10/03_trackside_consequence_feed.png|redundant/verified_duplicate_assets/docs_screenshots_top10/03_trackside_consequence_feed.png]] | `REDUNDANT` | Screenshot | 169,943 B |
| [[Files/Redundant/verified_duplicate_assets/docs_screenshots_top10/04_integrity_board_matrix.png|redundant/verified_duplicate_assets/docs_screenshots_top10/04_integrity_board_matrix.png]] | `REDUNDANT` | Screenshot | 190,778 B |
| [[Files/Redundant/verified_duplicate_assets/docs_screenshots_top10/05_decision_inspector_atoms.png|redundant/verified_duplicate_assets/docs_screenshots_top10/05_decision_inspector_atoms.png]] | `REDUNDANT` | Screenshot | 377,007 B |
| [[Files/Redundant/verified_duplicate_assets/docs_screenshots_top10/06_decision_inspector_crypto_revisions.png|redundant/verified_duplicate_assets/docs_screenshots_top10/06_decision_inspector_crypto_revisions.png]] | `REDUNDANT` | Screenshot | 365,108 B |
| [[Files/Redundant/verified_duplicate_assets/docs_screenshots_top10/07_sia_logic_lab_superposition.png|redundant/verified_duplicate_assets/docs_screenshots_top10/07_sia_logic_lab_superposition.png]] | `REDUNDANT` | Screenshot | 169,217 B |
| [[Files/Redundant/verified_duplicate_assets/docs_screenshots_top10/08_sia_logic_lab_entanglement_graph.png|redundant/verified_duplicate_assets/docs_screenshots_top10/08_sia_logic_lab_entanglement_graph.png]] | `REDUNDANT` | Screenshot | 171,798 B |
| [[Files/Redundant/verified_duplicate_assets/docs_screenshots_top10/09_agents_pipeline_runtime.png|redundant/verified_duplicate_assets/docs_screenshots_top10/09_agents_pipeline_runtime.png]] | `REDUNDANT` | Screenshot | 213,734 B |
| [[Files/Redundant/verified_duplicate_assets/docs_screenshots_top10/10_replay_audit_verifier.png|redundant/verified_duplicate_assets/docs_screenshots_top10/10_replay_audit_verifier.png]] | `REDUNDANT` | Screenshot | 176,247 B |
| [[Files/Documentation/validation/VALIDATION_AND_BENCHMARKS.md|docs/validation/VALIDATION_AND_BENCHMARKS.md]] | `MAIN` | Documentation | 21,413 B |
| [[Files/Root/pyrightconfig.json|pyrightconfig.json]] | `MAIN` | Root Config | 91 B |
| [[Files/Root/pytest.ini|pytest.ini]] | `MAIN` | Root Config | 158 B |
| [[Files/Root/README.md|README.md]] | `MAIN` | Documentation | 6,846 B |
| [[Files/Legacy/historical_documents/ARCHITECTURE.md|legacy/historical_documents/ARCHITECTURE.md]] | `LEGACY` | Historical Doc | 8,843 B |
| [[Files/Legacy/historical_documents/AUDIT.md|legacy/historical_documents/AUDIT.md]] | `LEGACY` | Historical Doc | 14,509 B |
| [[Files/Legacy/historical_documents/COMPREHENSIVE_SYSTEM_AUDIT_2026.md|legacy/historical_documents/COMPREHENSIVE_SYSTEM_AUDIT_2026.md]] | `LEGACY` | Historical Doc | 62,082 B |
| [[Files/Legacy/historical_documents/DATA_SOURCING_ASSESSMENT.md|legacy/historical_documents/DATA_SOURCING_ASSESSMENT.md]] | `LEGACY` | Historical Doc | 8,238 B |
| [[Files/Legacy/historical_documents/DECISION_LOG.md|legacy/historical_documents/DECISION_LOG.md]] | `LEGACY` | Historical Doc | 11,337 B |
| [[Files/Legacy/historical_documents/F1_CONTROVERSY_CORPUS.md|legacy/historical_documents/F1_CONTROVERSY_CORPUS.md]] | `LEGACY` | Historical Doc | 28,879 B |
| [[Files/Legacy/historical_documents/F1_SCIENTIFIC_METHODOLOGY.md|legacy/historical_documents/F1_SCIENTIFIC_METHODOLOGY.md]] | `LEGACY` | Historical Doc | 5,730 B |
| [[Files/Legacy/historical_documents/HISTORY.md|legacy/historical_documents/HISTORY.md]] | `LEGACY` | Historical Doc | 15,547 B |
| [[Files/Legacy/historical_documents/INDEX.md|legacy/historical_documents/INDEX.md]] | `LEGACY` | Historical Doc | 1,376 B |
| [[Files/Legacy/historical_documents/KAFKA_AND_FLINK_ARCHITECTURE.md|legacy/historical_documents/KAFKA_AND_FLINK_ARCHITECTURE.md]] | `LEGACY` | Historical Doc | 5,752 B |
| [[Files/Legacy/historical_documents/PHASE_H_BASELINE.md|legacy/historical_documents/PHASE_H_BASELINE.md]] | `LEGACY` | Historical Doc | 6,856 B |
| [[Files/Legacy/historical_documents/PHASE_H_BENCHMARK_RECONCILIATION.md|legacy/historical_documents/PHASE_H_BENCHMARK_RECONCILIATION.md]] | `LEGACY` | Historical Doc | 13,920 B |
| [[Files/Legacy/historical_documents/PHASE_H_FINAL_VERIFICATION_REPORT.md|legacy/historical_documents/PHASE_H_FINAL_VERIFICATION_REPORT.md]] | `LEGACY` | Historical Doc | 11,585 B |
| [[Files/Legacy/historical_documents/PHASE_H_KAFKA_FLINK_VERIFICATION.md|legacy/historical_documents/PHASE_H_KAFKA_FLINK_VERIFICATION.md]] | `LEGACY` | Historical Doc | 10,637 B |
| [[Files/Legacy/historical_documents/PHASE_H_SCIENTIFIC_FRONTEND_PATENT.md|legacy/historical_documents/PHASE_H_SCIENTIFIC_FRONTEND_PATENT.md]] | `LEGACY` | Historical Doc | 16,151 B |
| [[Files/Legacy/historical_documents/PHASE_H_SIA_VERIFICATION.md|legacy/historical_documents/PHASE_H_SIA_VERIFICATION.md]] | `LEGACY` | Historical Doc | 6,566 B |
| [[Files/Legacy/historical_documents/PHASE_H_TEST_RESULTS.md|legacy/historical_documents/PHASE_H_TEST_RESULTS.md]] | `LEGACY` | Historical Doc | 11,457 B |
| [[Files/Legacy/historical_documents/PULSE_BASELINE_VALIDATION.md|legacy/historical_documents/PULSE_BASELINE_VALIDATION.md]] | `LEGACY` | Historical Doc | 15,754 B |
| [[Files/Legacy/historical_documents/README.md|legacy/historical_documents/README.md]] | `LEGACY` | Historical Doc | 3,713 B |
| [[Files/Legacy/historical_documents/RESEARCH_AND_PRIOR_ART.md|legacy/historical_documents/RESEARCH_AND_PRIOR_ART.md]] | `LEGACY` | Historical Doc | 11,025 B |
| [[Files/Legacy/historical_documents/ROADMAP.md|legacy/historical_documents/ROADMAP.md]] | `LEGACY` | Historical Doc | 4,452 B |
| [[Files/Legacy/historical_documents/SIA_INTEGRITY_ENGINE.md|legacy/historical_documents/SIA_INTEGRITY_ENGINE.md]] | `LEGACY` | Historical Doc | 4,672 B |
| [[Files/Legacy/historical_documents/TOP10_REPORT_SCREENSHOTS.md|legacy/historical_documents/TOP10_REPORT_SCREENSHOTS.md]] | `LEGACY` | Historical Doc | 10,954 B |
| [[Files/Legacy/historical_documents/UI_SCREENSHOTS.md|legacy/historical_documents/UI_SCREENSHOTS.md]] | `LEGACY` | Historical Doc | 18,711 B |
| [[Files/Legacy/historical_documents/VALIDATION_AND_BENCHMARKS.md|legacy/historical_documents/VALIDATION_AND_BENCHMARKS.md]] | `LEGACY` | Historical Doc | 6,144 B |
| [[Files/Redundant/verified_duplicate_assets/screenshots/01_trackside_mission_control.png|redundant/verified_duplicate_assets/screenshots/01_trackside_mission_control.png]] | `REDUNDANT` | Screenshot | 219,253 B |
| [[Files/Redundant/verified_duplicate_assets/screenshots/02_trackside_tactical_drawer.png|redundant/verified_duplicate_assets/screenshots/02_trackside_tactical_drawer.png]] | `REDUNDANT` | Screenshot | 228,599 B |
| [[Files/Redundant/verified_duplicate_assets/screenshots/03_trackside_consequence_feed.png|redundant/verified_duplicate_assets/screenshots/03_trackside_consequence_feed.png]] | `REDUNDANT` | Screenshot | 169,943 B |
| [[Files/Redundant/verified_duplicate_assets/screenshots/04_driver_telemetry_modal.png|redundant/verified_duplicate_assets/screenshots/04_driver_telemetry_modal.png]] | `REDUNDANT` | Screenshot | 288,192 B |
| [[Files/Redundant/verified_duplicate_assets/screenshots/05_tactical_evidence_drawer.png|redundant/verified_duplicate_assets/screenshots/05_tactical_evidence_drawer.png]] | `REDUNDANT` | Screenshot | 329,672 B |
| [[Files/Redundant/verified_duplicate_assets/screenshots/06_integrity_board_matrix.png|redundant/verified_duplicate_assets/screenshots/06_integrity_board_matrix.png]] | `REDUNDANT` | Screenshot | 190,778 B |
| [[Files/Redundant/verified_duplicate_assets/screenshots/07_decision_inspector_atoms.png|redundant/verified_duplicate_assets/screenshots/07_decision_inspector_atoms.png]] | `REDUNDANT` | Screenshot | 377,007 B |
| [[Files/Redundant/verified_duplicate_assets/screenshots/08_decision_inspector_crypto_revisions.png|redundant/verified_duplicate_assets/screenshots/08_decision_inspector_crypto_revisions.png]] | `REDUNDANT` | Screenshot | 365,108 B |
| [[Files/Redundant/verified_duplicate_assets/screenshots/09_sia_logic_lab_superposition.png|redundant/verified_duplicate_assets/screenshots/09_sia_logic_lab_superposition.png]] | `REDUNDANT` | Screenshot | 169,217 B |
| [[Files/Redundant/verified_duplicate_assets/screenshots/10_sia_logic_lab_entanglement_graph.png|redundant/verified_duplicate_assets/screenshots/10_sia_logic_lab_entanglement_graph.png]] | `REDUNDANT` | Screenshot | 171,798 B |
| [[Files/Redundant/verified_duplicate_assets/screenshots/11_sia_logic_lab_contextuality_dag.png|redundant/verified_duplicate_assets/screenshots/11_sia_logic_lab_contextuality_dag.png]] | `REDUNDANT` | Screenshot | 150,423 B |
| [[Files/Redundant/verified_duplicate_assets/screenshots/12_sia_logic_lab_state_algebra_tree.png|redundant/verified_duplicate_assets/screenshots/12_sia_logic_lab_state_algebra_tree.png]] | `REDUNDANT` | Screenshot | 159,692 B |
| [[Files/Redundant/verified_duplicate_assets/screenshots/13_agents_pipeline_runtime.png|redundant/verified_duplicate_assets/screenshots/13_agents_pipeline_runtime.png]] | `REDUNDANT` | Screenshot | 213,734 B |
| [[Files/Redundant/verified_duplicate_assets/screenshots/14_agents_pipeline_findings_drawer.png|redundant/verified_duplicate_assets/screenshots/14_agents_pipeline_findings_drawer.png]] | `REDUNDANT` | Screenshot | 281,426 B |
| [[Files/Redundant/verified_duplicate_assets/screenshots/15_agents_pipeline_target_archetypes.png|redundant/verified_duplicate_assets/screenshots/15_agents_pipeline_target_archetypes.png]] | `REDUNDANT` | Screenshot | 234,689 B |
| [[Files/Redundant/verified_duplicate_assets/screenshots/16_agents_pipeline_topology.png|redundant/verified_duplicate_assets/screenshots/16_agents_pipeline_topology.png]] | `REDUNDANT` | Screenshot | 174,413 B |
| [[Files/Redundant/verified_duplicate_assets/screenshots/17_replay_audit_verifier.png|redundant/verified_duplicate_assets/screenshots/17_replay_audit_verifier.png]] | `REDUNDANT` | Screenshot | 176,247 B |
| [[Files/Redundant/verified_duplicate_assets/screenshots/18_replay_audit_as_of_query.png|redundant/verified_duplicate_assets/screenshots/18_replay_audit_as_of_query.png]] | `REDUNDANT` | Screenshot | 177,335 B |
| [[Files/Redundant/verified_duplicate_assets/screenshots/19_replay_audit_scenarios_lab.png|redundant/verified_duplicate_assets/screenshots/19_replay_audit_scenarios_lab.png]] | `REDUNDANT` | Screenshot | 178,008 B |
| [[Files/Redundant/verified_duplicate_assets/screenshots/20_historical_abu_dhabi_controversy.png|redundant/verified_duplicate_assets/screenshots/20_historical_abu_dhabi_controversy.png]] | `REDUNDANT` | Screenshot | 227,019 B |
| [[Files/Redundant/verified_duplicate_assets/screenshots/21_historical_silverstone_replay.png|redundant/verified_duplicate_assets/screenshots/21_historical_silverstone_replay.png]] | `REDUNDANT` | Screenshot | 228,322 B |
| [[Files/Redundant/verified_duplicate_assets/screenshots/22_preview_suzuka_empty_state.png|redundant/verified_duplicate_assets/screenshots/22_preview_suzuka_empty_state.png]] | `REDUNDANT` | Screenshot | 246,583 B |
| [[Files/Redundant/verified_duplicate_assets/screenshots/top10/01_trackside_mission_control.png|redundant/verified_duplicate_assets/screenshots/top10/01_trackside_mission_control.png]] | `REDUNDANT` | Screenshot | 219,253 B |
| [[Files/Redundant/verified_duplicate_assets/screenshots/top10/02_driver_telemetry_modal.png|redundant/verified_duplicate_assets/screenshots/top10/02_driver_telemetry_modal.png]] | `REDUNDANT` | Screenshot | 288,192 B |
| [[Files/Redundant/verified_duplicate_assets/screenshots/top10/03_trackside_consequence_feed.png|redundant/verified_duplicate_assets/screenshots/top10/03_trackside_consequence_feed.png]] | `REDUNDANT` | Screenshot | 169,943 B |
| [[Files/Redundant/verified_duplicate_assets/screenshots/top10/04_integrity_board_matrix.png|redundant/verified_duplicate_assets/screenshots/top10/04_integrity_board_matrix.png]] | `REDUNDANT` | Screenshot | 190,778 B |
| [[Files/Redundant/verified_duplicate_assets/screenshots/top10/05_decision_inspector_atoms.png|redundant/verified_duplicate_assets/screenshots/top10/05_decision_inspector_atoms.png]] | `REDUNDANT` | Screenshot | 377,007 B |
| [[Files/Redundant/verified_duplicate_assets/screenshots/top10/06_decision_inspector_crypto_revisions.png|redundant/verified_duplicate_assets/screenshots/top10/06_decision_inspector_crypto_revisions.png]] | `REDUNDANT` | Screenshot | 365,108 B |
| [[Files/Redundant/verified_duplicate_assets/screenshots/top10/07_sia_logic_lab_superposition.png|redundant/verified_duplicate_assets/screenshots/top10/07_sia_logic_lab_superposition.png]] | `REDUNDANT` | Screenshot | 169,217 B |
| [[Files/Redundant/verified_duplicate_assets/screenshots/top10/08_sia_logic_lab_entanglement_graph.png|redundant/verified_duplicate_assets/screenshots/top10/08_sia_logic_lab_entanglement_graph.png]] | `REDUNDANT` | Screenshot | 171,798 B |
| [[Files/Redundant/verified_duplicate_assets/screenshots/top10/09_agents_pipeline_runtime.png|redundant/verified_duplicate_assets/screenshots/top10/09_agents_pipeline_runtime.png]] | `REDUNDANT` | Screenshot | 213,734 B |
| [[Files/Redundant/verified_duplicate_assets/screenshots/top10/10_replay_audit_verifier.png|redundant/verified_duplicate_assets/screenshots/top10/10_replay_audit_verifier.png]] | `REDUNDANT` | Screenshot | 176,247 B |
