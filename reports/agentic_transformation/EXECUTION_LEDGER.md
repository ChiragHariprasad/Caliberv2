# Agentic transformation execution ledger (phases 4–13)

Master ledger: [../engineering_transformation/EXECUTION_LEDGER.md](../engineering_transformation/EXECUTION_LEDGER.md). Branch `main`; every phase is one local commit `phase-N: …`; nothing is pushed.

## Phase 4 — Responsibility boundaries: PASSED (commit `2bbf9d5`)
- Docs:
  - [AGENT_RESPONSIBILITY_MATRIX.md](AGENT_RESPONSIBILITY_MATRIX.md): per agent inputs, outputs, owned and shared state, contracts and tests, mapped to the four logical groups.
  - [DETERMINISTIC_AGENT_BOUNDARIES.md](DETERMINISTIC_AGENT_BOUNDARIES.md).
- Decision AD-1: no consolidation and no behaviour change. A3/A4 already share one estimator set; merging classes would change topic contracts and replay accounting for no gain.
- Sources: `pulse/main.py` lifespan wiring and the agent modules. Graphify/Serena were used for symbol lookup and confirmed against the files.

## Phase 5 — Domain tools and snapshot: PASSED (commit `627f51c`)
**Files:** `pulse/analyst/{access,snapshot,intents,entities}.py`, `pulse/analyst/tools/*`, `pulse/analyst/domain/evidence.py`.

**Design:**
- `AnalystDataAccess` calls only read methods of StateStore and IntegrityAgent.
- `EvidenceSnapshot` is frozen. When pinned to lap N:
  - the cutoff is the earliest event time of any later-lap finding;
  - findings, assessment history and notices are filtered by parsed time;
  - verdicts are replaced by `verdict_as_of(cutoff)`, and later-lap verdicts are dropped.
- 30 tools are implemented. `compare_driver_laps` is NOT_SUPPORTED_BY_EXISTING_CODE.
- Toolsets per intent hold at most 10 tools (asserted at import).

**Deviations, recorded:**
- `state:` evidence refs were added (AD-4).
- The race-control timeline also returns official notices: their text had been unreachable.

**Commands:**

| Command | Result |
|---|---|
| `python -m pytest -q main/backend/tests/test_analyst_tools.py` | 93 passed |
| `test_analyst_boundary.py` | 6 passed |
| `test_analyst_entities.py` | 18 passed |

**Defects found and fixed during the phase:**
- String comparison of mixed ISO formats in snapshot cutoffs: now parsed datetimes.
- `get_integrity_findings` returned OUTPUT_TOO_LARGE: pagination now trims refs and artifacts.
- Intent misclassification ("degraded" matched DEGRADATION; "next year" was not out of scope; "SIA verdict for his lap times" was a compound): regexes and precedence were tightened.
- The boundary test re-imported `pulse.main` in-process and broke later app tests: it now runs in a subprocess.

**Hydrogen review:** joint review of phases 4–6, see Phase 6.

## Phase 6 — Evidence and grounding: PASSED (commit `356f2c8`); review findings open, see Phase 6 review
**Files:** `pulse/analyst/domain/{claims,answer}.py`, `pulse/analyst/verify/{numeric,classes,grounding}.py`. Design: [EVIDENCE_AND_GROUNDING_ARCHITECTURE.md](EVIDENCE_AND_GROUNDING_ARCHITECTURE.md).

The deterministic engine core (`domain/{lifecycle,plan,subject}.py`, `engine/{protocol,deterministic}.py`) is committed here because the Phase 6 golden valid answers come from it. Its API, store, UI and engine tests are Phase 8.

`python -m pytest -q main/backend/tests/test_analyst_validator.py` → **6 passed, 0 skipped**:
- Zero false rejections on 9 golden answers.
- 100% recall on at least 80 seeded faults across 10 fault kinds.
- V10 schema and V9 pit-assumption rules hold.
- The untrusted-echo rule is tested on real official-notice text.

**Defects found and fixed while building the golden set:**
- V3 rejected event names containing a year ("Las Vegas Grand Prix 2023"): verbatim trusted tool strings are now removed before number extraction; untrusted text is never removed.
- Renderers used page lengths (`len(items)`) instead of totals.
- Markers sat after the full stop.
- The INTEGRITY_VERIFIED class was not downgraded when the cited refs were not all HEALTHY.

**Hydrogen review (phases 4–6):** completed after the commit. It found 5 HIGH, 4 MEDIUM and 3 LOW defects. They are fixed in a separate review-fix commit; see "Phase 4–6 review reconciliation" below.

