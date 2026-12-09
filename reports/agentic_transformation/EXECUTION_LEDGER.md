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
