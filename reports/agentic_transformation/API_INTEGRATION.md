# Race Analyst API integration (Phase 8.4)

Code: `main/backend/pulse/analyst/{api,service,store}.py`. Mounted in `pulse/main.py` `create_app`. The service is created inside the existing `lifespan`.

## Feature flag

`PULSE_ANALYST_ENABLED` is false by default. When it is off:
- `app.state.analyst` is `None` and no analyst task, store or audit file is created;
- every `/api/analyst/*` endpoint returns `503 {"error":"ANALYST_DISABLED", "message", "trace_id"}`.

PULSE output with the flag off equals PULSE output with the flag on while questions are being asked. `tests/test_analyst_api.py` checks this:
- two fresh processes each replay 4000 Las Vegas events, with five analyst requests made in the middle of one of them;
- the fingerprint covers every finding's type and full result in order, every assessment id, version and status, every SIA verdict state and finality, and the processed-event count;
- finding ids are left out because they hash the random run id. Two flag-off runs already differ in them.

## Endpoints (`/api/analyst`)

| Method | Path | Notes |
|---|---|---|
| GET | `/health` | engine (`deterministic` until Phase 9), LLM health, running/stored counts |
| GET | `/usage` | executions by status, LLM usage ledger |
| POST | `/threads` | binds a thread to the current session and run |
| GET | `/threads/{id}` | |
| POST | `/threads/{id}/messages` | `{question ≤1000 chars, as_of_lap?, subject?}` → `202 {execution_id}`; `extra=forbid` |
| GET | `/executions/{id}` | status, lifecycle, analysis mode, validation result, answer (validated only) |
| GET | `/executions/{id}/plan` | plan, intent, resolved entities |
| GET | `/executions/{id}/tools` | tool-call history (args, ok, error code, latency, cached) |
| GET | `/executions/{id}/evidence/{ref}` | evidence drawer: the canonical ref as a tool returned it |
| GET | `/executions/{id}/events` | SSE: `state`, `plan`, `tool` live; one final `result` event |
| POST | `/executions/{id}/cancel` | sets the execution's cancel event |

- **Authentication:** POST endpoints use the app's `require_control_api_key` (the same rule as other control endpoints).
- **Errors:** structured `{error, message, trace_id}`. Codes:
  - `ANALYST_DISABLED` 503
  - `REQUEST_TOO_LARGE` 413 (body over 8 KB)
  - `RATE_LIMITED` 429 (20 questions per minute per client)
  - `THREAD_NOT_FOUND` / `EXECUTION_NOT_FOUND` 404
  - `THREAD_STALE` 409 (the run changed)
  - `THREAD_FULL` 409 (50 turns)
  - `REF_NOT_IN_EXECUTION` 404
  - schema errors 422

**Streaming policy:** only lifecycle, plan and tool events stream. The narrative exists only after validation and arrives in the final `result` event. The test checks that no `narrative` appears before `event: result`.

## Runtime

- Executions run in their own asyncio tasks under a global semaphore (4). They are never awaited from the bus or from Fusion.
- The evidence snapshot is cut synchronously on the event loop when the question is submitted, so it is one consistent view.
- The store is injected by the lifespan (`store_provider=get_state_store`), so `pulse.analyst` imports no PULSE state module (boundary test).
- **Store:** in memory, at most 200 executions and 100 threads, 24 h TTL. Oldest entries are evicted first.
- **Audit:** `data/analyst_audit/executions.jsonl` (`PULSE_ANALYST_AUDIT_DIR`) holds one structured line per finished execution:
  - ids, status, lifecycle, mode, intent and entities;
  - tool-call summary, token usage, abstain reason and validation errors;
  - answer status, confidence, claim count and evidence refs.
  - The question text is logged only when `PULSE_ANALYST_LOG_PROMPTS=true`; otherwise its SHA-256 prefix and length. No narrative, prompts or secrets.
  - Rotates at 5 MB and keeps 5 files.

## Tests

- `tests/test_analyst_api.py` covers:
  - flag-off 503s;
  - byte-identical PULSE output;
  - the contract: plan, tools, evidence, the 404 for an unknown ref;
  - a pinned question;
  - SSE ordering;
  - cancel (with the semaphore held so the execution is queued);
  - 422 / 413 / 404 / 429 with trace ids;
  - usage;
  - the stale thread after a session switch;
  - audit content;
  - store and audit bounds.
- Playwright smoke `main/frontend/e2e/ask_pulse_smoke.py` uses its own backend on port 8765 and Vite on 5199 with `PULSE_API_TARGET`. It:
  - loads a Las Vegas replay to lap 3;
  - asks a canned question;
  - asserts the plan/tool trace, mode badge and confidence label;
  - opens the evidence drawer from a citation and checks ref fields and provenance.
  - Screenshot: `ui/phase8_ask_pulse_smoke.png`.