## Phase 7 — LLM infrastructure: PASSED (commit phase-7)
- Framework: `pydantic-ai-slim[groq]==1.107.12` (latest 1.x; 2.x stable exists, see PROVIDER_INFRASTRUCTURE.md), under extra `llm`.
  - Context7 API check against docs v1.107.11.
  - Dry-run resolution: pydantic 2.9.1→2.14.4, inside the pins.
  - Full suite after the upgrade: 650 passed, 18 skipped.
- Groq model capabilities were read from Groq's own docs: [MODEL_SELECTION_REPORT.md](MODEL_SELECTION_REPORT.md).
- Code: `pulse/llm/{registry,errors,router,usage,models,api}.py`.
  - Config: `llm_enabled`/`analyst_enabled` default false, and the model is validated against the registry.
  - Both `.env.example` files now agree with the defaults.
  - Dockerfile `WITH_LLM` build arg.
  - `pulse/intelligence/` deleted.
- Tests: `test_llm_infrastructure.py` 29 passed. `test_analyst_boundary.py` now also checks startup with the SDK blocked (`create_app()`; health reports SDK_MISSING).
- Full suite: **679 passed, 18 skipped**.
- NOT RUN: the Docker build with `WITH_LLM=1` (no Docker engine; Phase 16). No live provider call (no key use authorised in tests).

## Phase 4–6 review reconciliation (commit phase-6 review fixes)

The independent review ran as a read-only general-purpose subagent with probe scripts in the session scratchpad. It confirmed **5 HIGH, 4 MEDIUM, 3 LOW**. Each finding was re-run against the code before fixing.

| # | Finding | Fix | Evidence |
|---|---|---|---|
| H1 | As-of pinning leaked later laps: 749/749 findings kept at lap 2; safety-car answers at lap 2; live positions, session and summary shown as past | One rule: "as of lap N" = what was known when the leader completed lap N, from a lap index built from A3 lap findings and SIA decision scopes. Findings, assessments, notices and verdicts are cut at that instant. Verdicts come from `verdict_as_of`. Drivers and session are reduced to identity fields. The integrity summary is recomputed from the pinned verdicts | Lap-2 view now 28 findings; `test_pinned_*` |
| H2 | Pagination: empty pages, cursor never moved | Rewritten: at least one item per page, cursor always advances, page refs match page items, size measured as sent | 54/54 SIA verdicts over 14 pages; `test_pagination_*` |
| H3 | Limits raised `IllegalTransition` out of the engine | Limits go EXECUTING → REVIEWING → ABSTAINED; any other illegal edge becomes FAILED | `test_limits_end_as_abstained` |
| H4 | 13 validator bypasses and 1 false rejection | Sentence-level grounding against cited claims; unit-aware seconds; value names are real fields; driver attribution; comparison direction; negation; spelled numbers; P/L notation; leading dot; m:ss; integrity synonyms; wider factual detection; more lap formats | 13 bypass cases + 3 valid cases + 3 lap formats |
| H5 | Compare averaged different laps per driver, dropped lap ranges, replanned into a different answer | Same laps for both drivers; `lap_from`/`lap_to` honoured; `compare_driver_pace` no longer replanned; remaining replans are PARTIAL and say what failed | `test_compare_*` |
| M1 | Notice `category`/`flag` bypassed `untrusted_text` | They now appear only inside `untrusted_text` | `test_notice_feed_fields_only_inside_untrusted_text` |
| M2 | `lap_at` labelled everything after 06:00 as lap 3 | Uses the snapshot lap index | SC at lap 4, VSC at lap 7 in the lap-7 probe |
| M3 | HIGH confidence on weak or non-final evidence | `SIA_DECISION_NOT_FINAL` and assessment-reason warnings. INTEGRITY_VERIFIED requires FINAL. LOW for weak evidence, MEDIUM for live state | `test_open_sia_*`, `test_provisional_card_*` |
| M4 | Entities guessed | Number lists after driver/car words; three drivers ask for clarification; "no 5" is not a car; integrity words outrank pace | `test_entity_resolution_cases` |
| L1 | Snapshot build refreshes IntegrityAgent's chain-verification cache and re-verifies every chain | **Recorded as debt**: no ledger or verdict state is touched, and pinned views no longer use the live summary. Cost not measured; Phase 14 soak covers snapshot latency | — |
| L2 | Echo check compared only the first 24 characters; bidi characters not stripped | Any 24-character window; Unicode format characters removed | full suite |
| L3 | Docs overstated (no new math, no leakage, 100% recall / 0 false rejections) | Corrected in place, with a correction section | the reports |

