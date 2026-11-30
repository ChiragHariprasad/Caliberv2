# Architectural Decisions and Trade-offs

This chapter is a decision record reconstructed from current implementation and Git diffs. It deliberately separates documented facts from engineering interpretation. The repository has no single complete ADR collection that records every rejected alternative; where original intent is missing, the conclusion is labelled **interpretation** rather than retroactively attributed to a project owner. [C-HIST-01, C-HIST-03, E-OPEN-01]

## ADR-01 — Canonical typed event envelopes

| Dimension | Record |
|---|---|
| Problem | Inputs from simulation, capture replay, and live translation need a shared way to carry identity, source, time, run/session, subject, payload, and quality. |
| Chosen solution | Pydantic `EventEnvelope` models plus raw and normalised topic families; `StreamNormalizer` validates and routes. [A-PULSE-02, A-PULSE-03] |
| Why it makes sense | **Interpretation:** a common envelope keeps later components from parsing source-specific shapes and preserves provenance/time context. |
| Alternatives | Let each agent parse provider payloads; use untyped dictionaries; create a new direct path for each source. |
| Trade-off | Versioning and validation work are required; default/unknown routing needs review. |
| Evidence | Present model/router implementation and tests, not a written original alternative analysis. [A-PULSE-02, B-PIPE-01] |

## ADR-02 — Local pipeline plus optional Kafka/Flink

| Dimension | Record |
|---|---|
| Problem | The system needs deterministic local/replay use and a brokered streaming mode. |
| Chosen solution | In-process bus/Python normaliser for memory/simulator/local paths; Kafka raw/normalised transport and an optional Flink normaliser for KAFKA mode. [A-PULSE-01, A-KAFKA-03] |
| Why it makes sense | **Interpretation:** this preserves developer/test/replay accessibility while providing a more operational transport option. |
| Alternatives | Kafka/Flink mandatory everywhere; no brokered mode; separate pipelines for replay and live. |
| Costs | Parity, duplicate semantics, fallback state, and environment-specific guarantees must be maintained. |
| Status | Implemented. Whether a cluster is currently deployed/healthy remains environment-specific. [E-OPEN-02] |

## ADR-03 — Specialist deterministic agents followed by fusion

| Dimension | Record |
|---|---|
| Problem | Event control, track state, vehicle response, tyre strategy, and evidence integrity use different inputs/state windows. |
| Chosen solution | Agents 01–04 and 06 emit findings; Agent 05 receives findings and emits fused assessments. [A-PULSE-01, A-PULSE-07] |
| Why it makes sense | **Interpretation:** bounded specialist state and a visible confirmation gate make missing/conflicting evidence diagnosable. |
| Alternatives | One reducer/service; stateless rules; remote/LLM agents. |
| Costs | More topics, reset logic, sequencing, metrics, and correlation logic. |
| Evidence | Explicit subscriptions/classes/tests; no current active LLM agent is wired. [A-PULSE-01, B-PIPE-01] |

## ADR-04 — SIA as a decision-integrity kernel, not an analytics engine

| Dimension | Record |
|---|---|
| Problem | An analytical result can be based on stale, conflicting, wrong-scope, or later-revised evidence. |
| Chosen solution | Keep a reusable SIA Core v3 with contracts, typed scope/time, four-state algebra, witnesses, bitemporal revisions, and optional WAL; adapt it via Agent 06. [A-SIA-01, A-SIA-02, A-SIA-03, A-PULSE-08] |
| Why it makes sense | The code can preserve uncertainty/explanation rather than a binary or undifferentiated score. |
| Alternatives | Boolean checks, a scalar confidence score, or ad hoc checks inside each agent. |
| Costs | Contract authoring, scope/time policy, revision/finality semantics, and a separate terminology layer. |
| Caveat | Integrity status is not a claim about tactical truth. |

## ADR-05 — SQLite WAL for SIA and consumer idempotency

| Dimension | Record |
|---|---|
| Problem | Preserve SIA evidence/revisions and avoid applying a consumed broker coordinate repeatedly. |
| Chosen solution | Session-partitioned `SIAWALStore` and a separate `IdempotentVerdictSink` coordinate database. [A-SIA-04, A-KAFKA-02] |
| Why it makes sense | **Interpretation:** embedded SQLite is simple to deploy with a local/research/replay footprint and supports recovery/inspectability. |
| Alternatives | One external transactional store; no persistence; event-sourcing all PULSE projections. |
| Costs | Two database concepts, local filesystem operations, and no documented cluster-scale/backup design. |
| Status | Implementation supported; deployment/recovery policy beyond code/tests unknown. [E-OPEN-02] |

## ADR-06 — Replay uses fresh run namespaces and local-only reconstruction

| Dimension | Record |
|---|---|
| Problem | Users need seekable historical analysis without duplicated publication or contamination from prior runs. |
| Chosen solution | `ReplayController` clones source envelopes into a new run ID, retires old runs, checkpoints selected state, and calls processor with `publish=False` during seek under `bus.local_only()`. [A-PULSE-05, A-PULSE-01] |
| Why it makes sense | It separates reconstruction from new source ingestion. |
| Alternatives | Mutate current state in place; always replay through Kafka; duplicate a separate analytics code path. |
| Costs | Checkpoint consistency/reset scope and cold-seek performance must be maintained. |
| Evidence | Controller/main code and replay tests. [B-REPLAY-01] |

## ADR-07 — CALIBRE remains adjacent to PULSE

| Dimension | Record |
|---|---|
| Problem | Offline provenance/archive/conformance needs do not have the same lifecycle as a live HTTP service. |
| Chosen solution | Separate `main/calibre_core` package with bundles/admission/reference/archetype contracts; limited compatibility re-export toward PULSE Kafka I/O. [A-CAL-01, A-CAL-02, A-CAL-03] |
| Why it makes sense | **Interpretation:** portability and standalone verification without hot-path service coupling. |
| Alternatives | Put everything in PULSE; external artifact service; raw files only. |
| Costs | Overlapping vocabulary and potential ownership confusion. |
| Evidence | Package import/wiring topology; original rationale unknown. [E-OPEN-01] |

## ADR-08 — REST snapshot plus SSE updates

| Dimension | Record |
|---|---|
| Problem | The cockpit needs first-load state and low-latency updates while maintaining degraded/offline behaviour. |
| Chosen solution | `/api/snapshot` with focused fallback reads; `/api/stream` typed SSE; client polling for integrity data. [A-FE-01, A-PULSE-06] |
| Why it makes sense | **Interpretation:** supports resilient initial rendering while avoiding a client-side replica of the backend pipeline. |
| Alternatives | Poll every slice; WebSockets only; server-rendered UI. |
| Costs | Merge/reconnect/freshness complexity and an incomplete end-user auth story. |

## Decision hygiene for future changes

For every significant new architecture change, write down: problem, non-goals, source/test/history evidence, alternatives honestly considered, chosen boundary, failure/rollback model, persistence impact, observable metrics, and tests. Add a reference to the evidence ledger once the code exists. This prevents future owners from having to infer critical rationale entirely from diffs.
