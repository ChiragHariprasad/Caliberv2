# Architecture decisions (agentic transformation)

## AD-1 No consolidation of the deterministic agents (Phase 4)
- The six agents A1–A6 keep their classes, topics and lifecycles. The prompt's ownership model (Race & Track, Vehicle & Tyre, Fusion, Integrity) is a logical grouping: [AGENT_RESPONSIBILITY_MATRIX.md](AGENT_RESPONSIBILITY_MATRIX.md).
- A3 and A4 already share one estimator set; merging their classes would change topic contracts and replay accounting for no behavioural gain.
- Decision: document the boundaries; change no behaviour.

## AD-2 The Race Analyst is read-only and outside the event lifecycle (Phases 5, 8)
- `pulse/analyst` reads PULSE through `AnalystDataAccess`, which exposes only read methods of StateStore and IntegrityAgent, and works on an immutable `EvidenceSnapshot`.
- It never subscribes to the bus, never runs inside a bus callback or Fusion, and owns no agent-to-agent messaging. Static tests enforce the import and call allowlists (`tests/test_analyst_boundary.py`).
- Consequence: the analyst cannot change SIA verdicts, quarantine, provenance, hash chains or contract semantics (Phase 6.5).

## AD-3 Deterministic first; the LLM is optional and validated by the same rules (Phases 6, 8, 9)
- Every answer, deterministic or LLM, passes one deterministic validator (V1–V10) before delivery. The narrative is never streamed before validation.
- The deterministic engine is both benchmark Arm A and the fallback. Its answers carry `analysis_mode=DETERMINISTIC` or `DETERMINISTIC_FALLBACK` and are never presented as LLM output.

## AD-4 `state:` evidence refs (Phase 6)
- The prompt's `EvidenceRef.kind` list has no kind for projected live state (current lap, a driver's position or compound, the integrity summary), so answers about current state would cite nothing.
- Added `kind="state"`, with `ref_id = state:<key>@<sequence>` and a content hash of the payload read.
- Official race-control notices have no unique upstream id (the `notice_id` is truncated), so they are cited as `state:notice-<content hash>@<seq>`.

## AD-5 Pydantic AI for model plumbing only; no orchestration framework (Phase 7)
- Pydantic AI is confined to `pulse/llm/` and `pulse/analyst/engine/llm.py`. The lifecycle FSM, plan model, validator, evidence model and conversation store are ours.
- No LangGraph, LangChain, CrewAI, AutoGen, Semantic Kernel or pydantic-graph:
  - the FSM is 11 states;
  - nothing needs durable resumability or human interrupts;
  - each would add dependencies without benefit.
- Revisit only if persistence, resumability or interrupts become requirements.
- Version pin and API verification: see the Phase 7 entry in [EXECUTION_LEDGER.md](EXECUTION_LEDGER.md).

## AD-6 Conversation scope v1: one run per thread (Phase 10)
A thread is bound to one run and session. Cross-session or cross-race questions are `ABSTAINED(OUT_OF_SCOPE)`.