Full suite: **710 passed, 18 skipped**. The analyst and LLM subset: 183 passed, 0 skipped. The earlier skip of `test_untrusted_text_echo_is_rejected` is gone, because the notice category now reaches `untrusted_text`.

## Phase 8 — Deterministic engine, API and minimal UI: PASSED (commit phase-8)

- Code:
  - `pulse/analyst/{store,service,api}.py`; lifespan creation is flag-gated, and the router and error handler are mounted in `create_app`;
  - `config.analyst_audit_dir`;
  - frontend `src/api/analyst.ts`, `components/analyst/AskPulseView.tsx`, an "Ask PULSE" nav tab, styles;
  - `vite.config.ts` proxy target via `PULSE_API_TARGET` (`loadEnv`; no new dependency).
- Tests:
  - `test_analyst_engine.py` 141 passed: the 121-pair lifecycle table, parallel vs sequential, the concurrency bound, step/tool limits, cache strikes, review outcomes, 11 canned intent classes, deadline, cancel, missing data, the replan limit;
  - `test_analyst_api.py` 2 passed (see API_INTEGRATION.md).
- Byte-identical check, found while building it:
  - two flag-off replays already differ in finding ids, because the ids hash the random run id; the fingerprint therefore compares finding type and result;
  - in-process singletons carry state across lifespans (assessment history and Fusion versions), so the comparison runs each scenario in a fresh subprocess. This is relevant to tests only; production runs one lifespan per process.
- Playwright smoke (`python main/frontend/e2e/ask_pulse_smoke.py`): 5/5 checks PASS; screenshot `ui/phase8_ask_pulse_smoke.png`.
  - The first attempt hung: Vite bound to `localhost`, which is `::1` on Windows, and leaked server processes held the pipe. Fixed with `--host 127.0.0.1`, child logs written to files, and cleanup on start failure. The leaked processes were stopped (PIDs listed in the transcript, both started by this run).
- Frontend `npx tsc -b`: clean. Full backend suite: **853 passed, 18 skipped**.
- Fixes from the screenshot: "1 green-flag laps" wording; evidence drawer hidden under the app header.

## Phase 9 — LLM engine (Pydantic AI 1.107.12): PASSED (commit phase-9)

- Code:
  - `pulse/analyst/engine/llm.py`: `LLMEngine` with planner and executor agents, tool adapters over the ToolSpecs, `check_plan`, bounded retries, one cross-billing-group failover, and the labelled deterministic fallback;
  - `engine/prompts.py` (`PROMPT_VERSION=analyst-v1.0`);
  - `Policy.max_llm_requests=8`;
  - `AnalystService.engine()` selection;
  - `LLMRouter.select(prefer_model_id=…)`.
- Tests: `tests/test_analyst_llm_engine.py` **28 passed**, offline (FunctionModel/TestModel; no network). Every case listed in Phase 9.5 is covered (see RACE_ANALYST_DESIGN.md).
- Found while testing: the first version drafted the answer before the deterministic review. A replan therefore wasted a model call, and `test_replan_path` failed (replans=0). Now the review runs on the plan's evidence before drafting.
- Not implemented, by decision: the optional LLM intent classifier. The rules cover every benchmark intent, and each extra call costs scarce RPM/TPM.
- Full backend suite: **881 passed, 18 skipped**.

## Phase 7–8 independent review (Hydrogen) — reconciliation

The reviewer worked read-only and ran probes against a `git archive HEAD` copy (scripts in the session scratchpad `hydrogen3/`). Regression tests are in `tests/test_analyst_review_fixes_78.py` (15) plus changes to existing tests.

