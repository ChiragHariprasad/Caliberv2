# Complete System Architecture

This chapter answers the ownership question: **what must cooperate for PULSE to produce an inspectable analytical view of a race, and what is merely adjacent tooling?** The short answer is that PULSE is the running application; SIA is a library-backed integrity subsystem inside that application; CALIBRE is a separate, offline-friendly provenance and conformance toolkit. That distinction is the foundation for every operational and architectural decision below. [A-PULSE-01, A-SIA-03, A-CAL-02]

## System in one page

```mermaid
flowchart LR
  Source[Capture, simulator, or live SignalR] --> Ingress[PULSE ingress]
  Ingress -->|Kafka mode| Raw[pulse.raw.*]
  Raw --> Flink[Optional Flink normaliser]
  Ingress -->|memory/simulator or seek| Norm[Python StreamNormalizer]
  Flink --> NTopic[pulse.norm.*]
  Norm --> Dispatch[normalised handlers]
  NTopic --> Dispatch
  Dispatch --> Agents[Agents 01–04 and 06]
  Agents --> Fusion[Agent 05 fusion]
  Agents --> SIA[SIA engine + optional SQLite WAL]
  Fusion --> Store[StateStore: live projection]
  SIA --> Store
  Store --> API[FastAPI REST + SSE]
  API --> UI[React cockpit]
  Archive[CALIBRE: archive, provenance, conformance] -.offline/reusable.-> Source
```

The solid arrows are present PULSE execution paths. The dashed CALIBRE relationship is deliberately not a FastAPI runtime dependency: CALIBRE helps package, verify, and replay evidence artifacts, while PULSE owns the web-service lifecycle and dashboard projection. [A-PULSE-01, A-CAL-01, A-CAL-02]

## Architectural layers and ownership boundaries

| Layer | Owned component | Responsibilities | Boundary it must respect |
|---|---|---|---|
| Source/provenance | captures, simulation, live translator, corpus metadata | Produce or describe events and their source regime. | A provider claim or cache is not automatically independent corroboration. |
| Ingress/normalisation | PULSE `ReplayEventProcessor`, `StreamNormalizer`, optional Flink | Validate envelopes, choose canonical topic, prevent local duplicates. | Does not decide race strategy or integrity verdicts. |
| Domain reasoning | PULSE Agents 01–05 | Turn specific event families into findings and bounded fused assessments. | Findings are not durable proof; they have uncertainty and may be insufficient. |
| Integrity | PULSE Agent 06 + SIA Core v3 | Translate compatible evidence into declared decision contracts and revisioned integrity assessments. | Integrity state does not say a tactical prediction is true or desirable. |
| Operational projection | PULSE `StateStore` | Hold current session/read models, run isolation, histories, listener queues. | It is intentionally not the durable event archive. |
| Serving/presentation | FastAPI router, SSE, React | Expose snapshots, controls, detailed views, and reconnect/fallback behaviour. | UI fallbacks are not data provenance. |
| Durable/offline support | SIA SQLite WAL; PULSE coordinate SQLite; CALIBRE bundles/logs | Persist different kinds of state or make artifacts portable. | The three stores solve different problems and must not be conflated. |

## Essential, optional, and historical elements

**Essential to the in-process PULSE path.** The FastAPI lifespan builds `Settings`, the bus, normaliser, `StateStore`, replay controller, live service, six agents, topic handlers, finding/fusion handler, and assessment recorder. An event therefore has a working local path without a Kafka cluster: raw input → `StreamNormalizer` → normalised handler → agents/fusion → state store → API/SSE. [A-PULSE-01, A-PULSE-03]

**Optional infrastructure.** `transport_mode=KAFKA` changes ingress/transport. PULSE starts a broker client, checks/attempts to deploy the Flink normaliser, and consumes normalised Kafka streams. If Flink is unavailable and `flink_required` is false, it explicitly falls back to Python normalisation; if Kafka itself is mandatory and unavailable, startup fails. Kafka and Flink are therefore implemented operational modes, not prerequisites for unit-level local execution. [A-PULSE-01, A-KAFKA-01, A-KAFKA-03]

