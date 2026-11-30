# Evidence Ledger and Reading Rules

This ledger is the handbook's compact chain of custody. It prevents a familiar failure mode in technical documentation: treating a plausible architectural story as if it had been proven. Each chapter cites the identifier that best supports its statements. Read the referenced code when a detail matters to a decision.

## How to use the evidence marks

| Mark | What it establishes | What it does **not** establish |
|---|---|---|
| **A** | Current implementation behaviour or declared configuration. | That the path ran successfully in this checkout or is operated in production. |
| **B** | A test or retained execution report's stated result. | A general reliability, accuracy, or deployment guarantee outside its stated conditions. |
| **C** | What a specific Git diff changed. | The author's motive unless a contemporaneous record explicitly says so. |
| **D** | A reasoned architectural interpretation. | A recorded decision or external fact. |
| **E** | A question the repository cannot resolve. | Permission to fill the gap with a confident guess. |

## Present-system evidence

| ID | Grade | Evidence location | What it supports |
|---|---|---|---|
| A-PULSE-01 | A | `main/backend/pulse/main.py:46-344`, `393-431` | FastAPI lifespan creates settings, event bus, broker, normalizer, state store, replay, six agents, subscriptions, optional Kafka consumer, live service, and performs teardown. |
| A-PULSE-02 | A | `main/backend/pulse/contracts.py:66-224`; `topics.py:51-88` | The runtime's typed `EventEnvelope`, `Finding`, and `Assessment` contracts and its topic/routing-key convention. |
| A-PULSE-03 | A | `main/backend/pulse/stream/normalizer.py:12-71` | Schema validation, event-id de-duplication, and five normalised topic families. |
| A-PULSE-04 | A | `main/backend/pulse/replay/processor.py:19-44` | The single replay processor derives a routing key, optionally publishes raw data, normalises, then dispatches a canonical envelope. |
| A-PULSE-05 | A | `main/backend/pulse/replay/controller.py:31-162`, `393-583` | Replay owns session/capture/run identity, loads JSONL captures or simulation, schedules events, and supports checkpoint-assisted local rebuild. |
| A-PULSE-06 | A | `main/backend/pulse/state/store.py:27-736`; `api/router.py:52-556` | `StateStore` is the operational projection/notification boundary and the router exposes its state and controls through REST/SSE. |
| A-PULSE-07 | A | `main/backend/pulse/agents/base.py`; `event_control.py`, `track_state.py`, `vehicle_response.py`, `tyre_strategy.py`, `fusion.py` | PULSE agents are separately stateful, deterministic Python objects that emit findings; fusion consumes findings after specialist handling. |
| A-PULSE-08 | A | `main/backend/pulse/integrity/agent.py:74-632`; `integrity/bridge.py:51-501`; `integrity/contracts.py:27-317` | Agent 06 maps normalised PULSE evidence to SIA material, admits/evaluates it with event-derived knowledge time, and emits integrity findings only on changed revisions. |
| A-PULSE-09 | A | `main/backend/pulse/stream/live_service.py:24-219`; `live_timing.py:256-1084` | Live ingestion owns SignalR lifecycle, delta/state merging, and translation to envelopes; it is a separate input path from historical replay. |
| A-PULSE-10 | A | `main/backend/pulse/api/security.py:10-22`; `api/router.py:421-556` | Mutation endpoints apply the control-key dependency; this is an operator-control guard, not a complete frontend identity system. |
| A-KAFKA-01 | A | `main/backend/pulse/stream/kafka_io.py:1-322` | Code declares a topic catalogue, replication/minimum-ISR policy, retention/compaction settings, and broker-drift verification. |
| A-KAFKA-02 | A | `main/backend/pulse/stream/kafka_io.py:325-940`; `main.py:215-342` | Producer/consumer configuration, DLQ path, optional transactional processor, SQLite coordinate sink, and manual offset commit after routing/sinking. |
| A-KAFKA-03 | A | `main/backend/pulse/stream/flink/manager.py:14-124`; `stream/flink/jobs/normalizer_job.sql:1-300` | Flink normaliser deployment/checking and a v3 SQL job that reads raw Kafka topics, deduplicates by event ID, and writes normalised upsert-Kafka topics. |
| A-SIA-01 | A | `main/sia_core_v3/sia_core/algebra.py:23-180`; `model.py:21-298`; `timeclass.py:18-98` | The four-state algebra, scope matching, evidence/reference/guard records, and typed-time resolution vocabulary. |
| A-SIA-02 | A | `main/sia_core_v3/sia_core/contract.py:32-368`; `evaluator.py:1-770` | Declarative roles/formula/constraints/fault model and deterministic selection, freshness, agreement, corroboration, timeline, and witness evaluation. |
| A-SIA-03 | A | `main/sia_core_v3/sia_core/engine.py:34-438`; `verdict.py:27-201` | Contract registration, admission, scheduled evaluation, revision/hash chain, bitemporal indexing, finality, quarantine, and explanations. |
| A-SIA-04 | A | `main/sia_core_v3/sia_core/wal.py:34-380` | SQLite WAL schema for contracts, atoms/facts/guards, decisions, assessment revisions, quarantine, and state reconstruction. |
| A-CAL-01 | A | `main/calibre_core/durable.py:21-168`; `source_pack.py:11-103`; `references.py:18-115` | CALIBRE's domain-pack, digest/source-lineage, and effective-reference primitives. |
| A-CAL-02 | A | `main/calibre_core/admission.py:22-224`; `archive.py:20-132`; `batch.py:12-144` | Hash-linked admission log, manifest bundle creation/verification, and deterministic batch replay profile/result types. |
| A-CAL-03 | A | `main/calibre_core/agents/*.py`; `contracts/catalogue.py:16-534`; `kafka_io.py` | A1–A5 and C01–C13 are CALIBRE-side archetypes/catalogue; `kafka_io.py` is a compatibility re-export, not proof that PULSE is built on CALIBRE. |
| A-FE-01 | A | `main/frontend/src/App.tsx:53-503`; `api.ts:1-416`; `types.ts`; `types/calibre.ts` | React holds snapshot/session/circuit/view/integrity state, uses REST snapshot fallback, and applies typed SSE callbacks. |
| A-FE-02 | A | `main/frontend/src/components/**`; `styles.css` | The cockpit’s views are componentized around trackside, replay audit, agents, integrity/logic lab, and live timing surfaces. |