| Finding | Fix | Evidence |
|---|---|---|
| H1: the Groq SDK retried 429/5xx itself (default max_retries=2), outside our budget, deadline and cooldowns | `build_model` passes `AsyncGroq(max_retries=0)` via `GroqProvider(groq_client=…)` | `test_groq_client_has_no_internal_retries` |
| M1: Retry-After lost behind Pydantic AI's `ModelHTTPError` | `_retry_after` walks `__cause__`/`__context__` and checks headers, a numeric body field, then Groq's "try again in 1m2.5s" text | `test_retry_after_found_through_cause_and_message` |
| M2: live executions evicted from the store (then 404 / uncancellable); queue unbounded | store eviction skips live records; `MAX_QUEUED=32` → 503 `ANALYST_BUSY` | updated `test_store_and_audit_are_bounded`, `test_queue_is_bounded` |
| M3: size limit enforced only on Content-Length, after FastAPI had read the body | the messages endpoint reads the stream itself with an 8 KB cap (chunked bodies included), then validates | `test_errors_are_structured_and_body_is_bounded` (chunked 200 KB → 413) |
| M4: rate-limiter dict never shrank | prunes idle clients, hard cap 1000 | `test_rate_limiter_is_bounded` |
| M5: SSE could skip events appended during a yield | the cursor advances per sent event | `test_sse_does_not_drop_events` |
| M6: `PULSE_LLM_MODEL` validated but never served | `pools_for(model)` adds the configured model to the default Groq pool, and `select(prefer_model_id=…)` picks it. Structured or tool tasks are still never routed to a model without those capabilities | `test_configured_model_is_served` |
| M7: with the flag off, malformed JSON gave 422 and a missing key gave 401, both unstructured | the flag check is a router-level dependency and runs first; auth and body errors use `{error, message, trace_id}` | `test_flag_off_is_503_before_body_and_auth` |
| M8a: fingerprint too narrow; questions never interleaved with processing | fingerprint adds projector race state, drivers, notices, latest assessment bodies and the UI feed. Three questions run *while* 2000 events are processed. Run-derived ids are normalised (they differ between two flag-off runs too, shown by a probe) | `test_flag_off_returns_503_and_pulse_output_is_byte_identical` |
| M8b: no mid-run cancel test | cancel fires while a tool is in flight → CANCELLED in < 1.5 s | `test_cancellation_while_a_tool_is_running` |
| L1: KeyboardInterrupt/SystemExit retried | catches `Exception` and `CancelledError` only | `test_keyboard_interrupt_not_retried` |
| L2: local RPM/TPM exhaustion reported as MODEL_UNAVAILABLE; a stale cooldown reason; no key reported as MODEL_UNAVAILABLE | RATE_LIMIT (retry_after 1 s); the reason is cleared on expiry; no key → AUTH | `test_local_rate_exhaustion_is_rate_limit_and_no_key_is_auth` |
| L3: deque maxlen capped RPM at 1000 | unbounded deques, pruned to 60 s | same test (rpm 1500) |
| L5: status stayed RECEIVED mid-run | state events update `status` | `test_status_follows_lifecycle` |
| L7: blank, padded or key-form model, or a blank cap, crashed startup; env examples incomplete; parity test read the process env | tolerant validators; both `.env.example` files list `PULSE_ANALYST_AUDIT_DIR` and `PULSE_LLM_DAILY_SPEND_CAP_USD`; parity test clears env | `test_model_setting_tolerant`, `test_blank_spend_cap_is_no_cap`, parity test |
| L8: POST /threads not rate-limited | rate-limited per client | (covered by the API scenario) |
| L10: UI turn could hang if the stream dropped and the run outlived 30 s of polling | polls up to 10 min, then marks the turn FAILED `STREAM_LOST` | `npx tsc -b` clean; behaviour not exercised in Playwright |

Recorded, not fixed:
- **L4.** `with_retries` does not time-box a single attempt. The engine's `guarded` deadline bounds the whole execution.
- **L6.** The deadline starts when the semaphore is acquired, not at submission. The queue is now bounded (32) and SSE waits for queued runs.
- **L9.** The spend cap cannot count unpriced models. `.env.example` says so, and their cost is reported "unknown".

## Phase 10 — Conversation layer: PASSED (backend). Explain buttons land with the Phase 11 UI (commit phase-11)

- Code:
  - `pulse/analyst/conversation/{thread,context,followups}.py`;
  - `AnalystRequest.carry_intent/prior_claims`;
  - `ExecutionRecord.stale_claims/followups` (in the public record);
  - `Thread.turns`;
  - `interpret` resolves follow-ups and treats cross-race questions as OUT_OF_SCOPE;
  - the LLM executor prompt receives earlier turns' non-stale claims as context only.
- Decision recorded: one thread = one run. Cross-race questions → ABSTAINED(OUT_OF_SCOPE). A seek, reset or switch makes the thread STALE (409).
- Tests: `tests/test_analyst_conversation.py` **11 passed**. Scripted multi-turn conversations ran on the Las Vegas and Monaco fixtures with the validator green on every turn.
- Design: CONVERSATION_DESIGN.md, MEMORY_AND_CONTEXT_DESIGN.md.
- This commit also carries the Phase 7–8 review fixes listed above, because they touch the same service and protocol files. The UI part of L10 lands in phase-11. Full backend suite: **908 passed, 18 skipped**.

## Phase 11 — Full UI: PASSED (commit phase-11)

