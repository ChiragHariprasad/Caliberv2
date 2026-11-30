# Runtime and Data Lifecycle

The system has a deliberately shared event path: replay, simulator, and live timing all aim to deliver a typed `EventEnvelope` to the same normalised handler family. The transport around that path can differ, but the semantics after normalisation should not. This is the most important execution invariant to retain while changing the system. [A-PULSE-01, A-PULSE-04]

## 1. Startup: the composition root

`uvicorn pulse.main:app` causes FastAPI to enter `lifespan()` (`main/backend/pulse/main.py:46`). It reads settings and validates the control-security posture before composing the runtime. It then obtains the singleton bus/broker/store/runner, selects the transport mode, constructs a `StreamNormalizer`, creates the replay controller, and instantiates agents 01–06. The store registers every agent so the operational views can report their metrics. [A-PULSE-01]

Startup then establishes three chains of subscription:

1. **Raw → normalised.** In non-Kafka mode, raw topics call `raw_event_handler`, which invokes `StreamNormalizer.process()` and republishes its canonical output. In Kafka with a running Flink normaliser, PULSE deliberately does not subscribe that local raw handler; Flink owns that hop. [A-PULSE-01, A-PULSE-03]
2. **Normalised → specialists.** Five handlers validate/record an `EventEnvelope`, then selectively call agents. Race events go to EventControl, TrackState, TyreStrategy, and Integrity; driver laps go to VehicleResponse and Integrity; driver state goes to VehicleResponse, TyreStrategy, and Integrity; track segments go to TrackState and Integrity; tyre stints go to TyreStrategy and Integrity. [A-PULSE-01]
3. **Findings → fusion → projection.** Every agent-topic finding is recorded and offered to `ConsequenceFusionEngine`. Fused `pulse.intelligence.driver_impact.v1` assessments are recorded separately. [A-PULSE-01, A-PULSE-07]

Finally, PULSE injects the canonical event processor into replay and an emitter into live ingestion. This is why those source modes converge later. On shutdown it detaches the live emitter, stops live ingestion, cancels the consumer, pauses active work, closes Agent 06's WAL, closes the coordinate sink, and stops the broker. [A-PULSE-01]

## 2. Canonical event processing

`ReplayEventProcessor.process(envelope, publish)` is compact but architecturally central. It derives a routing key from session/driver/segment. If a raw publisher exists and `publish=True`, it publishes to a raw topic determined by event type. It then normalises the envelope and dispatches the selected normalised topic. A rejection becomes `ReplayProcessingError`; it is not silently treated as a harmless event. [A-PULSE-04]

`StreamNormalizer` first Pydantic-validates the input and maintains an in-memory set of seen event IDs. It rejects schema failures and repeats, then classifies event type into `race_events`, `driver_laps`, `driver_state`, `track_segments`, or `tyre_stints`. Its default for an unlisted event type is the race-events family, so adding event types needs deliberate review rather than assuming a new dedicated stream exists. [A-PULSE-03]

## 3. A local replay walkthrough

1. The client selects a session. `ReplayController` resolves registry metadata and looks for `captures/<capture-or-session>/envelopes.jsonl`; a simulation session can use `build_vsc_scenario()` instead. It creates a new run ID and begins a clean state. [A-PULSE-05]
2. `start()` moves the controller to `RUNNING`; its scheduler takes a source envelope, clones it into the active run namespace, and calls the injected processor with `publish=True`. A normal local run does not need Kafka. [A-PULSE-05, A-PULSE-04]
3. The normalised handler records it in `StateStore`, invokes the relevant agents, then records their findings and any fusion assessment. `StateStore` produces current read models and notified event payloads. [A-PULSE-01, A-PULSE-06]
4. FastAPI exposes a snapshot and focused read endpoints; the React client initially fetches the snapshot and maintains an SSE connection for typed updates. [A-PULSE-06, A-FE-01]

## 4. A brokered live walkthrough

