# PULSE Backend and Multi-Agent Pipeline

## Purpose and position

`main/backend/pulse/` is the only package that runs the PULSE web service. It turns canonical Formula 1 event envelopes into projections, specialist findings, fused analytical assessments, SIA integrity queries, and REST/SSE responses. Its public entry point is `pulse.main:app`.

## Internal architecture

| Area | Important files | Responsibility |
|---|---|---|
| Contracts | `contracts.py`, `topics.py` | Typed envelopes/findings/assessments, event/run semantics, topic names, routing keys |
| Runtime | `main.py`, `config.py` | Lifespan wiring, security posture, transport selection, consumer loop |
| Sources | `replay/*`, `simulator/*`, `stream/live_*` | Captured replay, deterministic scenario, live SignalR translation |
| Transport | `stream/bus.py`, `kafka_*`, `flink/*`, `normalizer.py` | Local dispatch, broker access, idempotent sink, normalisation |
| Domain reasoning | `agents/*`, `analytics/pace_and_tyre.py` | Specialist observations and fusion |
| Integrity adapter | `integrity/*` | PULSE-to-SIA conversion, default contracts, integrity APIs |
| Serving | `state/store.py`, `api/*`, `circuits/*`, `sessions/*` | Read models, SSE, controls, circuit/session catalogue |

## Agent responsibilities

The “multi-agent” label means separately stateful, topic-driven deterministic Python components; it does not mean LLM agents communicating by natural language.

| Agent | Consumes | Produces | Important guardrail |
|---|---|---|---|
| 01 `EventControlAgent` | race-event envelopes | race-control lifecycle and driver exposure findings | Tracks lifecycle rather than assuming an event remains active |
| 02 `TrackStateAgent` | race events and track segments | track/weather/sector state findings | Does not infer grip solely from lap times |
| 03 `VehicleResponseAgent` | lap and driver-state envelopes | clean-air pace / vehicle-response findings | Uses rolling causal baselines; `UNKNOWN` clean air remains unknown |
| 04 `TyreStrategyAgent` | race, state, tyre-stint envelopes | degradation and pit-window findings | Learns empirical pit-loss/stint context rather than fixed age/slope constants |
| 06 `IntegrityAgent` | all routed evidence classes | SIA verdicts plus integrity findings | Separates evidence validity from tactical inference |
| 05 `ConsequenceFusionEngine` | all agent findings | PULSE analytical `Assessment` | Bounded correlation; blocks false confirmation on integrity/confidence conflicts |

Agent 05 is numbered after Agent 06 in execution wiring because it consumes the other agents' outputs. `BaseAgent` owns execution metrics and event/finding publication; specialist classes own their domain state and implement `reset()`, which replay/session reset relies on.

## Interfaces, outputs, and failures

Publicly served PULSE paths live in `api/router.py`: health, session/driver/timeline projections, findings/assessments/agents, circuits, replay/session controls, operations, pipeline transparency, live controls, and SSE. Integrity-specific paths are mounted from `integrity/router.py` under `/api/integrity`.

Mutating controls apply `require_control_api_key`; read endpoints do not become equivalent to production authentication merely because an optional key exists. The frontend currently does not inject such a key, so control authentication changes deployment behaviour rather than being a finished end-user sign-in design.

Expected failure states are explicit in models and tests: invalid/duplicate input is rejected by the normaliser; analytics can emit insufficient-data rather than a finding; fusion can output non-confirmed states; SIA can return unknown/suspect/degraded/quarantined evidence; consumer poison input is DLQ'd; replay can be FAILED. This is an important part of the design—not an exceptional afterthought.

## Architectural choice: specialised pipeline versus one monolith

| Dimension | Explanation |
|---|---|
| Problem | Race events affect independent questions with different data sufficiency and state lifecycles. |
| Selected approach | Topic-routed specialist agents plus a fusion stage. |
| Reasoning | **Implementation-supported inference:** discrete classes, topic routing in `main.py`, per-agent metrics, and tests isolate domains. |
| Alternatives | One sequential analysis service; a rules-only reducer; remote/LLM agents. |
| Advantages | Bounded responsibilities, individually testable failure states, transparent metrics, explicit fusion gate. |
| Disadvantages | Ordering, reset, duplicate, and cross-agent correlation complexity. |
| Why not alternatives | A monolith would entangle disparate prerequisites; remote agents would weaken determinism and latency control for the current research scope. |
| Evidence | `main.py`, `agents/*.py`, `test_agents.py`, `test_multi_agent_pipeline.py`, `test_fusion.py`. |
| Current status | Active deterministic implementation. The Groq wrapper is dormant. |

## What to remember

PULSE produces *domain findings* before it produces *fused assessments*. SIA verdicts influence the latter but are neither a replacement for analytics nor a claim that the race prediction is true.