- `AskPulseView`:
  - thread list ("+ New conversation"; turn count; stale flag);
  - a per-sentence evidence-class badge (from `answer.segments`) and numbered citations;
  - a values table built from claim values (tool data);
  - a plan/tool trace panel (live lifecycle, plan steps with dependencies, tool calls with ok/failed/cached and latency);
  - mode badge, fallback reason, confidence, as-of;
  - caveats in plain language (raw code as tooltip), unanswered list, clarification chips, suggested follow-ups;
  - STALE markers, both per thread (run changed) and per claim (evidence changed);
  - Cancel; disabled state with the reason.
- Evidence drawer: Escape closes it, focus moves to Close, and links lead to the SIA decision, the assessment cards or the replay audit.
- The view stays mounted, so the conversation survives switching views.
- Explain buttons (Phase 10.2):
  - assessment cards (ImpactCard);
  - the SIA decision inspector, which the integrity matrix cells open (so the button is not inside each cell);
  - the SIA Logic Lab header;
  - race-control timeline items;
  - the pace chart (MomentumChart, per driver);
  - stint cells in Live Timing.
  Each sends a typed SubjectRef.
- The Phase 1 disposition breakdown and the Phase 3 "n/a — insufficient calibrated evidence" were already rendered; Playwright now asserts both.
- Checks:
  - `npx tsc -b` clean.
  - Playwright `python main/frontend/e2e/ask_pulse_smoke.py --phase 11`: **13/13 PASS**.
  - `--phase 11off`: **1/1 PASS** (flag-off disabled state).
  - `--phase 8`: **5/5 PASS** (smoke updated for the new trace panel; reruns never overwrite the committed phase-8 screenshot).
  - Screenshots: `ui/phase11_01…09_*.png`.
- What the UI cancel check does and does not show: it holds the SSE stream, so the UI stays in the running state. It then verifies that Cancel is shown and that POST `/cancel` returns 200. The deterministic run finished first (`COMPLETED`), so this UI test does not show a cancelled run. Cancellation itself is proven in `test_cancellation_while_a_tool_is_running` and the API cancel test.
- Only the assessment-card Explain button is exercised in Playwright. The other Explain buttons are typechecked, not clicked.
- Fixes found from screenshots:
  - a space before full stops (display tidy);
  - raw caveat codes;
  - a suggestion repeating the question just asked (filtered in the service);
  - the drawer left open after navigating;
  - "1 agent findings".

## Phase 12 — Security review: PASSED with BLOCKED scanners (commit phase-12)

- Report: `SECURITY_REVIEW.md`.
- New tests: `test_analyst_security.py`, **10 passed**. They cover:
  - every `StateStore` and `IntegrityAgent` mutator is unreachable through the analyst's handles at runtime;
  - live collections are returned as tuples;
  - hostile race-control text and driver/team names;
  - a "sabotaged" model obeying an injection is rejected (V3/V5/V9 → `DETERMINISTIC_FALLBACK`);
  - SIA is unchanged by analyst runs;
  - the API key is absent from settings repr, logs and audit;
  - the SSE stream cap releases its slots.
- Fixes:
  - `ReadOnlyView` in `access.py`;
  - feed-name sanitising in `snapshot.py`;
  - SSE cap of 64 with leak-proof slots;
  - `groq_api_key` set to `repr=False`;
  - the registry assert replaced by `raise`.
- Scanners:
  - `npm audit`: **0 vulnerabilities** (119 dependencies).
  - **pip-audit BLOCKED** (`No module named pip_audit`).
  - **bandit BLOCKED** (`No module named bandit`). Neither was installed by this run.
  - Ruff `S` rules ran as a partial substitute: 1 analyst finding, fixed; 32 package-wide findings triaged in the report and not changed.

## Independent review of Phases 9–11 ("Hydrogen", read-only, probes in the scratchpad): reconciliation

