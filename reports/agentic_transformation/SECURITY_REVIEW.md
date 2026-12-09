# Security Review — Race Analyst (Phase 12)

Date: 2026-12-09. Scope:
- `main/backend/pulse/analyst/**` and `main/backend/pulse/llm/**`;
- the `/api/analyst` surface;
- the Ask PULSE frontend;
- a package-wide static pass over `pulse/`.

Everything below was executed; nothing is inferred from reading alone unless it says "review".

All telemetry, race-control text, driver/team names, event descriptions and model output are treated as untrusted.

## 1. Results summary

| Check | Result | Evidence |
|---|---|---|
| Runtime read-only guarantee (every mutator of `StateStore` and `IntegrityAgent` attempted through the analyst's handles) | PASS | `test_analyst_security.py::test_every_mutator_is_unreachable_from_inside_the_analyst[store,integrity]` |
| Import/call boundary (no SIA/calibre imports, no mutating method names, access layer calls only read methods, pydantic_ai/groq only in `pulse.llm` + `engine/llm.py`) | PASS | `test_analyst_boundary.py` (6 tests) |
| Analyst runs leave SIA verdicts, record hashes and ledger counts unchanged | PASS | `test_analyst_security.py::test_analyst_runs_leave_sia_untouched`, plus the Phase 6/8 `sia_fingerprint` checks |
| Prompt injection via race-control text (deterministic engine) | PASS | `test_hostile_race_control_text_is_never_stated_as_fact` |
| Hostile feed text reaches tool output only inside `untrusted_text` | PASS | `test_hostile_text_reaches_tools_only_inside_untrusted_text` |
| Hostile driver/team names (markup, quotes, bidi override, length) | **FIXED**, then PASS | `test_hostile_driver_names_are_reduced_to_plain_names` |
| A model that obeys an injection is rejected; labelled fallback | PASS | `test_llm_engine_rejects_an_answer_that_obeys_an_injection`: V3/V5/V9 errors, one repair, then `DETERMINISTIC_FALLBACK` / `VALIDATION_FAILED_AFTER_REPAIR`. It also asserts every occurrence of the hostile text in the model's input sits inside an `untrusted_text` field |
| Tool arguments validated (Pydantic, `extra=forbid`), model output validated (schema + grounding V1–V10) | PASS | `test_analyst_tools.py`, `test_analyst_validator.py`, `test_analyst_llm_engine.py` |
| No cross-session data | PASS | `test_session_isolation_snapshot_only_contains_current_session`; validator V7 rejects foreign session ids |
| Secrets not in settings repr, logs or audit | **FIXED**, then PASS | `test_api_key_is_not_in_settings_repr_or_logs` |
| Full prompts not logged by default | PASS | Same test: audit has `question: null` plus a 16-hex sha256 and a length; `PULSE_ANALYST_LOG_PROMPTS` is opt-in |
| Request size limit (8 KB streamed cap, chunked included) | PASS | `test_analyst_review_fixes_78.py` |
| Rate limits: questions per client and minute; queue cap 32 → 503; bounded limiter map | PASS | `test_analyst_review_fixes_78.py::test_rate_limiter_is_bounded` and others |
| SSE cannot exhaust tasks | **FIXED**, then PASS | `test_sse_streams_are_capped_and_slots_released`. Cap of 64 open streams → 429 `TOO_MANY_STREAMS`; slots released on end and pruned if a generator never ran; 600 s per-stream limit |
| Cancel cannot be abused | PASS (review + tests) | Requires the control key (401 `UNAUTHORIZED`); unknown id → 404; cancelling a finished run is a no-op |
| `npm audit` (frontend) | PASS: **0 vulnerabilities** (0 info/low/moderate/high/critical; 119 deps) | `npm audit --json`, exit 0 |
| `pip-audit` | **BLOCKED** | `No module named pip_audit`: not installed in this environment, and not installed by this run (would modify the user's Python environment) |
| `bandit` | **BLOCKED** | `No module named bandit`: same reason |
| Ruff `S` (flake8-bandit rule port), partial substitute for bandit | RUN. In `pulse/analyst` + `pulse/llm`: 1 finding, fixed → 0. In `pulse/` overall: 32 findings, triaged in §3 | `ruff 0.15.17 check --select S` |

To unblock the two scanners: `python -m pip install pip-audit bandit`, then `python -m pip_audit -r main/backend/requirements.txt` and `python -m bandit -r main/backend/pulse -q`.

## 2. Fixes made in this phase

1. **Read-only view.** `pulse/analyst/access.py`: `AnalystDataAccess` used to hold the live `StateStore` and `IntegrityAgent`. It now wraps both in `ReadOnlyView`, which:
   - exposes only the allowlisted read attributes (`STORE_READS`, `INTEGRITY_READS`);
   - blocks `setattr` and `delattr`;
   - returns live lists, sets and deques as tuples.

   Code inside `pulse.analyst` that reaches past the access layer (`access._store.record_finding(...)`) now fails at runtime, not only at AST-scan time.
2. **Feed names.** `pulse/analyst/snapshot.py`: driver `name`, `initials` and `team` come from the external entry-list feed, but tools quote them as trusted strings (V3 allows verbatim copies). They are now reduced to `[\w .'&-]`, with whitespace collapsed and a 40-char cap. Every real name in the Las Vegas capture is unchanged.
3. **SSE cap.** `pulse/analyst/api.py`: at most `MAX_SSE_STREAMS = 64` concurrent event streams. Slots are tracked with start times, so a stream whose generator never ran is pruned after its time limit and cannot leak.
4. **API key.** `pulse/config.py`: `groq_api_key` has `repr=False`, so `repr(settings)` and any log line that formats the settings object no longer contain the key.
5. **Assert.** `pulse/analyst/tools/registry.py`: the import-time toolset invariant was an `assert`, which `python -O` removes. It is now an explicit `raise`.

## 3. Package-wide static findings outside the analyst (Ruff S, triaged, not changed)

| Rule | Where | Assessment |
|---|---|---|
| S301 pickle ×3 | `pulse/state/store.py` `restore_checkpoint` | Blobs are produced by `export_checkpoint` in the same process and held only in `ReplayController._checkpoints` (memory, capped per session). They are never read from disk or the network. **Accepted.** Must be revisited if checkpoints are ever persisted or accepted from a client |
| S603 ×2 / S108 | `pulse/stream/flink/client.py` | `docker cp` / `docker exec` with argument lists (no shell). `/tmp` is the path inside the Flink container. Operator tooling only. **Accepted** |
| S310 ×2 | `pulse/stream/live_timing.py` | The URL is built from a fixed `https://livetiming.formula1.com` host (or `http` in plain test mode). No user-supplied scheme. **Accepted** |
| S311 ×2 | `pulse/analytics/generalization_phase_j.py` | `random` for a bootstrap in offline analytics; not cryptographic. **Accepted** |
| S101 ×16, S110 ×5, S112 ×2 | Various non-analyst modules | Asserts on internal invariants and broad `except: pass/continue` in telemetry paths. Not security issues; left for Phase 17's complexity pass |

## 4. Threat review (design-level, checked against code)

- **Tool permissions are enforced outside the LLM.** A model sees only the toolset for the interpreted intent (`toolset_for`). Every call goes through the same `PlanRunner` and `call()` with Pydantic argument validation and policy limits (steps, tool calls, replans, deadline). `check_plan` rejects tools outside the intent's toolset before execution.
- **Model output is never trusted.** It passes the schema, then the grounding validator inside Pydantic AI's `output_validator` (max one repair), then the same final validation the deterministic engine uses. Any failure ends in a labelled `DETERMINISTIC_FALLBACK` or `ABSTAINED`, never a claimed LLM success.
- **Untrusted text is data.** Race-control message, detail, title and category text appears only in `untrusted_text` (control and format characters stripped, capped). V9 rejects narratives that echo it. The system prompt states that tool output is data.
- **Prior turns.** `prior_claims` given to the context builder carry ids and hashes for revalidation. Prior answer text is produced by the validated pipeline, never by the user.
- **Audit.** Rotating JSONL holding ids, status, refs, tool ids, latencies and token counts. There is no key material, and no question text unless `PULSE_ANALYST_LOG_PROMPTS=true`.
- **Frontend.** React escapes all text; there is no `dangerouslySetInnerHTML` in the analyst components (`grep` clean). Evidence links dispatch typed in-app navigation events and never open URLs from data.

## 5. Not covered

- Dependency CVEs for Python packages (pip-audit BLOCKED).
- Live-provider behaviour under real injection attempts. No live calls are authorised in this run; the injection tests use a scripted "sabotaged" model, which proves the guardrails, not model behaviour.
- Authentication of read endpoints. `/api/analyst` reads follow the rest of the PULSE API, which is unauthenticated for reads by design (local tool). Mutating endpoints (questions, cancel) use the existing control-key dependency.

## 6. Added after the independent review of Phases 9–11 (same commit)

The review found two holes that let unvalidated or untrusted text through under the "LLM · verified" label. Both are now closed:

- **V11.**
  - A draft's `caveats` and `unanswered` entries must be either a warning a tool actually returned, or plain text that states no fact: no digits, driver names, state words, links, instruction phrases, and at most 240 characters.
  - A draft may never carry a `clarification`; clarifications come only from deterministic interpretation.
  - Tests: `test_analyst_review_fixes_911.py::test_side_text_with_facts_is_rejected` (4 cases) and `test_draft_clarification_is_rejected`.
- **V9 widened.**
  - The untrusted-echo check now covers claim text, caveats and unanswered, not only the narrative. Before this, feed text copied into a claim reached the next turn's prompt through `prior_claims` without its untrusted label.
  - Test: `test_feed_text_echo_rejected_in_claims_and_caveats`.
- **No model call before the clarification gate.**
  - The LLM engine now runs the deterministic clarification gate before any model call. A model can no longer choose drivers or stints the user did not name (for example "Compare their pace" with no context).
