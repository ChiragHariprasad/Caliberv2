# 19. Groq account pool (GroqRouter)

All Groq calls go through one process-wide router, `pulse/groq_router.py`. It pools several Groq accounts (separate API keys, which may be separate billing accounts) into one capacity pool. Callers never see which account served a request.

## Configuration

```env
GROQ_API_KEY=      # account 1 (existing; PULSE_GROQ_API_KEY is accepted as an alias)
GROQ_API_KEY_2=    # account 2 (optional)
GROQ_API_KEY_3=    # account 3 (optional)
```

- Keys are loaded at startup from the environment or `.env`, which is gitignored.
- A missing optional key is logged and left out of the pool. Duplicate keys count once.
- With no key at all, `get_groq_router()` returns `None` and LLM features use their deterministic fallbacks.
- Keys are never logged or returned. Accounts appear only as "Account 1..3".

Tunables (environment variable, default):

| Variable | Default | Meaning |
|---|---|---|
| `PULSE_GROQ_CONNECT_TIMEOUT_S` | 5 | TCP/TLS connect timeout |
| `PULSE_GROQ_READ_TIMEOUT_S` | 60 | A response with no byte for this long has timed out. A slow response that keeps arriving has not. |
| `PULSE_GROQ_REQUEST_DEADLINE_S` | 120 | Overall budget per request, across all attempts and waits. A call may override it (`deadline_s=`). |
| `PULSE_GROQ_MAX_ATTEMPTS` | 4 | Maximum attempts per request, across accounts |
| `PULSE_GROQ_MAX_QUEUE_WAIT_S` | 10 | When every account is unavailable, the longest wait for the first one to recover |
| `PULSE_GROQ_BASE_URL` | `https://api.groq.com/openai/v1` | OpenAI-compatible endpoint |

## Selection

1. Round-robin runs under an atomic pointer: a short `threading.Lock`, never held across network I/O.
2. From the next slot, the router picks the first eligible account. If another eligible account has at least 2 fewer requests in flight, the router picks that one instead.
3. An account is not eligible when any of these holds:
   - it is disabled (its credentials were rejected);
   - it is cooling down (after a 429, or after 3 consecutive failures);
   - its daily request quota is used up (`x-ratelimit-remaining-requests: 0`), until `x-ratelimit-reset-requests`;
   - its remaining minute tokens are below this request's estimate, until `x-ratelimit-reset-tokens`.
4. The router reserves the account (`in_flight += 1`) and releases it in `finally`, whether the request succeeds, fails or is cancelled.

## Failover and retries

| Outcome | What the router does |
|---|---|
| HTTP 429 | Cools the account down for `retry-after`, else the exhausted window's reset, else 30 s, then tries another account immediately. |
| Timeout (connect, or no response within the read timeout) | Counts a failure and tries another account. A timed-out request may still have been processed and billed by Groq, so `retry_on_timeout` can be switched off. Chat completions have no side effects other than cost, so it is on. |
| HTTP 500/502/503/504, transport errors | Counts a failure, waits a short backoff with jitter, then tries another account. After 3 consecutive failures the account cools down for 5 s, doubling up to 60 s. |
| HTTP 401/403 | Disables that account until restart, logs an error naming the account (not the key), and tries another account. |
| Other 4xx (bad request, unknown model) | Raises `GroqRequestError` without failover, because another key would fail the same way. |
| Every account unavailable | Waits for the earliest recovery if that fits within `max_queue_wait_s` and the deadline. Otherwise raises `GroqUnavailableError`, which lists each account's reason. Requests are never dropped silently, and retries are bounded by `max_attempts` and the deadline. |

**Streaming.** `stream_chat_completion` fails over only before the first chunk. After content has started, a failure raises `GroqStreamInterrupted`, because restarting on another account would duplicate output. Use `contextlib.aclosing(...)` when you might stop reading early, so the connection and the reservation are released at once.

## Metrics

Per-account metrics are on `/api/health` under `groq_accounts`, and in `GroqRouter.snapshot()`:
- requests: total, succeeded, failed;
- rate-limit events, failovers, average latency;
- in-flight count, cooldown remaining and its reason;
- remaining requests and tokens, as last reported by Groq;
- consecutive failures, last success.

Logs use the `[GroqRouter]` prefix. Assignment and completion are logged at DEBUG; 429s, cooldowns and failovers at WARNING/INFO; rejected credentials at ERROR. Authorization headers and request content are never logged.

## Deployment scope

State (rotation, cooldowns, counters) is **per process**. The backend runs as one uvicorn process and the stack has no Redis, so this is exact today. If the app is ever run with several workers, each worker rotates and tracks limits on its own, and its counters are not global. Move the account state to a shared store (e.g. Redis) at that point.

## Integration points

- `pulse/intelligence/groq_client.py` (`GroqRaceAnalyst`) calls the router. Its prompt, model, `temperature=0.2`, `response_format=json_object`, `max_tokens=1024`, its 4-second budget and its deterministic fallback are unchanged. It previously used the `groq` SDK, which is not installed, so it could never reach Groq. It now uses `httpx`, which is already a dependency.
- Any new Groq caller must call `get_groq_router()` and must not create its own client or key list.

Tests: `main/backend/tests/test_groq_router.py` covers round-robin, concurrency, 429/timeout/5xx/401 failover, cooldown recovery, quota exhaustion, bounded failure, streaming before and after the first chunk, and reservation release on cancellation. All of it runs against a mocked transport and spends no quota.