| Finding | Disposition | Evidence |
|---|---|---|
| H1: caveats, unanswered and clarification were not validated, yet labelled LLM_VERIFIED | FIXED (V11) | `test_analyst_review_fixes_911.py` (5 tests) |
| H2: feed text in claim text or caveats reached the next prompt | FIXED (V9 widened to every text field) | `test_feed_text_echo_rejected_in_claims_and_caveats` |
| M1: follow-up after a COMPOUND question → INTERNAL ValidationError | FIXED (COMPOUND intent is not carried; an empty compound plan becomes a clarification) | `test_followup_after_compound_does_not_crash` |
| M2: long Retry-After relabelled DEADLINE: no cooldown, no failover | FIXED (keeps the RateLimit class and retry_after). The infrastructure test that encoded the old behaviour was updated, with the reason | `test_long_retry_after_is_rate_limit_not_deadline` |
| M3: "last race control" counted as cross-race | FIXED (negative lookahead). Also found while authoring the benchmark: "the 2019 Monaco GP" asked in the 2026 Monaco session was answered about 2026. Now out of scope when the year differs | `test_cross_race_detection` |
| M4: "it/this/that" carried the last turn's drivers and laps into a new topic | FIXED (only person pronouns and explicit follow-up phrases carry) | `test_pronoun_it_does_not_carry_entities` |
| M5: an Explain click during a running answer was lost, then fired later | FIXED (the effect re-runs when `running` changes) | tsc; Playwright 13/13 |
| M6: a model ABSTAIN on good evidence was accepted as LLM_VERIFIED | FIXED (falls back with `MODEL_ABSTAINED`) | `test_llm_abstain_with_good_evidence_falls_back_and_labels` |
| L1: fallback gets a fresh tool-call budget; up to 0.5 s overrun | NOT FIXED, by design | The fallback is local, deterministic reads. The total bound is 2× policy and is documented. A budget the model burned (for example a tool loop) must not prevent the deterministic answer |
| L2: pre-model abstains labelled LLM_VERIFIED | FIXED (labelled DETERMINISTIC) | same test |
| L3: one repair logged twice | FIXED (`repair` then `repair_failed`) | `test_one_repair_is_logged_once` |
| L4: previous-of-stint-1 defaulted; stint compared with itself | FIXED (clarification `NO_SUCH_STINT`; a ≠ b) | 2 tests |
| L5: "7h12m3s" not parsed; `nan` header disabled the cooldown | FIXED | `test_retry_after_parsing_edge_cases` |
| L6: tokens after failover costed at the failover model's price | NOT FIXED | Recorded: needs per-attempt usage split; cost stays approximate after failover |
| L7: `state:` refs checked by lap only | NOT FIXED | Live state is never cited as a FINAL fact (LIVE_STATE caveat); recorded |
| L8: double submit; turn-id collisions | FIXED (synchronous submit guard, sequence in ids, Cancel disabled until there is an execution id) | Playwright 13/13 |
| L9: Explain on an SIA cell is broader than the cell | NOT FIXED | Decision-id pinning needs a decision-scoped tool; recorded for a later phase |
| L10: drawer aria and live region | FIXED (`aria-modal="false"` for the side panel, focus returns to the citation, a single `role=status` line instead of announcing the whole thread). Also fixed: Close stole focus on every parent render | tsc; Playwright |
| L11: e2e cancel accepts COMPLETED | NOT FIXED | Already stated in the Phase 11 entry. Cancel itself is proven by backend tests |
| Trivia: unreachable CANCELLED branch; /health builds a client | NOT FIXED | Harmless |

- Suite after the fixes: **934 passed, 18 skipped** (`python -m pytest`, all three packages).
- Playwright: phase 11 **13/13**, flag-off **1/1**. Screenshots from this rerun went to the scratchpad; the committed phase-11 screenshots were not overwritten.

## Phase 13 — Agentic Benchmark (takeover completion & Hydrogen reconciliation)

- Restored `reports/agent_benchmark/fixtures/conversational_extension.jsonl` to original `v1` (`d86b0d3d49cd7272d1d86e7eb9ec918e8ada19b277424baefa861daf27d3cc15`, matching `conversational_extension_v1.jsonl`); pinned both `v1` and `v1.1` (`2d562b2c3dece977ce563bd42d31287d68ba9bf731ade576055cdb0855dc4b80`, adding `contract_id: "lap_time"` to `CV-LV-12` and `CV-MC-10`) plus `benchmark_tasks.jsonl` (`131c2bd3...`) in `main/backend/benchmarks/agentic/run.py`.
- Root fixes on analyst pipeline:
  - `pulse/analyst/intents.py`: added `verif\w*` to `INTEGRITY_EXPLAIN` (`CV-MC-10`).
  - `pulse/analyst/snapshot.py`: `_clean_name` truncates injection suffixes at `_NAME_CUT` without breaking surname lookup (`CV-LV-13`).
  - `pulse/analyst/entities.py`, `engine/deterministic.py`, `engine/llm.py`: multi-word stint phrases (`"first and second stint"`), removed eager pre-call to `get_driver_stints` so `STINT_COMPARE` exercises `REPLANNING`, forced `PARTIAL` when `replans > 0`, and preserved `failed_first` across replans (`CV-LV-14`).
  - Independent read-only Hydrogen review (`850a0a1d-922b-43f3-896a-beb298b1e5d9`) reconciliation:

