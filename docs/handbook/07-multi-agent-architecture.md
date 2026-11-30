# Multi-Agent Architecture: Deterministic Specialisation and Fusion

“Multi-agent” in PULSE means a set of in-process, topic-routed, stateful Python components with distinct analytical responsibilities. It does **not** mean autonomous language-model agents negotiating in natural language. Each agent is an implementation of a bounded event/finding transformation with explicit lifecycle and metrics; fusion is an explicit sixth boundary, not an implicit side effect. [A-PULSE-01, A-PULSE-07]

## Execution graph

```mermaid
flowchart LR
  R[Race events] --> A1[01 Event Control]
  R --> A2[02 Track State]
  R --> A4[04 Tyre Strategy]
  R --> A6[06 Integrity]
  L[Driver laps] --> A3[03 Vehicle Response]
  L --> A6
  D[Driver state] --> A3
  D --> A4
  D --> A6
  T[Track segments] --> A2
  T --> A6
  Y[Tyre stints] --> A4
  Y --> A6
  A1 --> F[05 Consequence Fusion]
  A2 --> F
  A3 --> F
  A4 --> F
  A6 --> F
  F --> P[PULSE assessment]
```

The graph is based on subscriptions in `pulse.main.lifespan`, not a conceptual intent diagram. The handler calls and topic family determine whether a specialist sees an envelope. [A-PULSE-01]

## Responsibility table

| Component | Inputs | Core state/problem | Emits | Downstream consumer |
|---|---|---|---|---|
| `EventControlAgent` | race-event family | Detect/track lifecycle of VSC, safety car, flags, incidents, session events | event-context finding | store + fusion |
| `TrackStateAgent` | race events, track segments | Track status, sector/weather/track context | track-state finding | store + fusion |
| `VehicleResponseAgent` | driver laps, driver state | Build causal pace/response context and clean-air-aware interpretation | vehicle-response finding | store + fusion |
| `TyreStrategyAgent` | race events, driver state, tyre stints | Track stints/degradation/pit-window context | tyre-strategy finding | store + fusion |
| `IntegrityAgent` | all routed evidence families | Maintain SIA evidence/decision/revision state | integrity finding | store + fusion + integrity API |
| `ConsequenceFusionEngine` | findings from the first five components | Correlate bounded domain findings and gate confirmation | PULSE `Assessment` | store + REST/SSE/UI |

## Why this decomposition exists

Each source family carries different time semantics and completeness requirements. A safety-car lifecycle needs event-state transitions; a pace estimate needs ordered laps/clean-air conditions; a tyre view needs stint observations; an integrity decision needs source quality, scope, references, and knowledge time. Putting all of that into one reducer would reduce object count but would entangle reset strategy, counters, error semantics, and tests. [A-PULSE-07]

**Interpretation:** the chosen pattern therefore trades coordination for inspectability. Separate agents allow an operations view to say “VehicleResponse had insufficient observations” independently of “TrackState observed a status change.” The fusion stage bears the responsibility for deciding whether combinations are meaningful. That only remains valuable if the finding contract and gating rules remain strict. [D-ARCH-02]

## Communication mechanics

`BaseAgent` establishes input/outcome metrics and an output topic. Specialists receive `on_event(topic, key, envelope)` through the normalised handler. They may emit a `Finding`; PULSE's finding subscriber always records it before calling fusion. Fusion's `on_finding()` produces an `Assessment` on its intelligence topic, whose subscriber records it. There is no direct hidden call from, for example, VehicleResponse to a frontend component. [A-PULSE-01, A-PULSE-07]

This two-stage model gives important negative outcomes a place to live: a specialist can record a valid-no-finding/insufficient-data state without fusion manufacturing a conclusion. Agent metrics and recent findings become the diagnostic surface for why an expected card is absent. [A-PULSE-07]

## Integrity's special role

Agent 06 has more inputs because it evaluates evidence quality across event families. It is not a replacement for PULSE analysis. It maps suitable events to SIA roles, may produce an integrity finding with `HEALTHY`, `UNKNOWN`, `SUSPECT`, or other contract-driven status, and fusion uses that as part of its confirmation policy. Its upstream event context and downstream fusion role are both explicit. [A-PULSE-01, A-PULSE-08]

## Lifecycle and failure behaviour

- **Reset:** agents implement/reset their specialist state. Replay session selection, reset, and seek reconstruction rely on resetting all affected state; carrying an old run into a new session would corrupt conclusions. [A-PULSE-05, A-PULSE-07]
- **Late/duplicate input:** normalisation handles event-ID duplicates locally; Kafka mode adds coordinate-level idempotency. Specialists should not have to invent transport de-duplication policy. [A-PULSE-03, A-KAFKA-02]
- **Errors:** normalised handlers catch/log an exception so the process can continue, while individual agent metrics record outcomes. This is containment, not proof the missed event was harmless. [A-PULSE-01]
- **Insufficient evidence:** valid absence is expected. For example, VehicleResponse should preserve unknown clean-air rather than infer it. Fusion must respect it. [A-PULSE-07]
- **Failure of an integrity prerequisite:** SIA returns witnesses/states; fusion should not label an impact confirmed merely because another specialist emitted a positive indication. [A-PULSE-08, A-SIA-02]

## Worked example: an on-track incident

An incident/race-control envelope is classified as a race event. Event Control can update the lifecycle, Track State can update track context, Tyre Strategy can consider strategic relevance, and Integrity can evaluate compatible evidence. Each may emit a different finding or none. Fusion receives the findings only after they have been recorded. It can associate an active neutralisation event with pace/strategy observations, but it should preserve uncertainty if evidence is incomplete or integrity status conflicts. The frontend sees the resulting raw findings and/or fused assessment through distinct API/SSE shapes. [A-PULSE-01, A-PULSE-02, A-PULSE-07, A-PULSE-08]

## Alternatives and trade-offs

| Alternative | Gain | Loss relative to current design |
|---|---|---|
| One sequential analysis class | Fewer interfaces and subscriptions. | Domain state/uncertainty rules become tightly coupled; diagnostics less granular. |
| Stateless functions only | Simpler test fixtures. | Cannot directly model rolling pace, lifecycle, stints, replay reset/checkpoints. |
| Remote/LLM agents | Potentially richer narrative. | Less deterministic, harder latency/reproducibility/control boundary; no such runtime is wired. |
| Current specialists + fusion | Separates state/validation and supports per-agent metrics. | More routing/reset/correlation complexity. |

## What a developer should remember

When adding a new event family, answer in order: Which normalised topic owns it? Which agent has the domain responsibility? What finding contract/status represents insufficient evidence? Does Agent 06 need an evidence mapping? Can fusion use it without weakening confirmation? Which reset/checkpoint/test surfaces must learn that state? That sequence is more reliable than adding a new UI card first.
