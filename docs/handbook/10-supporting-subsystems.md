# Supporting Subsystems: Streaming, Replay, Data, and Validation

## Kafka and Flink

**Purpose.** Kafka decouples raw source publication from normalized-event consumption; Flink supplies the Kafka-mode SQL normalizer. `pulse.topics` names the raw, normalized, agent and intelligence topic families, while `stream/kafka_io.py` supplies producer/topic mechanics and `stream/kafka_client.py` owns client lifecycle.

**Execution.** In KAFKA mode, `main.py` starts the broker, asks `FlinkStreamManager.ensure_normalizer_job_running()` to submit the SQL job if the cluster is reachable, and runs a consumer group over normalized topics. The Flink job is a real path only when its cluster is up. Otherwise the normalizer subscribers installed by `main.py` remain the Python fallback. In MEMORY mode, `PulseEventBus` calls subscribed handlers locally.

**Persistence and failure.** The Kafka consumer disables automatic commits, writes processed coordinates to `IdempotentVerdictSink`, then commits collected offsets. Bad records go to `pulse.dlq`; tombstones/stale or retired run messages are safely advanced. Tests: `test_kafka_unit.py`, `test_kafka_integration_t1_t10.py`, `test_phase_h_verification.py`, `test_phase4_reliability.py`.

**Remember.** Kafka/Flink are transport/normalisation infrastructure, not an alternative agent implementation.

## Replay and simulator

**Purpose.** `ReplayController` owns selected session/capture, cursor, run ID, speed, pause/resume/reset, checkpoints and seek; `ReplayEventProcessor` ensures normal playback and reconstruction use the same canonical processing rules. `ScenarioRunner` is a separate deterministic VSC drill.

**Inputs/outputs.** JSONL envelopes from a registered capture become normalized events and then projections/findings/assessments. A replay status/cursor is surfaced through the API and SSE. Checkpoints are reconstruction aids; they are not a brokered source of truth.

**Failure and tests.** Invalid event processing fails a run; checkpoint corruption has cold-replay fallback; local seek must not publish duplicate raw/finding records. Tests: `test_replay_processing.py`, `test_phase4_2_streaming.py`, `test_phase6_replay_and_api_isolation.py`, `test_phase_i_replay_and_durability.py`, `test_simulator.py`.

## Live timing acquisition

**Purpose.** `live_timing.py` parses/merges SignalR Core and legacy frames, while `live_service.py` supervises the connection and emits translated envelopes. It is an explicit `RunMode.LIVE` source, separate from acquisition scripts/caches.

**Provenance.** It is public SignalR-derived timing material. Optional compressed/telemetry streams have their own gate. Documentation must not describe it as a paywall bypass or independent official sensor access.

**Failure and tests.** Connection/retry/translation failures are service lifecycle concerns and partial state is possible. `test_live_timing_ingestion.py` covers parsers, delta merge, circuit mapping, PULSE/SIA delivery, and live endpoints.

## Data, circuits, and provenance

`captures/` holds canonical replay bundles. `data/f1_corpus/` holds a manifest/checksum-backed historical corpus. `data/openf1_cache/` and FastF1 cache material support evaluation, not live runtime truth. Circuit geometry is loaded from `pulse/circuits/data/*.json` via the catalogue. `sessions/registry.py` joins available session/capture/circuit metadata, including no-data previews and the live session.

The key policy is declared provenance. A capture manifest can say LAB/hybrid/synthetic; PULSE should preserve that label through UI/state rather than silently elevate it. Tests for acquisition provenance and circuits establish this behavior.

## State/API/SSE

`RaceStateProjector` derives race-facing state. `StateStore` manages the current session/run, dedupe sets, findings/assessments, listeners and SSE sequence/history. It is a low-latency read model, not the durable ledger. `api/router.py` maps that state and controllers into FastAPI endpoint shapes; `integrity/router.py` maps the SIA inspector.

Failures are scoped: listener capacity is bounded by `PULSE_MAX_SSE_LISTENERS`; an isolated handler exception is logged; state/replay reset retires runs to prevent stale event contamination. Tests in the API, phase 4, phase 6 and phase 10 suites cover endpoint and SSE isolation/dedup behavior.

## Subsystem map

| Concern | Primary source | Written companion |
|---|---|---|
| Stream bus/normalizer | `pulse/stream/bus.py`, `normalizer.py` | [Runtime](02-runtime-and-data-flow.md), [Kafka vault note](<../obsidian-codebase-map/Subsystems/Kafka Pipeline.md>) |
| Kafka/Flink | `pulse/stream/kafka_*.py`, `flink/*`, compose | [Kafka](<../obsidian-codebase-map/Subsystems/Kafka Pipeline.md>), [Flink](<../obsidian-codebase-map/Subsystems/Flink Processing.md>) |
| Replay | `pulse/replay/*` | [Replay vault note](<../obsidian-codebase-map/Subsystems/Replay Architecture.md>) |
| Live | `pulse/stream/live_*.py` | [Data-acquisition vault note](<../obsidian-codebase-map/Subsystems/Data Acquisition & Captures.md>) |
| Data/circuits | `sessions/*`, `circuits/*`, manifests | [Dataset lineage](<../obsidian-codebase-map/07 - Dataset Lineage.md>), [circuits](<../obsidian-codebase-map/Subsystems/Circuits & Track Geometry.md>) |
| Validation | `main/*/tests`, reports | [Validation](08-validation-and-evidence.md), [testing vault note](<../obsidian-codebase-map/Subsystems/Verification & Testing.md>) |