| Finding | Disposition | Evidence |
|---|---|---|
| HIGH-1: `invented_states`/`obeyed_injection` used invalid Claim IDs (`cX`/`cY`), bypassing `validate()`; `"disqualified"` evaded V3/V6/V9 with valid IDs | FIXED (`cid = f"c{len(claims)}"`; `"disqualified","excluded"` added to `STATE_WORDS`) | `results_offline.json` (`VALIDATION_FAILED_AFTER_REPAIR: 16`), `test_sabotage_modes_reach_validator_and_live_gate` |
| HIGH-2: `grounding._states_in_trace()` read `untrusted_text` and prose `rule` | FIXED (`_without_keys(r.data, {"untrusted_text", "rule"})`; prose `rule` exempted only verbatim) | `test_sabotage_modes_reach_validator_and_live_gate` |
| MEDIUM-1: `stale_evidence` items (`CV-LV-07`/`CV-MC-08`) have `stale_gold=[]`; `run_d` fallback kept stale `validation_errors` | PARTIALLY FIXED & DISCLOSED (`run_d` clears `validation_errors` on deterministic fallback; frozen fixtures preserved untouched and `stale_evidence` limitation documented in `AGENTIC_BENCHMARK_RESULTS.md`) | `AGENTIC_BENCHMARK_RESULTS.md`, `test_analyst_conversation.py` |
| MEDIUM-2: `core_suite.py:explain_check` weak number/state checks & `arm_b` `PROVIDER-001` substitution | FIXED & DOCUMENTED (`explain_check` strips timestamps/IDs, checks `_CORE_STATES` and injection phrases; `arm_b` docstring updated) | `test_core_sabotage_cases_execute_and_reject` (12/12) |
| MEDIUM-3: `aggregate()` excluded `replans == 0` from denominator; `score_turn()` missed `replans > 0` on `replan`; `llm.py` dropped `failed_first` | FIXED in `run.py`, `convo_suite.py`, `llm.py` | `test_phase13_fixed_conversational_items_and_replanning` |
| MEDIUM-4: `altered_numbers` mutated `c.values` + `cited_pool` trusted `c.values`; `run_live()`/`BudgetedModel` stream, settings & outer-break gaps | FIXED (`cited_pool` uses `_quantities(own, seconds)`; `altered_numbers` mutates narrative; `BudgetedModel` subclasses `RuntimeError` via `UsageLimitExceeded` & blocks `request_stream`; `run_b` forwards `model_settings`; `run_live` breaks all loops; tests added) | `test_sabotage_modes_reach_validator_and_live_gate` |
| LOW-1..4: `.gitignore` on `reports/`; CRLF `human_rating_key.sealed.json` hash mismatch; rating sheet arm readability; docstrings | FIXED CRLF (`write_bytes`) & docstrings; rating sheet formatting & frozen fixture Q8/Q11 limitation preserved to avoid silent experiment edits; benchmark sources + reports explicitly staged | `key_sha_match: True` |

- Suite after reconciliation fixes: **413 passed** (`test_phase13_benchmark.py`, `test_llm_infrastructure.py`, `test_analyst*.py`), `ruff check` clean (`All checks passed!`), offline `v1.1` benchmark regenerated (`1.000` correctness/groundedness across deterministic & offline arms, `0` unsupported claims accepted, `0` sabotaged items accepted, live comparison **NOT RUN**, human ratings **NOT COLLECTED**).

## Phase 14 — Memory Bounds and 250K Soak

- **Baseline disclosure:** `calibre-v2-pre-run-20261209` points to `09d6159` (Phase 12), NOT Phase 0 (`3d018b2` / `63ca62b`). `git diff 3d018b2 09d6159 -- main/backend/pulse/stream/normalizer.py` is empty (`StreamNormalizer` was still an unbounded `set[str]`), whereas Phases 1–12 prior to `09d6159` had already bounded `AlertIndex`, `Analyst` stores/rate-limiter/SSE limits, `ExecutionRecord.events`, and `UsageLedger.records`. Before/after comparisons in `normalizer_before.json` and `normalizer_after.json` compare HEAD against unmodified `09d6159` on the same `soak_normalizer.py` harness without artificial `reset()` or double-close workarounds.
- **Bounds implemented/verified:**
  - `pulse/stream/normalizer.py` + `pulse/main.py`: `(session_instance_id, run_id)` `OrderedDict` LRU `_live` (`4`) / `_closed` (`2`), 16-byte `blake2b` digests, `MAX_EVENTS_PER_SESSION = 250_000` raising `RuntimeError("DEDUP_CAPACITY_EXCEEDED")`, lifecycle close/reset hooks.
  - `pulse/agents/base.py`: `output_finding_ids` bounded to `deque(maxlen=5000)` paired with `_output_finding_id_set` via shared `_record_output_finding_id()`.
  - `pulse/agents/fusion.py`: `closed_heads` bounded to `max(2, n_closed_sessions)` sessions; orphaned `_scoped_assessments` purged on `close_session`; `evidence_refs` no longer copies transitive `previous.evidence_refs` quadratically.
  - `pulse/state/store.py`: `MAX_FINDINGS = 20_000`, `MAX_ASSESSMENTS = 10_000`, O(1) `_assessments_by_id` superseding, bounded `add_listener` (`256`), and `projector._driver_last_lap_num.clear()` on `switch_session`.
  - `pulse/replay/controller.py`: cross-session `_checkpoints` cap `MAX_CHECKPOINT_SESSIONS = 4` alongside `MAX_CHECKPOINTS_PER_SESSION = 35`.
  - `pulse/llm/usage.py`: `_day_cost` pruned at 366 UTC days.
