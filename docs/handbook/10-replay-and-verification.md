# Replay and Verification: Reconstructing an Auditable Past

Replay is not just a UI animation control. It is PULSE's controlled way to inject a selected capture/session into the same canonical processing path, observe derived state, seek through a rebuilt state, and inspect integrity history. That makes replay central to learning, validation, and incident analysis. [A-PULSE-04, A-PULSE-05]

## Session selection and source regimes

`sessions/registry.py` defines session metadata. The replay controller uses it to decide whether a session is historical, simulated, live, unavailable, and which capture/circuit/license/context to surface. It searches several capture directory candidates for an `envelopes.jsonl`; a simulation can build a deterministic VSC scenario. For live availability it does not preload historical envelopes. [A-PULSE-05]

This selection boundary is also where misleading provenance must be handled carefully. The controller contains a compatibility/honesty remapping path for legacy source claims in capture payloads. Documentation should therefore state the current effective provenance labels exposed by the code and preserve historical source claim information where captured, rather than calling every replay “official live timing.” [A-PULSE-05]

## Playback lifecycle

| Controller state/operation | What happens | Observable surface |
|---|---|---|
| `READY` / session select | Load/reset envelopes, bind session/capture/mode, create a run when switched | status endpoint/SSE, session metadata |
| `start()` | Optional switch/speed setting, reset completed playback, schedule loop; live starts `LiveTimingService` | replay status and live status |
| `pause()` / `resume()` | Preserve cursor or stop/restart live-service work as appropriate | replay status/SSE |
| `reset()` | Retire old run, reset normalizer/specialist/store state, make a fresh run ID | `StateStore` run isolation |
| `seek()` | Determine target, restore an eligible checkpoint or cold rebuild, local-only process source span | status/history/projections at target |
| completed/failed | Terminal result based on loop/processor behaviour | API/SSE/UI indicators |

Run IDs are not cosmetic. The controller clones source envelopes into a fresh run namespace on replay, and `StateStore` can retire prior run IDs. This prevents a delayed event from an older playback contaminating the selected session’s view. [A-PULSE-05, A-PULSE-06]

## Seeking step by step

1. A caller supplies target index, lap, or elapsed milliseconds. The controller converts this to an envelope index, bounded by the loaded collection. [A-PULSE-05]
2. It cancels an active replay task, changes to a fresh run ID, retires the former run, and invokes the reset hook—currently the normaliser reset—and state/session reset machinery. [A-PULSE-05, A-PULSE-01]
3. It searches cached checkpoints at or before the target. If a suitable one cannot be restored, it begins at zero. Checkpoints are an optimization, not an independent evidence source. [A-PULSE-05]
4. It fast-processes necessary historical envelopes with `publish=False`. PULSE places that work in `bus.local_only()`, so rebuild does not intentionally republish raw source records or create a second broker-visible event stream. [A-PULSE-01, A-PULSE-04]
5. The controller returns status. The client can then read reconstructed projections, agent findings, SIA verdict history/as-of values, and audit surfaces. [A-PULSE-06, A-FE-01]

## Verification is layered

| Question | Primary mechanism | What it answers |
|---|---|---|
| Did the input conform to PULSE envelope requirements? | Pydantic model + normaliser | Whether the runtime accepts/categorises it. |
| Did the specialist/fusion path produce expected behavior? | Backend tests + agent metrics/findings | Deterministic logic under test fixtures. |
| Was integrity evidence sufficient/consistent at K? | SIA contract/evaluator/witnesses/history | Decision-scoped integrity state and explanation. |
| Has an SIA revision chain been altered? | Chain verifier/WAL history | Internal continuity of recorded SIA records. |
| Can an artifact be checked outside the repository? | CALIBRE archive manifest/standalone verifier | Bundle/payload consistency. |
| Did a scenario run as recorded? | benchmark/e2e report with conditions | Retained result under its stated run conditions. |

No single layer proves all the others. A valid Pydantic envelope does not prove a source true; a hash chain does not prove an upstream provider independent; a browser screenshot does not prove every later deployment behaves the same. [A-PULSE-03, A-SIA-03, A-CAL-02, B-E2E-01]

## Worked historical scenario

Consider a historical safety-car event. Select its session and start replay. The controller loads the capture and gives every emitted envelope the current replay run ID. The event travels to the race-event handler: EventControl changes lifecycle state; TrackState and TyreStrategy may make their domain observations; Integrity can register quality/scope/time evidence. When subsequent laps/stints arrive, VehicleResponse and TyreStrategy gain context. Fusion does not need to declare impact at the instant of the safety-car event—it can wait for the bounded supporting findings. At an arbitrary replay point, a user can seek to a lap, inspect the state/finding history, query SIA as of knowledge time K, and then resume. [A-PULSE-01, A-PULSE-05, A-PULSE-08]

## Failure modes

- **No source data:** a registry session can be `NO_SESSION_DATA`; UI should not disguise that as a completed replay. [A-PULSE-05]
- **Bad capture line/schema:** the normaliser/processor rejects it and replay can fail rather than advancing with an unknown object. [A-PULSE-03, A-PULSE-04]
- **Corrupt/unsuitable checkpoint:** seek can rebuild cold; investigate if this becomes routine because it changes performance expectations. [A-PULSE-05]
- **Run contamination:** use run retirement/status checks; do not merge delayed broker traffic just because its session name matches. [A-PULSE-01, A-PULSE-06]
- **SIA persistence during rebuild:** bulk seek pauses/synchronises WAL handling so reconstruction is not mistaken for a stream of new arrival times. [A-PULSE-08]

## Tests and learning exercise

Replay-specific tests cover processing, reset/seek, API isolation, durability, and performance-oriented boundary cases. Use them as executable illustrations, then trace a small capture from `envelopes.jsonl` into the controller, normaliser, agent history, and API payload. [B-REPLAY-01]

**After this chapter, an owner should understand why seeking must reconstruct state, why run IDs exist, and why replay evidence needs its own provenance and verification vocabulary.**
