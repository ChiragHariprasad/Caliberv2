# Validation, Provenance, and Evidence Discipline

## Test architecture

| Test area | Main test files | What it establishes |
|---|---|---|
| PULSE contracts/API | `test_contracts.py`, `test_api.py`, `test_circuits_and_operations.py` | Schema, routes, projection/control surfaces, circuit behavior |
| Multi-agent/analytics | `test_agents.py`, `test_multi_agent_pipeline.py`, `test_fusion.py`, Phase I/III scientific tests | Routing, specialist outcomes, calibrated/insufficient/conflict behavior |
| Replay/reliability | `test_replay_processing.py`, Phase 4/6/I/H tests | Same canonical path, seek isolation, checkpoints, restart/durability behavior |
| Kafka/Flink | `test_kafka_unit.py`, `test_kafka_integration_t1_t10.py`, Phase H tests | Topic/partition rules and infrastructure-dependent failure/ordering/idempotency cases |
| Live ingestion | `test_live_timing_ingestion.py` | Frame parsing, delta merge, circuit mapping, pipeline integration and endpoints |
| SIA kernel | all `main/sia_core_v3/tests` | Contract semantics, formal properties, durability/finality, domain independence |
| CALIBRE | all `main/calibre_core/tests` | Archive/admission integrity, agents/contracts and historical scenarios |

The repository has recorded collection/result claims in reports and older documentation. This documentation does not re-run or restate those counts as present-tense pass results. Tests may require Python environments, Docker services, captures, or caches; static/infra-dependent tests are not equivalent to a full live race validation.

## Evidence hierarchy

1. Current source, config and tests establish what is implemented.
2. Current manifests establish declared provenance, checksums, and dataset classification.
3. Retained reports establish what a specific historical run reported.
4. Git diffs establish when code/material changed.
5. Documentation/commentary establishes intent only when corroborated or marked as interpretation.

For example, `captures/f1-2023-silverstone-race/capture_manifest.json` declares `LAB`, a hybrid/synthetic classification, and its provider/provenance note. That does not prove it is official F1 telemetry. `data/f1_corpus/corpus_manifest.json` describes a 10-race controversy corpus and provides manifest checksums. It does not make every analytical conclusion independently validated.

## Benchmark interpretation

The root `reports/f1_scientific_eval.json` contains per-race walk-forward metrics and calibrated pit-loss fields; `reports/benchmarks/` contains baseline, ablation, Kafka, replay, and generalisation artifacts. These are useful research evidence, but interpretation must preserve:

- the benchmark's own dataset/provenance regime;
- the model/test version that emitted it;
- whether a result is unit, integration, browser, or infrastructure exercise;
- the baseline definition and leakage controls;
- the absence of a fresh rerun in this documentation pass.

See `docs/METHODOLOGY.md`, `docs/validation/VALIDATION_AND_BENCHMARKS.md`, and phase-K audit reports for the retained detailed material. The handbook is the guide to reading it, not a replacement experiment.

## Validation procedure for documentation changes

This reconstruction uses non-mutating checks: Git-status path inspection, source/import/route/symbol inspection, Git topology/diff statistics, JSON parsing, canvas node/edge checks, and link-target checks. No formatter, migration, data regeneration, cache cleanup, or application-source modification is part of the work.
