# Planning and execution engine (Phase 8.1–8.3)

## Lifecycle (`domain/lifecycle.py`)

The states and allowed edges are exactly those in Phase 8.1. Any non-terminal state may also move to FAILED or CANCELLED. `tests/test_analyst_engine.py` checks all 121 (src, dst) pairs.

Limits hit while EXECUTING end as EXECUTING → REVIEWING → ABSTAINED (`LIMIT:<reason>`). An edge that is not otherwise legal ends FAILED. This was fixed after the phase 4–6 review found `IllegalTransition` escaping the engine.

## Plan and policy (`domain/plan.py`, `engine/protocol.py`)

- `Plan{plan_id, steps[{step_id, tool_id, args, depends_on[], purpose}]}`. Pydantic validates the steps: unique ids, known dependencies, acyclic, 1–8 steps.
- `PlanRunner`:
  - independent steps run with `asyncio.gather` under `max_concurrent_tools`;
  - dependent steps wait for their dependencies;
  - identical calls are served from a per-execution cache and count as a strike; more than 2 strikes ends in `LIMIT:REPEATED_TOOL_CALLS`;
  - `max_tool_calls` and `max_steps` are enforced.
- `Policy` defaults: steps 8, tool calls 12, replans 2, 25 s, 12000 input tokens, 2000 output tokens, concurrency 4. The two token limits apply to the LLM engine (Phase 9).
- `guarded()` runs the engine body under the wall-clock deadline (→ FAILED `DEADLINE_EXCEEDED`) and the cancel event (→ CANCELLED). Every other exception becomes FAILED `INTERNAL:<type>`, never raised to the API.
- REVIEWING (`review()`) is deterministic and has four outcomes:
  - **proceed** when every step succeeded;
  - **partial** when some failed;
  - **replan** when all failed with a retryable gap (`NO_DATA`, `UNKNOWN_STINT`, `OUTPUT_TOO_LARGE`);
  - **abstain** otherwise.
- A replan only narrows to the evidence behind the failed step. The answer is then PARTIAL and names the failure. `compare_driver_pace` is never replanned into a different question (review H5).

## Deterministic engine (`engine/deterministic.py`)

1. Classify the intent and resolve entities (SubjectRef pins pre-resolve them).
2. Build a fixed plan template per intent, then execute it through the same tool registry.
3. Review, then render: every sentence is generated together with its claim, values (as real field paths of the tool output) and marker.
4. Run the same validator as any LLM answer, then finalize with `analysis_mode=DETERMINISTIC` (or `DETERMINISTIC_FALLBACK` with the reason).

Measured: the 11 canned question classes in `test_every_canned_question_class` reach their expected terminal state with `validation_errors == []`.
