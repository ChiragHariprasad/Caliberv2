# LLM router (Phase 7)

`pulse/llm/router.py` is separate from the PULSE event router.

```
select(purpose, needs_tools, needs_structured)
  ├─ health gate: DISABLED / SDK_MISSING / no key → ModelUnavailable
  ├─ daily spend cap → BudgetExceeded
  └─ for each pool (not cooling down, RPM/TPM window not exhausted):
        first registered model eligible for the purpose and capabilities → Route(entry, pool)
report_error(route, err): AUTH → 300 s cooldown (AUTH_FAILED); RATE_LIMIT → Retry-After or 30 s; NETWORK/SERVER/UNAVAILABLE → 15 s
report_success(route): clears the cooldown
failover(route, …): select again, excluding the failed pool's billing group (same account ⇒ shared quota ⇒ no failover)
slot(route): the pool semaphore (max_concurrency)
```

- Default config: one pool (`groq-default`, max concurrency 2, 30 RPM, 8K TPM) with one model. Multi-pool is configuration, not another code path.
- Per-request budgets (tokens, requests, tool calls) are enforced in the engine with Pydantic AI `UsageLimits` plus our wall-clock deadline (Phase 9).
- Pydantic AI's `FallbackModel`/`ConcurrencyLimitedModel` are not used:
  - with one pool there is nothing to fall back to mid-run;
  - the pool semaphore already bounds concurrency;
  - cross-account failover needs the billing-group rule, which `FallbackModel` does not know.

Tests:
- classification table and retry bounds
- deadline-bounded backoff and Retry-After
- cancellation
- auth cooldown recovery, rate-limit cooldown and RPM window
- capability-matched failover
- failover with two declared accounts, none with one or same-account pools
- usage sums and unknown cost
- spend cap and health states
- config/.env parity, the unregistered model rejected
- endpoints when disabled
- startup with the SDK blocked
