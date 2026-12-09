# Memory and context (Phase 10.4)

| Layer | Holds | Bound | Lifetime |
|---|---|---|---|
| Request | `AnalystRequest`: question, subject, carried entities and intent, prior claims | one question | one execution |
| Execution | `ExecutionRecord`: lifecycle, tool calls, trace, answer, events | `MAX_EVENTS`; step and tool-call limits | store: 200 records, 24 h TTL; live records are never evicted |
| Thread | `Thread.turns`: `TurnState` (structured entities, subject, validated claims with refs) | 50 turns; 24 claims per turn; prompt context ≤ 6000 chars, newest first, refs kept and text cut first | store: 100 threads, 24 h TTL |
| Session/driver facts | nothing cached: always re-read from this turn's authoritative `EvidenceSnapshot` | n/a | one execution |

Rules:
- Memory never stands in for the SIA evidence store. A memory-derived fact (a carried entity) records where it came from in `resolved_from`.
- Carried claims are re-validated against the new as-of. Changed ones are marked STALE and dropped.
- There is no cross-race contamination: a thread is bound to one run and goes stale when the run changes.
- The audit log stores no question text by default and no narratives.

Tested in `test_analyst_conversation.py` (context bound, stale handling) and in `test_analyst_api.py` / `test_analyst_review_fixes_78.py` (store, thread, queue, limiter and audit bounds).
