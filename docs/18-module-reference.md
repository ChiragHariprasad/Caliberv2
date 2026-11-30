# 18 — Module Reference (file-by-file digest)

> Condensed reference for every active source file. Paths are relative to the repository root. "Tests" lists the main test files that exercise a module. The navigable, linked version of this map is the Obsidian vault ([obsidian-codebase-map/00 Start Here.md](obsidian-codebase-map/00%20Start%20Here.md)).

## 1. Backend — `main/backend/pulse/`

| File | Role | Key symbols | Used by | Tests |
|---|---|---|---|---|
| `__init__.py` | Adds `main/sia_core_v3` to `sys.path` | `__version__ = "0.1.0"` | all imports of `sia_core` | — |
| `config.py` | Settings and security posture | `Settings`, `get_settings`, `validate_security_posture`, `requires_control_auth` | everywhere | `test_phase_j_security.py` |
| `contracts.py` | Pydantic data contracts | `EventEnvelope`, `Finding`, `Assessment`, `Forecast`, `Impact`, enums `RunMode`, `Interpretation`, `FindingStatus`, `CleanAirStatus` | everywhere | `test_contracts.py` |
| `topics.py` | Topic names and raw routing | `RAW_TOPICS`, `NORMALISED_TOPICS`, `AGENT_TOPICS`, `INTELLIGENCE_TOPICS`, `raw_topic_for_event`, `routing_key` | main, agents, replay | — |
| `main.py` | Composition root (lifespan), consumer loop, app factory | `lifespan`, `create_app`, `process_replay_event`, `kafka_consumer_loop` | Uvicorn | `test_replay_processing.py`, `test_phase_h_verification.py` |
| `agents/base.py` | Agent base class + metrics | `BaseAgent`, `AgentExecutionMetrics`, `emit_finding` | all agents | `test_phase10_audit_regressions.py` |
| `agents/event_control.py` | Agent 01 | `EventControlAgent` | main | `test_agents.py`, `test_multi_agent_pipeline.py` |
| `agents/track_state.py` | Agent 02 | `TrackStateAgent` | main | same |
| `agents/vehicle_response.py` | Agent 03 (pace) | `VehicleResponseAgent` | main | `test_phase3_f1_scientific.py`, `test_phase_i_scientific_semantics.py` |
| `agents/tyre_strategy.py` | Agent 04 (tyres, pit window) | `TyreStrategyAgent` | main | same + `test_agents.py` |
| `agents/fusion.py` | Agent 05 | `ConsequenceFusionEngine`, `_detect_conflicts`, `_classify_v2_status` | main, evaluation ablation | `test_fusion.py` |
| `analytics/pace_and_tyre.py` | Statistical models | `RollingCleanAirPaceEstimator`, `FuelCompensatedDegradationModel`, `PitWindowStrategySimulator`, `resolve_clean_air_status`, `normalize_compound` | Agents 03/04, evaluation | scientific tests |
| `analytics/baseline_comparison.py` | 6-baseline evaluation, ablation | `evaluate_all_baselines_on_race`, `run_ablation_study`, `run_full_validation_suite`, `load_fastf1_causal_laps` | `scripts/run_baseline_comparison.py` | `test_baseline_comparison.py` |
| `analytics/generalization_phase_j.py` | 17-race generalisation, bootstrap | `load_openf1_causal_laps`, `cluster_bootstrap_metrics`, `run_extended_generalization_suite` | `scripts/run_phase_j_generalization.py` | `test_baseline_comparison.py` |
| `api/router.py` | REST + SSE | `api_router`, `event_stream`, payload models | app | `test_api.py`, `test_phase4_2_streaming.py` |
| `api/security.py` | Control-plane auth | `require_control_api_key` | POST routes | `test_phase_j_security.py` |
| `circuits/models.py` | Geometry schema | `CircuitGeometry`, `Corner`, `SectorBoundary`, `PitLaneGeometry`, `PositionMode` | catalogue | `test_circuits_and_operations.py` |
| `circuits/catalogue.py` | Load and interpolate geometry | `load_all_circuits`, `get_circuit`, `interpolate_track_position`, `resolve_driver_position` | API | same |
| `circuits/data/*.json` | 11 circuit geometries + audit + README | — | catalogue | same |
| `integrity/contracts.py` | 5 runtime SIA contracts | `load_contracts_for_session`, `get_contract_by_id` | Agent 06 | `test_integrity.py` |
| `integrity/bridge.py` | PULSE↔SIA translation | `DEFAULT_ORIGINS`, `envelope_to_atom`, `extract_scope`, `sia_assessment_to_dict` | Agent 06 | `test_integrity.py` |
| `integrity/agent.py` | Agent 06 | `IntegrityAgent`, `run_lab_scenario`, `set_wal_paused`, `restore_from_wal` | main, router, store | `test_integrity.py`, `test_phase_h_verification.py` |
| `integrity/router.py` | `/api/integrity/*` | `integrity_router` | app | `test_integrity.py` |
| `intelligence/groq_client.py` | LLM client — **unused** | `GroqRaceAnalyst` | none | — |
| `replay/controller.py` | Replay, seek, checkpoints, live start | `ReplayController`, `ReplayStatus`, `get_replay_controller` | API, main | `test_phase4_2_streaming.py`, `test_phase_i_replay_and_durability.py` |
| `replay/processor.py` | Shared processing path | `ReplayEventProcessor` | main | `test_replay_processing.py` |
| `sessions/registry.py` | 13 sessions + provenance overlay | `SESSION_REGISTRY`, `_apply_honest_session_provenance`, `get_session_by_id` | store, controller, API | `test_phase4_2_streaming.py` |
| `simulator/scenarios.py` | 15-event VSC scenario | `build_vsc_scenario`, `create_envelope` | runner, controller | `test_simulator.py` |
| `simulator/runner.py` | Scenario runner | `ScenarioRunner` | API `/runs` | `test_simulator.py` |
| `state/store.py` | In-memory state, SSE, checkpoints | `StateStore`, `get_state_store`, `export_checkpoint`, `_notify_listeners` | everywhere | many |
| `stream/bus.py` | Event bus | `PulseEventBus`, `local_only` | agents, main | `test_replay_processing.py` |
| `stream/kafka_client.py` | Runtime Kafka transport | `KafkaBroker`, `get_kafka_broker` | bus, main | `test_kafka_*` |
| `stream/kafka_io.py` | Topic catalogue, partitioning, producer, DLQ, sink, unused EOS classes, CLI | `build_topic_catalogue`, `DriverSlots`, `CalibreProducer`, `IdempotentVerdictSink`, `TransactionalProcessor` | kafka_client, main | `test_kafka_unit.py`, T1–T10 |
| `stream/normalizer.py` | Python normaliser | `StreamNormalizer` | main | `test_phase4_reliability.py` |
| `stream/projections.py` | Display projection | `RaceStateProjector`, `DRIVER_META` | store | `test_phase3_contracts_and_integration.py`, `test_phase4_part_a_session_entry.py` |
| `stream/flink/client.py` | Flink REST + SQL submit via Docker | `FlinkClient` | manager | `test_phase3_contracts_and_integration.py` |
| `stream/flink/manager.py` | Ensure job running | `FlinkStreamManager.ensure_normalizer_job_running` | main, API | same |
| `stream/flink/jobs/normalizer_job.sql` | Flink SQL job v3 | 9 sources, 5 upsert sinks | manager | `test_phase_h_verification.py` |
| `stream/live_timing.py` | SignalR client + translator | `stream_signalr_forever`, `F1LiveStateHub`, `F1LiveEnvelopeTranslator`, `PUBLIC_STREAMS` | live service, CLI | `test_live_timing_ingestion.py` |
| `stream/live_service.py` | Live ingestion service | `LiveTimingService` | main, API, controller | same |
| `testing/orchestrator.py` | End-to-end verifier | `VerticalSliceVerifier` | `run_e2e.py` | — |
| `testing/run_e2e.py` | E2E CLI | `main` | operator | — |

