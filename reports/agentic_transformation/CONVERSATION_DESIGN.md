# Conversation design (Phase 10)

Code: `pulse/analyst/conversation/{thread,context,followups}.py`, wired in `AnalystService.submit/_run` and `deterministic.interpret` (both engines use `interpret`).

## Threads

- A thread is bound to exactly one `(session_id, run_id)`. A replay seek, reset or session switch changes the run id, so the thread goes STALE: the next question gets `409 THREAD_STALE` and the UI starts a new thread.
- Threads expire after the store TTL (24 h). A store holds at most 100 threads, and a thread holds at most 50 turns (`409 THREAD_FULL`).
- **Decision (v1):** cross-session and cross-race questions are out of scope and end `ABSTAINED(OUT_OF_SCOPE)`. Detected by:
  - the classifier (`last year`, `other race`, …);
  - `context.other_race`, which matches a venue other than the bound session, or `last/previous/next race`.

## Turn state

- After each execution `turn_from_record` stores a `TurnState`: intent, resolved entities (with `resolved_from`), pinned subject, as-of lap, whether it asked for clarification, and the validated claims with their exact `EvidenceRef`s (content hashes included).
- It stores no prose context and no question text.

## Follow-ups (`build_context` + `apply_followup`)

| User says | Resolution |
|---|---|
| "What about Leclerc?" after "Compare Verstappen and Norris pace" | No intent words of its own, so the previous intent (DRIVER_PACE) carries. With two carried drivers and one new one, the reference driver is kept and the comparison is swapped: `[1, 16]`, `resolved_from: "turn 0: kept #1, new #16"` |
| "And how are their tyres degrading?" | New intent (DEGRADATION); the pronoun carries the drivers |
| "and on the next stint?" | stint = last carried stint + 1, recorded in `resolved_from` |
| "Why is this provisional?" + Explain pin, then "And what does SIA say about it?" | The pinned subject stays pinned for this/it/that |
| "Compare their pace" → clarification, then "Verstappen and Norris" | The reply answers the clarification: its intent carries and the entities come from the reply |

## Stale evidence

- Before reuse, every earlier claim's refs are re-checked against the new snapshot:
  - findings, assessments and SIA decisions by content hash;
  - assessments also checked for a superseding version;
  - live `state:` refs are valid only at the lap they were read.
- A claim with any changed ref goes into `stale_claims` with a reason (for example `ASSESSMENT_SUPERSEDED`, `LIVE_STATE_MOVED_ON`). It is never passed on as context.
- Prior claims are context only. Every turn fetches its own evidence, and the validator accepts only refs returned in that execution.

## Suggested next questions (`followups.suggest`)

- Generated deterministically from the snapshot: non-HEALTHY SIA verdicts, pit-window findings, provisional cards, safety-car notices, pace deviations, and leader vs P2.
- Questions about the thread's current drivers come first. At most 4 are returned.
- Each suggestion is self-checked: the classifier must give its stated intent and the resolver its stated drivers, otherwise it is dropped. The suggestions are not LLM-generated.

## Answer style

- The prompts (LLM) and the Builder (deterministic) put the direct answer first, then the evidence, then caveats (integrity, calibration, sample size).
- Units are always given, and the abstention sentence is exact.
- Inference and hypothesis show as evidence-class badges.
- With the LLM off the conversation works in DETERMINISTIC mode for every supported intent, and the mode badge says so.

## Tests

`tests/test_analyst_conversation.py`, 11 passed, run on Las Vegas and the Monaco fixture (9000 events). It covers:
- driver carry-over and substitution;
- the stint follow-up;
- the pinned subject with a "this/it" follow-up;
- the clarification flow;
- cross-race out of scope;
- stale evidence marked and withheld, with nothing stale at the same as-of;
- context bounded with refs kept;
- follow-up suggestions valid and answerable;
- deterministic mode labelled.

The validator is asserted green on every turn.