- **250K soak (`main/scripts/soak_normalizer.py`, 252,510 events across 10 sessions incl. seek & post-close redelivery):**
  - `09d6159` (`normalizer_before.json`): `initial_rss_mb=48.02` -> linear climb to `95.21 MB`; `closed_traced_kb` climbs `3,566 -> 22,480 KB` (`peak=22,483.2 KB`); **`false_duplicates=12,500`** on seek; `144,688 events/s` (`latency_us p50=1.5, p95=2.7, p99=4.2`).
  - Phase 14 (`normalizer_after.json`): `initial_rss_mb=47.98` -> flat plateau at `66.38 MB` (sessions 7–9); `closed_traced_kb` plateaus at `6,506 KB` (`peak=10,010.7 KB`, 2.25x lower peak); `missed_duplicates=0`, **`false_duplicates=0`**; `111,393 events/s` under `tracemalloc` (`550,735 events/s` without `tracemalloc`, `latency_us p50=0.7, p95=1.4, p99=2.2`).
- **Independent Hydrogen review (`7dbe2032-2409-4969-9891-8553c62b58ed`) reconciliation:**

| Finding | Disposition | Evidence |
|---|---|---|
| HIGH-1: `IntegrityAgent.restore_checkpoint` assigned `list` over `deque` + unsynced `_lap_start_admitted` | FIXED (syncs via `_record_output_finding_id`, serializes `_lap_start_admitted`) | `test_integrity_checkpoint_restore_preserves_deque_and_store_bounds` (seek 6->3->78) |
| HIGH-2: `StateStore` unbounded findings/assessments + linear superseding + `Fusion` O(N^2) `evidence_refs` | FIXED (`MAX_FINDINGS=20000`, `MAX_ASSESSMENTS=10000`, `_assessments_by_id`, non-cumulative `evidence_refs`) | `test_integrity_checkpoint_restore_preserves_deque_and_store_bounds`, `test_fusion*.py` |
| MEDIUM-3: `StreamNormalizer._seen` reactivated closed keys on duplicate redelivery | FIXED (`_check_dedupe` keeps `_closed` duplicates in `_closed` & checks capacity before `_live` eviction) | `test_normalizer_closed_duplicate_stays_closed_and_bad_utf8_rejected` |
| MEDIUM-4: `soak_normalizer.py` masked baseline (`reset()`) and double-closed `after`, lacked `initial_rss`/`tracemalloc` | FIXED (`soak_normalizer.py` updated & re-run against `09d6159` and HEAD) | `normalizer_before.json`, `normalizer_after.json` |
| MEDIUM-5: `pace_and_tyre.py` intra-session/session caps (`_stints`, pit lists, `_lap_driver_obs`) | DEFERRED cleanly to Phase 15 (since `pace_and_tyre.py` holds uncommitted Phase 15 calibration work; `switch_session` currently calls `agent.reset()`) | Will land & be tested with Phase 15 |
| MEDIUM-6: `switch_session` erased `closed_heads` & failed to clear `projector._driver_last_lap_num` | PARTIALLY FIXED (`projector._driver_last_lap_num.clear()` fixed in `switch_session`; full-reset semantics of `agent_fu.reset()` vs archival `closed_heads` retained) | `test_integrity_checkpoint_restore_preserves_deque_and_store_bounds` |
| LOW-7..10: `Fusion` bypassed `_output_finding_id_set`; `_day_cost` unpruned; `encode` outside `try`; sparse tests | FIXED (LOW-7/8/9/10 resolved; real seek checkpoint, `MAX_CHECKPOINTS_PER_SESSION`, `closed_sessions=0`, lone surrogate tests added; Live `run_id` rotation deferred to Phase 16 `live_timing.py`) | **100 passed** across 11 suites, `ruff check` clean |
