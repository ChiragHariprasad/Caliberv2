# Provider infrastructure (Phase 7)

Code: `main/backend/pulse/llm/{registry,errors,router,usage,models,api}.py`. Tests: `tests/test_llm_infrastructure.py` (29), plus the SDK-blocked startup check in `tests/test_analyst_boundary.py`.

## Framework pin and verification

Recorded 2026-12-09. The checks run in order:

| Check | Command or source | Result |
|---|---|---|
| Latest versions | `pip index versions pydantic-ai-slim` | 2.80.0 latest. **2.x is a stable series now.** The prompt says "pin the latest STABLE 1.x", so this uses **1.107.12**, the latest 1.x. That premise of the prompt is out of date; moving to 2.x is a deliberate follow-up. |
| Dependency resolution | `pip install --dry-run --report … "pydantic-ai-slim[groq]==1.107.12"` | Upgrades pydantic 2.9.1→2.14.4 and pydantic-core 2.23.3→2.50.5 (inside the project pin `pydantic>=2.9,<3.0`). Installs pydantic-graph 1.107.12 as a transitive dependency: it is **not used** by our code. The groq 0.30.0 already installed satisfies the extra. |
| Installed | `pip install "pydantic-ai-slim[groq]==1.107.12"` | OK |
| Full regression after the pydantic upgrade | `python -m pytest -q` | **650 passed, 18 skipped** |
| API names (Context7 `/pydantic/pydantic-ai`, docs v1.107.11) | — | `Agent(output_type=…, deps_type=…)`, `@agent.output_validator` raising `ModelRetry` (consumes the output retry budget, default 1), `RunContext.deps`, `pydantic_ai.usage.UsageLimits(request_limit, tool_calls_limit, input_tokens_limit, output_tokens_limit, total_tokens_limit)`, `pydantic_ai.exceptions.UsageLimitExceeded`, `pydantic_ai.models.test.TestModel`, `pydantic_ai.models.function.FunctionModel(function, *, model_name)`, `Agent.override(model=…)`, `pydantic_ai.models.groq.GroqModel(model_id, provider=GroqProvider(api_key=…))`. Confirmed again by import in Phase 9 tests. |

**Packaging:**
- The optional extra is `llm` in `main/backend/pyproject.toml`, also listed in `main/backend/requirements-llm.txt`.
- Dockerfile: `ARG WITH_LLM=0`. Building with `--build-arg WITH_LLM=1` installs `.[llm]`. The Docker build is **NOT RUN** (the Docker engine pipe is unavailable, Phase 16).

## Modules

- **`registry.py`** is the one source of truth. It holds `ModelEntry` (provider, model id, purposes, tool calling, strict structured output, parallel tool calls, streaming, context, max output, timeout, prices or `None`, billing group) and `QuotaPool`. The default is one pool and one model. `PULSE_LLM_MODEL` must name a registered model (validated in `Settings`).
- **`errors.py`** handles errors and retries:
  - It classifies into AuthError, RateLimit, Timeout, NetworkError, ProviderServerError, ModelUnavailable, InvalidRequest, InvalidOutput, ToolFailure, DeadlineExceeded, Cancelled, plus BudgetExceeded (an extension for `UsageLimitExceeded`). Classification goes by type name and attributes, so it works without the SDK.
  - `with_retries` retries only RateLimit, Timeout, Network and Server errors, at most twice. Backoff is exponential with full jitter and honours Retry-After. It never sleeps past the deadline, and cancellation is never retried.
- **`router.py`**:
  - Selection is capability-matched: never to a model without tools or strict structured output when the task needs them.
  - Each pool has a semaphore, and 60 s RPM and TPM windows.
  - Cooldowns: AUTH 300 s (re-checked, not a latch), RATE_LIMIT Retry-After or 30 s, network/server 15 s.
  - Failover goes only to a pool with a **different billing group**.
  - There is a daily spend cap.
  - Health: DISABLED, SDK_MISSING, HEALTHY, AUTH_FAILED, RATE_LIMITED, UNREACHABLE.
- **`usage.py`** keeps a bounded ring of 500 per-request records (trace id, task, model, tokens, requests, tool calls, cost or "unknown", latency, outcome, retries) and lifetime aggregates. It never stores prompts or secrets.
- **`models.py`** is the single factory from a registry entry to `GroqModel`. It imports lazily and always sets `parallel_tool_calls=False` for gpt-oss, `temperature=0` and the output-token cap.
- **`api.py`** serves `GET /api/llm/health` and `GET /api/llm/usage`.

## Config/.env conflict removed

| Before | Setting |
|---|---|
| `config.py` | `groq_enabled=True`, `groq_model=openai/gpt-oss-120b` |
| `main/backend/.env.example` | `PULSE_GROQ_ENABLED=false`, `PULSE_GROQ_MODEL=llama-3.3-70b-versatile` |

After:
- `llm_enabled=False`, `llm_model=openai/gpt-oss-120b`, `analyst_enabled=False`, `analyst_log_prompts=False`, in both `.env.example` files.
- A parity test asserts that the files and the defaults agree.
- The old `PULSE_GROQ_*` keys are removed rather than aliased, so a stale `.env` cannot silently enable the LLM.

## Dead code

`pulse/intelligence/` (`groq_client.py` with `GroqRaceAnalyst`, and `__init__.py`) is deleted:
- It had zero callers. The only importer was its own package `__init__`, which itself had no importers (grep before deletion).
- It contained the hardcoded fallbacks `"confidence": 84` and `"BOX THIS LAP"`. A test asserts that neither string exists anywhere under `pulse/`.