Packaging: `main/backend/pyproject.toml`, `requirements.txt`, `Dockerfile`, `pyrightconfig.json`, `.env.example` (stale) ([13](13-setup-configuration-operations.md)).

## 2. SIA — `main/sia_core_v3/sia_core/`

| File | Role | Key symbols |
|---|---|---|
| `__init__.py` | Public API, version 3.0.0 | re-exports |
| `algebra.py` | Lattice, superposition sets, timelines | `IntegrityState`, `and_state`, `or_state`, `k_of_n_state`, `set_comb`, `Timeline` |
| `canon.py` | Instants, quantisation, RFC 8785, hashing | `parse_instant`, `fmt_instant`, `jcs`, `sha256_hex`, `sha256_tagged` |
| `timeclass.py` | Typed time and conversions | `TimeClass`, `TypedTime`, `resolve_time` |
| `model.py` | Scopes, origins, atoms, facts, guards, decisions | `ScopeClass`, `OriginRegistry`, `EvidenceAtom`, `make_atom`, `ReferenceFact`, `make_fact`, `GuardFact`, `DecisionInstance` |
| `contract.py` | Contract parsing and validation | `parse_contract`, `validate_contract`, `parse_formula`, `Contract`, `RoleSpec` |
| `ledger.py` | Append-only ledger | `Ledger`, `Admission` |
| `evaluator.py` | Pure evaluation (5 stages) | `evaluate_decision`, `diagnose`, `EngineConfig` |
| `verdict.py` | Revisions, hash chain, bitemporal index, explanation | `Assessment`, `make_record`, `verify_chain`, `BitemporalIndex`, `explain` |
| `engine.py` | Stateful facade | `IntegrityEngine` (`register_contract`, `open_decision`, `admit_*`, `evaluate`, `tick`, `as_of`, `verify`, `void_decision`) |
| `wal.py` | SQLite persistence | `SIAWALStore` (`save_*`, `load_engine`, `sync_engine`, `clear_session`) |
| `calibration.py` | Population bias detector | `estimate_bias` |
| `witnesses.py` | Witness registry (unused by engine) | `get_witness_definition` |

