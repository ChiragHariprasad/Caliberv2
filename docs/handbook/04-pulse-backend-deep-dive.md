# PULSE Backend: Composition, Contracts, and Operations

PULSE is a FastAPI application under `main/backend/pulse/`. It turns Formula 1-related envelopes into current operational projections and explainable analytical outputs. It is not merely a dashboard API: its composition root owns transport selection, normalisation, specialist execution, integrity integration, replay/live lifecycle, and serving. [A-PULSE-01]

## Important modules and why they exist

| Module | Principal objects | Responsibility in execution |
|---|---|---|
| `main.py` | `lifespan`, `create_app` | Composes the application and defines the subscriber graph. |
| `config.py` | `Settings` | Reads `PULSE_*` configuration and validates security/transport posture. |
| `contracts.py` | `EventEnvelope`, `Finding`, `Assessment`, run/session/quality models | Provides the shared message vocabulary. |
| `topics.py` | `RAW_TOPICS`, `NORMALISED_TOPICS`, `routing_key` | Makes transport naming and partition-affinity assumptions explicit. |
| `stream/*` | bus, normaliser, Kafka, Flink, live service/timing, projections | Receives, moves, transforms, and projects event traffic. |
| `replay/*` | controller, processor | Owns session selection, replay clock/cursor, checkpoints, and the shared processing call. |
| `agents/*` | Agents 01–05 | Encapsulates specialised state and deterministic analyses. |
| `integrity/*` | Agent 06, bridge, contracts/router | Adapts PULSE messages to SIA and exposes integrity evidence. |
| `state/store.py` | `StateStore` | Holds operational read models, histories, agent registry, run isolation, listeners. |
| `api/*` | router/security | Presents REST/SSE and protects control routes. |

## The contract boundary

An `EventEnvelope` is the only legitimate way for the normal runtime to carry a source event into PULSE's processing graph. Its models explicitly separate source reference, session/run identity, event/ingest times, subject, payload, and quality. That separation is not bureaucracy: it lets the code distinguish “when the thing happened” from “when we knew it,” the replay run from the source session, and a source assertion from an analytical interpretation. [A-PULSE-02]

`Finding` is the specialist boundary. Its `agent_id`, trigger ID, subject, status, uncertainty, evidence references, and model version preserve enough context for fusion, UI, and a later reader to know which component said what. `Assessment` is a later PULSE product: fusion attaches impact/forecast/uncertainty rather than mutating a source event. The design supports explanations like “there is a VehicleResponse observation but no confirmed fused impact,” which is much safer than a single unqualified prediction. [A-PULSE-02, A-PULSE-07]

## Agent topology

| Agent | State it owns | Typical input | Output purpose | Failure-safe behaviour |
|---|---|---|---|---|
| 01 Event Control | lifecycle/official event context | safety car, VSC, flags, incidents | event-context finding | avoids assuming an old event remains active. |
| 02 Track State | sector/track/weather context | track segments and race events | track-state finding | tracks observed conditions rather than deriving grip solely from lap times. |
| 03 Vehicle Response | driver pace/telemetry history | laps and driver state | response/clean-air finding | keeps `UNKNOWN` clean-air state rather than guessing a baseline. |
| 04 Tyre Strategy | stint/pit/degradation context | tyre stints, driver state, events | tyre/strategy finding | requires relevant observed context rather than fixed universal constants. |
| 06 Integrity | SIA ledger/contract/decision state | routed event families | integrity finding | emits evidence condition, including uncertain/degraded outcomes. |
| 05 Consequence Fusion | bounded cross-agent finding buffers | findings from 01–04/06 | PULSE assessment | gates confirmation on integrity, sufficient observations, and conflicts. |

Agent 05 is numbered after Agent 06 in the execution graph because it consumes other agents' results. It does not receive source envelopes from the normalised handlers directly. This ordering is visible in the subscriptions rather than merely inferred from filenames. [A-PULSE-01]

## StateStore: active projection, not source of truth

`StateStore` records canonical events, findings, and PULSE assessments, registers agents, tracks retired/current runs, and maintains listener queues/history used by API/SSE. A session switch or replay reset therefore matters: the controller retires the old run and starts a new one so delayed traffic from a prior run is not merged into the visible session. [A-PULSE-05, A-PULSE-06]

The store's role is operational: current dashboard snapshots, timeline/driver/strategy/track views, and notifications. A process restart loses that projection unless an upstream/replay source reconstructs it. This is intentional and is why the durability chapter distinguishes it from the SIA WAL and Kafka-coordinate store. [A-PULSE-06]

## API and control boundary

The router exposes health; session, driver, timeline, finding, assessment, agent, circuit, telemetry, race-control, pipeline, verification, and session-registry reads; as well as replay/session/live control endpoints and the event stream. Integrity owns a separate router under `/api/integrity` for contracts, decisions, verdicts, histories/as-of queries, chain verification, quarantine, and lab scenarios. [A-PULSE-06, A-PULSE-08]

The `require_control_api_key` dependency protects mutation endpoints when configured. It should be described precisely: it is a service-control gate, while the current frontend `postJson` helper does not send a user/session identity credential. The repository therefore implements an operational control posture, not an end-user authorization design. [A-PULSE-10, A-FE-01]

## Failure behaviour worth preserving

- Invalid or duplicate envelopes stop at normalisation; they do not reach agents. [A-PULSE-03]
- Each normalised handler catches/logs errors so one event does not take down the whole handler graph. That containment does not replace error monitoring. [A-PULSE-01]
- A source event can validly yield no finding or insufficient data. This is a domain outcome, not necessarily a bug. [A-PULSE-07]
- A replay processing exception turns into a replay failure state; a corrupt/unsuitable checkpoint can fall back to reconstruction. [A-PULSE-04, A-PULSE-05]
- A Kafka poison message is sent to a DLQ with source coordinate/error details before the source offset advances. [A-PULSE-01, A-KAFKA-02]
- Integrity can surface an unresolved/suspect/degraded condition and fusion should not upgrade it to operational confirmation. [A-PULSE-08, A-SIA-02]

## Why specialised processing rather than one reducer?

The code's answer is practical: different event families have different state windows and prerequisites. Race control, tyre degradation, driver response, track segments, and integrity conditions cannot all be modelled as one generic “update.” Specialist agents make reset, metrics, and tests clearer; fusion is the explicit place where cross-domain correlation is attempted. [A-PULSE-01, A-PULSE-07]

**Interpretation:** the trade-off is orchestration cost. A simple one-process reducer would have fewer interfaces, but it would force unrelated confidence/expiry/state rules into a single component. The current approach earns its complexity only if maintainers keep the message contracts and reset/run boundaries explicit. [D-ARCH-02]

## Developer checkpoint

Trace one event by putting its ID into the normaliser, store, agent finding, fusion assessment, API response, and SSE payload. If you cannot locate its session ID, run ID, source/provenance, and quality at each step, do not trust a visual result yet.