1. `LiveTimingService` connects through its SignalR/translator machinery. `F1LiveStateHub` merges streaming deltas and the translator emits recognised events as envelopes. That envelope is delivered to the same function replay uses. [A-PULSE-09, A-PULSE-01]
2. In a Kafka mode normal live/replay publication goes to `pulse.raw.*`. A running Flink job reads raw topics, deduplicates by `event_id`, and writes the appropriate normalised upsert-Kafka topic. The job is implemented, but it only executes when its cluster is available and selected. [A-PULSE-01, A-KAFKA-03]
3. The backend consumer obtains records from the normalised topics with auto-commit disabled. It filters tombstones, retired/test-only runs, and session mismatches; validates the envelope; checks whether `(topic, partition, offset)` was already handled; routes it; inserts the coordinate; then collects the next offset for commit. An exception produces a DLQ record and still advances the source offset. [A-PULSE-01, A-KAFKA-02]
4. The same agent/fusion/store/API chain then applies. The practical semantics are at-least-once delivery at the input boundary paired with application-level idempotency for the coordinate sink; do not describe this path as universal exactly-once end-to-end without a deployment-specific proof. [A-KAFKA-02]

## 5. Seek is reconstruction, not a second source ingestion

`ReplayController.seek()` calculates a target index from index/lap/elapsed-time input, retires the old run, resets state, then chooses the nearest stored checkpoint or starts cold. It replays source envelopes into a fresh run namespace up to the target. Crucially, the injected PULSE processor receives `publish=False`; `main.py` runs that branch under `bus.local_only()`. This rebuilds agent, projection, and SIA state without deliberately publishing source events/finding output back to external transport. [A-PULSE-05, A-PULSE-01, A-PULSE-04]

This does not mean “seek is free.” The checkpoint interval and maximum checkpoints are explicit controller constants; a seek may still replay a large span after its checkpoint. SIA WAL commits are paused during bulk reconstruction and synced when normal operation resumes, avoiding treating a transient reconstruction path as a stream of new durable observations. [A-PULSE-05, A-PULSE-08]

## Inputs, outputs, state, and failure ownership

| Stage | Input | Output | Durable? | Important failure outcome |
|---|---|---|---|---|
| Source | capture/simulation/SignalR frame | raw envelope candidate | source-specific | No data, parser/translation drop, or provider gap. |
| Normaliser | candidate envelope | canonical envelope + topic | no | invalid schema or duplicate rejected. |
| Specialist agents | routed canonical envelope | zero/more findings | in-memory/projection | insufficient data or controlled error, not invented certainty. |
| Integrity | envelope/finding-derived SIA material | SIA revision + integrity finding | optional SIA WAL | unknown/suspect/degraded/finality/quarantine semantics. |
| Fusion | bounded findings | PULSE assessment | `StateStore` only | no confirmation if prerequisites/confidence conflict. |
| Broker consumer | normalised record | routed event + offset coordinate | coordinate SQLite | DLQ plus offset advance on poison record. |
| Serving | projection | REST/SSE payload | no | client fallback/reconnect/offline presentation. |

## Worked example: lap completion during replay

When a capture contains `LAP_COMPLETED`, the local normaliser categorises it as `driver_laps`. The handler records it, sends it to VehicleResponse and Integrity, and does not invoke TrackState just because a lap has concluded. VehicleResponse can update causal pace/clean-air state and emit a finding only when its own inputs are sufficient. Integrity derives the event's logical knowledge time, may create a `lap_start` reference fact from its duration, maps it to applicable role(s), ticks matching decision instances, and emits only changed verdict revisions. Fusion sees any resulting findings as inputs, not a command to confirm an operational impact. [A-PULSE-01, A-PULSE-03, A-PULSE-08]

## What to inspect when runtime behaviour surprises you

Start with the run/session IDs and mode; then check the normalised topic selected, agent metrics/findings, integrity witness history, and projection/SSE output. Do not begin by editing a dashboard component: a missing card might originate at source acquisition, validation/deduplication, routing, specialist sufficiency, fusion gating, or an intentionally retired run. The following chapters explain each boundary in depth.

**After this chapter, an owner should be able to narrate startup, local replay, brokered live processing, and seek reconstruction without collapsing them into one vague “pipeline.”**