Tests: `main/sia_core_v3/tests/` — `test_core.py` (59), `test_properties.py` (14), `test_formal_invariants.py` (8), `test_sia_durability_and_hardening.py` (5), `test_phase_j_sia_semantics.py` (3), `test_sia_domain_independence.py` (1), `helpers.py`. `demo_scenarios.py` prints scenario explanations.

## 3. CALIBRE core — `main/calibre_core/`

| File | Role |
|---|---|
| `durable.py` | Digests, canonical JSON subset, regimes, time scales, threshold witness, domain pack |
| `archive.py` | `create_bundle`, `verify_manifest` |
| `standalone_verifier.py` | Copied into bundles as `verify_bundle.py` |
| `batch.py` | `BatchProfile` deterministic replay digest |
| `capture_archive.py` | `archive_legacy_capture` |
| `references.py` | `EffectiveReference`, `ReferenceRegistry` |
| `source_pack.py` | `SourcePack`, `f1_reference_source_pack` |
| `admission.py` | LOG v1.0 writer/reader/replay |
| `agents/` | A1–A5 archetypes (`base.py`, `timing.py`, `telemetry.py`, `spatial.py`, `context.py`, `supervisor.py`) |
| `contracts/catalogue.py` | C01–C13 |
| `circuits/geometry.py` | Gates and layouts |
| `kafka_io.py` | Re-export of PULSE Kafka I/O |
| `specs/*.json` | JSON Schemas + conformance vectors |
| `tests/` | 23 functions |

