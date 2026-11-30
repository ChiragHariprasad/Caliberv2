# 10 — Tests & Verification Matrix

> The count below is a historical static-collection record, not a fresh result from this documentation audit. See [Validation and Evidence](../handbook/08-validation-and-evidence.md) for how to interpret the suite, reports, and provenance claims.

> **Static Pytest Collection (`complete_rewamp` / `d418732`):** **`464` non-T2 items** (`276` `sia_core_v3` + `23` `calibre_core` + `165` `backend` incl. `6` new tests in [[Files/Backend/tests/test_live_timing_ingestion.py|test_live_timing_ingestion.py]]) + **`10` Kafka `T1–T10`** = **`474` total collected items** across `36` test files. *(Historical baselines: `458` post-`07283f7` non-T2; `457+10` Phase J/K pre-move).* See [[Canvas/Test Coverage Graph.canvas]], [[Canvas/Verification and Research Evidence.canvas]], and [[Audit/Test Coverage Map.csv]].

| Test File | Suite | Size | Scope |
|---|---|---|---|
| [[Files/Backend/tests/conftest.py|main/backend/tests/conftest.py]] | `backend` | 534 B | Pytest test fixtures / config |
| [[Files/Backend/tests/test_acquisition_provenance.py|main/backend/tests/test_acquisition_provenance.py]] | `backend` | 2,241 B | Verification of conservative provenance metadata and declared dependencies |
| [[Files/Backend/tests/test_live_timing_ingestion.py|main/backend/tests/test_live_timing_ingestion.py]] | `backend` | 9,598 B | SignalR Core/Legacy frame parsers, `.z` decompression, Lusail route, live service pipeline & `/api/live/*` (`6` tests, added `d418732`) |
| [[Files/Backend/tests/test_agents.py|main/backend/tests/test_agents.py]] | `backend` | 3,302 B |  |
| [[Files/Backend/tests/test_api.py|main/backend/tests/test_api.py]] | `backend` | 5,800 B |  |
| [[Files/Backend/tests/test_baseline_comparison.py|main/backend/tests/test_baseline_comparison.py]] | `backend` | 6,186 B | Regression checks for Priority B baseline comparison and zero-leakage protocol. |
| [[Files/Backend/tests/test_browser_cockpit.py|main/backend/tests/test_browser_cockpit.py]] | `backend` | 1,269 B | Verification of browser cockpit screenshots and UI artifacts. |
| [[Files/Backend/tests/test_circuits_and_operations.py|main/backend/tests/test_circuits_and_operations.py]] | `backend` | 8,479 B |  |
| [[Files/Backend/tests/test_contracts.py|main/backend/tests/test_contracts.py]] | `backend` | 3,453 B |  |
| [[Files/Backend/tests/test_fault_injection.py|main/backend/tests/test_fault_injection.py]] | `backend` | 8,647 B |  |
| [[Files/Backend/tests/test_fusion.py|main/backend/tests/test_fusion.py]] | `backend` | 20,647 B |  |
| [[Files/Backend/tests/test_integrity.py|main/backend/tests/test_integrity.py]] | `backend` | 10,917 B | Tests for SIA Core v3 Integration into PULSE as Agent 6 (IntegrityAgent). |
| [[Files/Backend/tests/test_kafka_integration_t1_t10.py|main/backend/tests/test_kafka_integration_t1_t10.py]] | `backend` | 27,583 B | Phase 9: Comprehensive Integration and Chaos Test Suite (T1 - T10). |
| [[Files/Backend/tests/test_kafka_unit.py|main/backend/tests/test_kafka_unit.py]] | `backend` | 5,277 B | Phase 9: Kafka Unit Test Suite (No Broker Required). |
| [[Files/Backend/tests/test_multi_agent_pipeline.py|main/backend/tests/test_multi_agent_pipeline.py]] | `backend` | 8,875 B |  |
| [[Files/Backend/tests/test_phase10_audit_regressions.py|main/backend/tests/test_phase10_audit_regressions.py]] | `backend` | 5,035 B | Phase X Regression Tests for Confirmed Audit Defects. |
| [[Files/Backend/tests/test_phase3_contracts_and_integration.py|main/backend/tests/test_phase3_contracts_and_integration.py]] | `backend` | 11,959 B |  |
| [[Files/Backend/tests/test_phase3_f1_scientific.py|main/backend/tests/test_phase3_f1_scientific.py]] | `backend` | 10,875 B | Phase 3 Scientific Tests: |
| [[Files/Backend/tests/test_phase4_2_streaming.py|main/backend/tests/test_phase4_2_streaming.py]] | `backend` | 12,730 B | PULSE Phase 4.2 — Automated Streaming Test Suite. |
| [[Files/Backend/tests/test_phase4_part_a_session_entry.py|main/backend/tests/test_phase4_part_a_session_entry.py]] | `backend` | 7,024 B | Unit tests for Phase 4 Part A: Session Entry Verification and Dynamic Grid Handling. |
| [[Files/Backend/tests/test_phase4_reliability.py|main/backend/tests/test_phase4_reliability.py]] | `backend` | 13,506 B |  |
| [[Files/Backend/tests/test_phase6_replay_and_api_isolation.py|main/backend/tests/test_phase6_replay_and_api_isolation.py]] | `backend` | 5,792 B | Phase 6 Tests: |
| [[Files/Backend/tests/test_phase_h_verification.py|main/backend/tests/test_phase_h_verification.py]] | `backend` | 12,756 B | Phase H Targeted Verification & Hardening Tests. |
| [[Files/Backend/tests/test_phase_i_replay_and_durability.py|main/backend/tests/test_phase_i_replay_and_durability.py]] | `backend` | 2,012 B | Priority D regression checks: replay checkpoint corruption fallback, partial WAL recovery, and session isolation. |
| [[Files/Backend/tests/test_phase_i_scientific_semantics.py|main/backend/tests/test_phase_i_scientific_semantics.py]] | `backend` | 6,140 B |  |
| [[Files/Backend/tests/test_phase_j_security.py|main/backend/tests/test_phase_j_security.py]] | `backend` | 9,849 B | Phase J Security Acceptance & Fail-Closed Configuration Tests. |
| [[Files/Backend/tests/test_replay_processing.py|main/backend/tests/test_replay_processing.py]] | `backend` | 7,329 B |  |
| [[Files/Backend/tests/test_simulator.py|main/backend/tests/test_simulator.py]] | `backend` | 1,108 B |  |
| [[Files/CALIBRE/tests/test_agents_and_contracts.py|main/calibre_core/tests/test_agents_and_contracts.py]] | `calibre_core` | 8,446 B | Unit and conformance tests for CALIBRE Specialist Agents (A1-A5) and Contracts (C01-C13). |
| [[Files/CALIBRE/tests/test_durable_platform.py|main/calibre_core/tests/test_durable_platform.py]] | `calibre_core` | 6,187 B |  |
| [[Files/CALIBRE/tests/test_historical_scenarios.py|main/calibre_core/tests/test_historical_scenarios.py]] | `calibre_core` | 12,130 B | Historical Scenario Test Suite for CALIBRE. |
| [[Files/SIA/tests/helpers.py|main/sia_core_v3/tests/helpers.py]] | `sia_core_v3` | 5,472 B | Shared builders for SIA core tests and the scenario demo. |
| [[Files/SIA/tests/test_core.py|main/sia_core_v3/tests/test_core.py]] | `sia_core_v3` | 34,550 B | Unit + scenario tests. Each scenario maps to a failure class from the review of the old engine. |
| [[Files/SIA/tests/test_formal_invariants.py|main/sia_core_v3/tests/test_formal_invariants.py]] | `sia_core_v3` | 16,242 B | Stage 3 (Priority C): Formal lattice, epistemic, invariant, and adversarial checks for SIA Core v3. |
| [[Files/SIA/tests/test_phase_j_sia_semantics.py|main/sia_core_v3/tests/test_phase_j_sia_semantics.py]] | `sia_core_v3` | 11,527 B | Phase J Epistemic, Lattice, Finality & Common-Cause Audit Tests for SIA Core v3. |
| [[Files/SIA/tests/test_properties.py|main/sia_core_v3/tests/test_properties.py]] | `sia_core_v3` | 10,557 B | Property / adversarial tests for the claims the SIA design makes (Phase 4 of the roadmap). |
| [[Files/SIA/tests/test_sia_domain_independence.py|main/sia_core_v3/tests/test_sia_domain_independence.py]] | `sia_core_v3` | 5,176 B | Domain-independent SIA Core v3 verification (Phase 2.6). |
| [[Files/SIA/tests/test_sia_durability_and_hardening.py|main/sia_core_v3/tests/test_sia_durability_and_hardening.py]] | `sia_core_v3` | 9,228 B | Formal verification of SIA Core v3 durability, schema consistency, finality quarantine, and clock determinism. |