## Test and report evidence

| ID | Grade | Evidence location | What it supports |
|---|---|---|---|
| B-PIPE-01 | B | `main/backend/tests/test_multi_agent_pipeline.py`, `test_agents.py`, `test_fusion.py`, `test_integrity.py` | Unit/integration-level expected routing, specialist/fusion, and integrity-bridge behaviours. |
| B-REPLAY-01 | B | `main/backend/tests/test_replay_processing.py`, `test_phase4_2_streaming.py`, `test_phase6_replay_and_api_isolation.py`, `test_phase_i_replay_and_durability.py` | Replay processing, isolation, seek/reconstruction, and durability behaviours under test inputs. |
| B-LIVE-01 | B | `main/backend/tests/test_live_timing_ingestion.py` | Parser, delta merge, mapping, live endpoint, and pipeline-integration behaviours under test fixtures. |
| B-KAFKA-01 | B | `main/backend/tests/test_kafka_unit.py`, `test_kafka_integration_t1_t10.py`; `reports/benchmarks/phase_j_kafka_sustained.json` | Test/recorded benchmark evidence for defined Kafka cases; external infrastructure is a precondition for integration claims. |
| B-SIA-01 | B | `main/sia_core_v3/tests/test_core.py`, `test_properties.py`, `test_formal_invariants.py`, `test_phase_j_sia_semantics.py`, `test_sia_durability_and_hardening.py` | Kernel unit/property/formal-invariant and WAL/finality behaviours. |
| B-CAL-01 | B | `main/calibre_core/tests/test_agents_and_contracts.py`, `test_durable_platform.py`, `test_historical_scenarios.py` | CALIBRE contracts/archetypes, bundle durability, provenance, and historical-scenario behaviour. |
| B-RESEARCH-01 | B | `reports/benchmarks/baseline_comparison.json`, `ablation_study.json`, `phase_j_generalization.json`; scripts under `main/scripts/` | Recorded evaluations produced by the named scripts; conclusions remain bounded by data and methodology. |
| B-E2E-01 | B | `reports/phase_k_independent_audit/END_TO_END_DEMONSTRATION.md`, `REPRODUCTION_COMMANDS.md`, browser screenshots | Preserved, dated demonstrations/reproduction records—not an assertion about current host state. |

## Historical evidence

| ID | Grade | Commit/diff inspected | What changed |
|---|---|---|---|
| C-HIST-01 | C | `badc07f` through `1d96aa0` (12–13 Nov 2026) | The PULSE backend/API, SIA bridge, agents, stream normaliser, replay controller, frontend surfaces, and a CALIBRE v4 archive boundary entered the codebase in successive changes. |
| C-HIST-02 | C | `ee08714`, `e50ac39`, `3c1c6ed`, `f3c63d4` (13–14 Nov) | Architecture/documentation, integrity bridge/browser validation, compose/circuit updates, and frontend revisions were added/refined. |
| C-HIST-03 | C | `5afd7b9`, `b836b8b`, `a24ff6c`, `f5fbc6a` (26 Nov) | Baselines/ablation, replay/SIA performance and recovery, Kafka/security hardening, and canonical documentation were changed. |
| C-HIST-04 | C | `31a323b`, `c28c88f`, `232f9a3`, `148a6b5`, `fbc05d3` (27 Nov) | Phase J added generalisation/SIA tests, replay boundary work, Kafka/Flink/agent/WAL validation, control security/SSE capacity work, and reconciled records. |
| C-HIST-05 | C | `07283f7`, `d418732`, `240fe45` (29–30 Nov) | Repository/Obsidian reorganisation, live SignalR ingestion and UI changes, then a documentation update. |

## Interpretations and unknowns that must remain labelled

| ID | Grade | Statement |
|---|---|---|
| D-ARCH-01 | D | Separating PULSE runtime from CALIBRE archival tooling appears to reduce live-path coupling, at the cost of duplicated concepts and a less obvious ownership boundary. |
| D-ARCH-02 | D | The specialist-agent design appears intended to make incomplete evidence and domain-specific state explicit before fusion, rather than produce a single opaque result. |
| D-ARCH-03 | D | SQLite WAL is a pragmatic embedded durability choice for the project’s local/research-oriented deployment shape; the repository does not document a database scaling decision record. |
| E-OPEN-01 | E | The original owner’s complete product rationale and rejected technology options are not recoverable from code and commit diffs alone. |
| E-OPEN-02 | E | There is no repository evidence for a deployed production topology, backup/retention policy, provider SLA, or end-user credential lifecycle. |
| E-OPEN-03 | E | A benchmark report cannot establish external scientific validity beyond its inputs, assumptions, and recorded methodology. |

## Worked citation example

“A replay seek reuses the canonical processing path without publishing duplicate source events” is an **A** claim supported by A-PULSE-04 and A-PULSE-05. The exact mechanics are `ReplayController.seek()` (`replay/controller.py:393`) calling its processor with `publish=False`; `main.py:190-213` wraps that work in `bus.local_only()`. The claim does not promise that every external Kafka consumer sees no duplicate under every deployment fault: that would require separately scoped infrastructure evidence.
