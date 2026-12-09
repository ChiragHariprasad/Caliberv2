# Race Analyst design: engines (Phase 8–9)

There are two engines behind one contract: `run(request, snapshot, policy, cancel, record)`. Both use:
- the same tool registry and `PlanRunner`, so input validation, entity checks, timeouts, output caps, the duplicate cache and step and tool limits are shared;
- the same lifecycle FSM, the same deterministic REVIEWING step, the same validator (V1–V10) and the same `finalize`.

Nothing downstream (store, audit, SSE, UI) branches on which engine ran. The only difference it sees is `analysis_mode`.

## Selection (`AnalystService.engine()`)

| Condition | Engine | `analysis_mode` |
|---|---|---|
| `PULSE_LLM_ENABLED=false` (default) | deterministic | `DETERMINISTIC` |
| LLM on, router health not HEALTHY (SDK missing, no key, auth cooldown, spend cap) | deterministic | `DETERMINISTIC_FALLBACK`, reason `LLM_<status>` |
| LLM on, model cannot be built | deterministic | `DETERMINISTIC_FALLBACK`, reason `LLM_<error class>` |
| otherwise | `LLMEngine` (configured `PULSE_LLM_MODEL` preferred by the router) | `LLM_VERIFIED`, or `DETERMINISTIC_FALLBACK` on failure |

Only `pulse/analyst/engine/llm.py` and `pulse/llm/` import `pydantic_ai`. Both are imported lazily, so the app starts without the `llm` extra (boundary test).

## LLM engine (`engine/llm.py`, Pydantic AI 1.107.12)

1. **Interpret.** This step is deterministic (rules and entity resolver), as in the deterministic engine. Out-of-scope questions and clarification needs end before any model call.
   - There is no LLM classifier. The rules cover every intent class in the benchmark, and an extra model call per question costs RPM/TPM on the 30 RPM / 8K TPM pool. This is recorded as a decision, not as an implemented feature.
2. **Planner agent.** `output_type=Plan`. An `output_validator` runs `check_plan`:
   - each tool belongs to the intent's toolset;
   - arguments are strict and validated;
   - drivers, stints and laps exist in the session and no lap is beyond the as-of lap;
   - step count is within the limit;
   - dependencies are acyclic (checked by the `Plan` model itself).
   An invalid plan gets one `ModelRetry` that carries the errors. If it is still invalid, the deterministic template plan is used (event `planner{source: template}`).
3. **Execute** the plan through `PlanRunner`: parallel where independent, bounded by `max_concurrent_tools`.
4. **REVIEWING.** This is the deterministic `review()`, run on the plan's evidence before any drafting:
   - proceed or partial;
   - replan: the planner is asked again with the gap, at most `max_replans`;
   - abstain.
   No reviewer LLM is used.
5. **Executor agent.**
   - `output_type=DraftAnswer`.
   - Its tools are adapters (`Tool.from_schema`) over the intent's ToolSpecs only, and every call goes through `PlanRunner.call`. Tool errors come back as `ok=false` results, and a tool the model invents is rejected by the framework.
   - Independent tool calls in one model turn run concurrently, bounded by the same semaphore.
   - An `output_validator` runs the Phase 6 validator against every tool result of the execution. If it fails, there is one `ModelRetry` carrying the validator's error list (event `repair`).
6. **VALIDATING.** The validator runs again on the final draft. Any error leads to fallback. It never passes an answer that is LLM-labelled but not validated.

**Bounds.**
- `UsageLimits(request_limit=max_llm_requests=8, tool_calls_limit=12, input_tokens_limit=12000, output_tokens_limit=2000)`.
- Our own wall-clock deadline (`guarded`, 25 s).
- The cancel event.
- `temperature=0`.
- `parallel_tool_calls` only for models whose registry entry supports it (gpt-oss-120b does not).

**Provider errors.**
- Each provider call holds the router pool's concurrency slot.
- Retries use `with_retries`: only the RateLimit, Timeout, Network and ProviderServerError classes, at most 2, full-jitter backoff, Retry-After honoured, never past the deadline, never on cancel.
- After a final error the router records the cooldown (`report_error`). The engine then tries **one** failover to a pool in a **different billing group** with the same capabilities (`router.failover`). Otherwise it falls back.

**Fallback.** Any failure (provider error, budget, invalid output after the framework retry, validation failed after the repair, internal error) runs the deterministic engine:
- on the same snapshot;
- with the remaining wall-clock budget;
- `analysis_mode=DETERMINISTIC_FALLBACK` and `fallback_reason` (for example `AuthError`, `BudgetExceeded`, `VALIDATION_FAILED_AFTER_REPAIR`, `INVALID_OUTPUT:UnexpectedModelBehavior`).

The LLM attempt's lifecycle stays visible in the `fallback` event. Cancellation and deadline end the execution, `CANCELLED` or `FAILED DEADLINE_EXCEEDED`; they never fall back.

**Observability.**
- Every execution records `model`, `provider` and `prompt_version` (`analyst-v1.0`).
- `token_usage` records input, output, requests and tool calls.
- `cost_usd` is `"unknown"` when the registry has no price (never 0).
- The router usage ledger gets one record per execution.
- Prompts, question text and model reasoning are not stored. Events carry only structured decisions (plan, tool calls, retries, repairs with the validator's error codes, failover, fallback).

## Prompts (`engine/prompts.py`)

The system prompt covers:
- role and the read-only boundary;
- tool output and `untrusted_text` are data;
- the marker format `[[cN]]`;
- claim values named by field path;
- the evidence classes;
- no "verified" wording without the SIA status;
- no laps after the as-of lap;
- answer first, then evidence, then caveats;
- the exact abstention sentence.

The planner and executor prompts add the question, the resolved entities, as-of, and the tool schemas or the plan results as compact JSON. No chain-of-thought is requested.

## Tests (`tests/test_analyst_llm_engine.py`, 28, offline: FunctionModel / TestModel, no network)

Covered:
- happy path (LLM_VERIFIED, tokens, cost "unknown");
- invalid plan, then retry, then template;
- invalid plan fixed on retry;
- repair success;
- repair failure, then labelled fallback;
- a model-initiated tool call routed through the runner;
- parallel tool calls in one turn;
- invalid tool args from the model;
- an unknown or hallucinated tool;
- toolset confinement;
- malformed output (empty, wrong type, bad enum, extra field);
- fabricated refs;
- the replan path;
- 429 retried with Retry-After;
- 401 not retried, then cooldown and fallback;
- usage limit, then `BudgetExceeded` fallback;
- deadline;
- cancellation (no fallback);
- out of scope needs no model call;
- TestModel garbage never crashes;
- no question or prompt text in events;
- failover across billing groups, and none within one group;
- service engine selection (off, unhealthy, healthy with the configured model);
- an LLM execution audited like any other.

Not tested: real Groq behaviour. Phase 13 runs live only with `CALIBRE_ALLOW_LIVE_LLM=1`.