**Optional durability.** Supplying `sia_wal_path` gives Agent 06 an `SIAWALStore`; without it SIA remains an in-memory evaluation engine. In Kafka mode `data/pulse_verdicts.sqlite` is separately used to remember consumed `(topic, partition, offset)` coordinates before the consumer commits offsets. Neither store is the dashboard's `StateStore`. [A-PULSE-01, A-SIA-04, A-KAFKA-02]

**Present but not on the critical path.** The Groq client wrapper is code in the repository, but the normal runtime wiring described in `pulse.main.lifespan` constructs no Groq agent. Similarly, CALIBRE contains its own A1–A5 archetypes and C01–C13 contracts; PULSE starts its own agents under `main/backend/pulse/agents`. These may be useful tools, but are not evidence of a single universal runtime. [A-PULSE-01, A-CAL-03]

**Historical.** Relocation maps, prior reports, generated vault file notes, old benchmark runs, and commit narratives explain how the repository got here. They must be read as dated evidence. A snapshot count in the vault is not an API contract or a promise about a fresh checkout. [C-HIST-05]

## The two key interface types

The runtime has three levels of meaning:

1. An `EventEnvelope` is an observed/derived input with identity, source, session/run, time, subject, payload, and quality/provenance fields.
2. A `Finding` is one specialist agent's domain-level result. It carries an agent ID, trigger event, subject, interpretation, result, uncertainty, status, and evidence references.
3. An `Assessment` is PULSE fusion's higher-level analytical output. A SIA `Assessment` is a different record type inside the integrity kernel; Agent 06 converts the latter into a PULSE `Finding` when it changes. [A-PULSE-02, A-PULSE-08]

That last distinction is easy to lose: the word *assessment* exists at two layers. PULSE analytical assessments answer “what is the bounded operational consequence?” SIA assessments answer “what is the integrity condition of this contract-bound decision as of knowledge time K?” Fusion can use integrity findings as a guardrail, but it is not a semantic alias for SIA. [A-PULSE-07, A-PULSE-08]

## Why this shape is defensible—and its costs

**Interpretation, not a recorded rationale:** splitting input, specialist reasoning, integrity, projection, and UI makes it possible to represent a partial or suspect path instead of hiding it behind one dashboard number. The code reflects that split through separate models, topic handlers, agents, and storage roles. [D-ARCH-02]

The costs are real. An owner must reason about duplicate IDs at the normaliser, Kafka coordinate idempotency, replay-run retirement, specialist reset state, fusion windows, SIA scope/time/finality, and UI reconnection. A monolithic service would reduce visible moving pieces but make it harder to show where a conclusion became uncertain. The correct maintenance question is therefore not “can this be simplified?” but “which boundary is doing useful semantic work, and which is accidental ceremony?”

## A worked architecture example

Imagine a `LAP_COMPLETED` envelope from a historical capture. The replay controller assigns it a fresh replay-run namespace; `ReplayEventProcessor` selects its key and, in a local path, asks `StreamNormalizer` for `pulse.norm.driver_laps.v1`. The normalised driver-lap handler records the event in `StateStore`, then invokes `VehicleResponseAgent` and `IntegrityAgent`. The first may emit a pace/response finding; the second can turn compatible lap evidence and reference facts into a revisioned SIA assessment, then emits an integrity finding if that revision is new. Both findings reach fusion; only a supported combination can become a PULSE analytical assessment. The store updates projections/listeners and API/SSE makes the result visible. [A-PULSE-01, A-PULSE-03, A-PULSE-04, A-PULSE-08]

## Common misconceptions

- **“CALIBRE is the PULSE agent platform.”** No. Its agents and contracts are companion artifacts; PULSE wires a different runtime agent set. [A-PULSE-01, A-CAL-03]
- **“Flink always normalises the stream.”** Only the Kafka/Flink branch does; local/memory paths use the Python normaliser, and the Kafka branch can deliberately use a fallback. [A-PULSE-01, A-PULSE-03]
- **“SQLite makes the whole dashboard durable.”** No. SIA and consumer coordinates can persist, while `StateStore` is an operational in-memory projection. [A-PULSE-06, A-SIA-04, A-KAFKA-02]
- **“An integrity verdict confirms a race prediction.”** No. It evaluates evidence under a declared decision contract. [A-SIA-02, A-PULSE-08]

**After this chapter, an owner should be able to name each layer, say whether it is active/optional/historical, and trace the dependency direction without mistaking a repository neighbor for a live service.**