## 4. Frontend — `main/frontend/src/`

| File | Role |
|---|---|
| `main.tsx`, `App.tsx` | Entry; state, SSE wiring, polling, view routing |
| `api.ts`, `api/integrity.ts` | REST/SSE clients |
| `data.ts` | Offline fallback snapshot (hard-coded grid) |
| `types.ts`, `types/calibre.ts` | TypeScript types incl. `PulseView`, `SIAAssessment` |
| `components/TrackMap.tsx` | SVG circuit and animated cars |
| `components/trackside/*` | Participant shelf, tactical drawer |
| `components/ImpactCard.tsx`, `EvidenceDrawer.tsx`, `PitWindowCard.tsx`, `MomentumChart.tsx`, `PulseTimeline.tsx`, `DriverTelemetryModal.tsx`, `ReplayControls.tsx`, `PipelineLabView.tsx`, `icons.tsx` | Trackside and shared pieces |
| `components/live/LiveTimingView.tsx` | Live timing view |
| `components/integrity/*` | Integrity matrix, decision inspector, threshold gauge |
| `components/logic_lab/*` | SIA visualisations |
| `components/agents/AgentsPipelineView.tsx` | Agents and pipeline view |
| `components/replay/ReplayAuditView.tsx` | Verification, as-of, lab scenarios |
| `components/shell/*`, `components/shared/*` | Header, assumptions bar, badges, hash display |
| `styles.css` | All styling |

## 5. Scripts — `main/scripts/`

| Group | Scripts |
|---|---|
| Data acquisition / generation | `acquire_historical_race.py`, `acquire_f1_corpus.py`, `generate_full_race_telemetry.py`, `generate_all_sessions_telemetry.py`, `generate_new_circuits.py`, `check_fastf1_coverage.py` |
| Evaluation | `run_baseline_comparison.py`, `run_phase_j_generalization.py`, `run_f1_scientific_eval.py` |
| Benchmarks | `benchmark_kafka_production.py`, `benchmark_kafka_sustained.py`, `benchmark_phase_j_kafka_sustained.py`, `benchmark_pipeline_latency.py`, `benchmark_phase_i_replay.py`, `benchmark_phase_j_replay.py`, `profile_cold_seek.py` |
| Browser validation (Playwright) | `verify_cockpit_browser.py`, `verify_e2e_streaming_browser.py`, `run_browser_system_validation.py`, `capture_ui_screenshots.py`, `verify_subsecond_smoothness.py`, `verify_suzuka_and_realtime_movement.py` |
| Archive / docs / live | `archive_capture.py`, `check_docs.py` (expects old docs layout), `f1_live_cli.py` |

## 6. Root files

| File | Role |
|---|---|
| `docker-compose.kafka.yml` | 3 Kafka brokers, Kafka UI, Flink JobManager/TaskManager |
| `pytest.ini`, `pyrightconfig.json` | Test and type-check paths |
| `.env.example` | Environment template (names only shown in [13](13-setup-configuration-operations.md)) |
| `f1_live.py`, `f1_ui.py` | Standalone live-timing CLI and mini dashboard |
| `README.md`, `CHANGELOG.md` | Project front page and change log (outside this documentation set) |

## 7. Archives (history only — not the current system)

| Folder | Contents |
|---|---|
| `legacy/historical_documents/` | 25 superseded documents (audits, Phase H reports, older architecture, roadmap) |
| `legacy/historical_results/` | Benchmark runs 1–10, backend reports, SIA demo/test output |
| `legacy/historical_code/frontend_v1_components/` | 7 replaced React components |
| `legacy/archived_scripts/` | Jolpica/FastF1 probes, CSS generators, old browser checks, a Flink test SQL |
| `redundant/` | Byte-identical duplicate captures, screenshots and reports |
| `reports/` | Benchmark JSON, full-race E2E reports, browser-validation screenshots, Phase K audit |
