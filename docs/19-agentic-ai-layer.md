# 19 — The Agentic AI Layer: Race Analyst and Agents v2

> **Status.** Written on 2026-12-10, after the merge of the local agentic work (phases 1–14) with the audit-remediation work (PR #5). It describes the code as merged. Evidence tags as in [00-README.md](00-README.md). Where this file disagrees with older files in this folder, this file is current; the older statements are marked as superseded in [20-merge-reconciliation.md](20-merge-reconciliation.md).

---

## 1. One rule for both layers

**LLMs propose and explain. Deterministic code and SIA decide what is trusted.** [Code: `pulse/agents_v2/graph.py`, `pulse/analyst/engine/llm.py`; Doc: `docs/AGENTS_DESIGN.md`]

The six runtime agents (A1–A6, see [06](06-pulse-agents-and-fusion.md)) stay deterministic. Two LLM-capable layers sit *beside* them, off the hot path. Neither can change a finding, an assessment status or an SIA verdict.

| Layer | What it does | Trigger | Output | Can it change trusted state? |
|---|---|---|---|---|
| **Race Analyst ("Ask PULSE")** | Answers a user's natural-language question about the current race, with cited evidence | A user question (`POST /api/analyst/threads/{id}/messages`) | A `ValidatedAnswer` with claims, evidence refs, confidence label, analysis mode | No. It reads an immutable `EvidenceSnapshot` through `AnalystDataAccess` (deep copies only) |
| **Agents v2 (LangGraph)** | Turns a neutralisation (VSC/SC/red flag) or a slow pace outlier into a per-driver recommendation, reviewed by a skeptic and gated by SIA, waiting for human approval | A4 pit-window findings and A3 pace outliers, debounced | A run record with per-driver `Decision`s | No. Best possible status is `OPERATOR_READY`, and only after a human approves |

```mermaid
flowchart LR
    subgraph Deterministic["Deterministic core (decides)"]
        A1[A1 Event Control] --> A5
        A2[A2 Track State] --> A5
        M[(PaceTyreModel\nshared by A3/A4)] --> A3[A3 Vehicle Response] & A4[A4 Tyre Strategy]
        A3 --> A5[A5 Consequence Fusion]
        A4 --> A5
        A6[A6 Integrity / SIA] --> A5
        A5 --> STORE[(StateStore)]
        A6 --> STORE
    end
    subgraph Agentic["Agentic layers (propose / explain)"]
        SNAP[EvidenceSnapshot\nread-only copy] --> RA[Race Analyst\nplanner → tools → review → executor → validator]
        A4 -. pit-window findings .-> G[Agents v2 graph\ncollect → consequence → skeptic → gate → explain → approval]
        A3 -. pace outliers .-> G
    end
    STORE --> SNAP
    RA --> UI[Ask PULSE UI]
    G --> HUMAN{Human approval}
    HUMAN --> LOG[(agent_approvals.jsonl\nappend-only)]
```

*Figure 1 — Where the agentic layers sit.* Solid arrows carry trusted state. Dotted arrows are read-only triggers. Nothing flows back from the agentic side into the deterministic core.

---

## 2. Race Analyst ("Ask PULSE")

Code: `main/backend/pulse/analyst/` (service, intents, entities, snapshot, tools, engine, verify, conversation, store, api). Design records: `reports/agentic_transformation/*.md`.

### 2.1 The agent loop

Each question becomes an **execution** with an explicit finite-state machine [Code: `analyst/domain/lifecycle.py`]:

`RECEIVED → INTERPRETING → PLANNING → EXECUTING → REVIEWING → (REPLANNING → EXECUTING)* → VALIDATING → COMPLETED | ABSTAINED`, with `FAILED` and `CANCELLED` reachable from any non-terminal state. All 121 (source, destination) pairs are tested.

| Step | What happens | LLM? |
|---|---|---|
| Interpret | Rule-based intent classifier (13 intent classes, e.g. `DRIVER_PACE`, `PIT_WINDOW`, `INTEGRITY_EXPLAIN`, `OUT_OF_SCOPE`) and entity resolver (drivers, stints, laps, as-of lap) | No |
| Plan | Planner agent returns a typed `Plan` (1–8 steps, acyclic). An output validator checks toolset, arguments, entities and the as-of lap; one `ModelRetry`, then a deterministic template plan | Yes (LLM engine) / template (deterministic engine) |
| Execute | `PlanRunner` calls tools in parallel where independent, bounded concurrency, duplicate-call cache, step and tool-call limits | No |
| Review | Deterministic `review()`: proceed, partial, replan (narrowed to the failed evidence, at most 2) or abstain | No |
| Draft | Executor agent writes a `DraftAnswer`; every factual sentence ends with a claim marker `[[cN]]` | Yes (LLM engine) / rendered (deterministic engine) |
| Validate | Deterministic validator V1–V10 (refs exist, values equal tool output, every number grounded, markers present, evidence-class ceilings, no invented status labels, no future laps, no contradictions, no injection echo, strict schema). One repair retry, then labelled fallback | No |

### 2.2 Tools

30 read-only tools, grouped into 10 intent toolsets [Code: `analyst/tools/registry.py::TOOLS`, `TOOLSETS`]. Each tool has a strict Pydantic input (ids, enums, bounded integers; no free text), a timeout, a 4 KB output cap, and an **evidence-class ceiling** (`INTEGRITY_VERIFIED` > `DIRECT_OBSERVATION`/`DETERMINISTIC_CALCULATION` > `INFERENCE` > `HYPOTHESIS` > `UNCERTAIN` > `UNAVAILABLE`). `INTEGRITY_VERIFIED` survives only if every cited SIA decision is `HEALTHY` and `FINAL`. Text from race control is returned only as sanitised `untrusted_text`.

### 2.3 Two engines, one contract

| Condition | Engine | `analysis_mode` |
|---|---|---|
| `PULSE_LLM_ENABLED=false` (default) | Deterministic | `DETERMINISTIC` |
| LLM on but router unhealthy (no SDK, no key, cooldown, spend cap) | Deterministic | `DETERMINISTIC_FALLBACK` |
| LLM on and healthy | Pydantic AI planner/executor | `LLM_VERIFIED`, or `DETERMINISTIC_FALLBACK` on any failure |

The answer always says which engine produced it. Numeric confidence never appears; the confidence label (`HIGH`/`MEDIUM`/`LOW`/`INSUFFICIENT_EVIDENCE`) is rule-based.

### 2.4 Conversation memory

Threads are bound to one `(session_id, run_id)`; a seek, reset or session switch makes the thread `STALE`. A turn stores only structured state (intent, resolved entities, pinned subject, validated claims with content-hashed refs), never prose or question text. Before reuse, every earlier claim is re-checked against the new snapshot; changed evidence is withheld as `stale_claims` [Code: `analyst/conversation/`].

### 2.5 LLM routing and budgets

`pulse/llm/router.py` (`LLMRouter`): capability-matched model selection from `pulse/llm/registry.py`, per-pool concurrency and RPM/TPM windows, cooldowns (auth 300 s, rate limit `Retry-After` or 30 s, network 15 s), failover only to a pool in a **different billing group**, daily spend cap. Per request: 8 model requests, 12 tool calls, 12 000 input / 2 000 output tokens, 25 s wall clock, `temperature=0`.

---

## 3. Agents v2 (LangGraph)

Code: `main/backend/pulse/agents_v2/` (graph, runner, state, tools); LLM client in `pulse/llm/client.py`, `groq_router.py`, `budget.py`, `store.py`, `grounding.py`. Design: [AGENTS_DESIGN.md](AGENTS_DESIGN.md).

Graph: `collect` (calls deterministic tools) → `consequence` (LLM, large model; deterministic fallback) → `skeptic` (deterministic checks plus optional small-model review that can only add HOLDs) → `gate` (deterministic; any non-`HEALTHY` SIA state forces HOLD) → `explain` (LLM, grounded; template fallback) → `approval` (LangGraph interrupt for a human).

Guarantees [Doc: AGENTS_DESIGN.md; Code: tests `test_agents_v2.py`, `test_llm_router.py`]:
1. Every LLM output is a Pydantic model sent as Groq strict `json_schema`.
2. `grounding.py` rejects outputs that cite an id not in the run's evidence or contain a number not in that driver's tool results; the rejected driver falls back to the deterministic result.
3. Numbers come from tools (interval bounds included), so the model copies rather than computes.
4. Every call is stored under `sha256(model, messages, params, schema)` in `data/llm_records/`; `PULSE_LLM_MODE=replay` reads only from that store, so replays are bit-identical with zero network.
5. Rate limits are learned from `x-ratelimit-*` headers; a 429, timeout, open circuit breaker or invalid output degrades to deterministic and is reported on `/api/health`.

Endpoints: `GET /api/agents/v2/status`, `GET /api/agents/v2/runs`, `GET /api/agents/v2/runs/{trace_id}`, `POST /api/agents/v2/runs/{trace_id}/decision` (control key required).

---

## 4. Why two LLM clients exist

They were built in parallel on two branches and merged on 2026-12-09 (see [20](20-merge-reconciliation.md)). They serve different jobs and have different constraints:

| | Race Analyst | Agents v2 |
|---|---|---|
| Job | Interactive Q&A with tool calling | Batched structured recommendation per incident |
| SDK | Pydantic AI (optional `llm` extra) | Plain `httpx` against Groq's OpenAI-compatible API |
| Router module | `pulse/llm/router.py` (`LLMRouter`) | `pulse/llm/groq_router.py` (`GroqRouter`, multi-key) |
| Switch | `PULSE_LLM_ENABLED`, `PULSE_ANALYST_ENABLED` | `PULSE_LLM_MODE=live/replay/off` |
| Replay determinism | Deterministic engine and recorded tool traces | Content-addressed LLM record store |

Unifying them behind one router is listed as future work.

---

## 5. Evaluation (what is and is not shown)

- **Validator** (`tests/test_analyst_validator.py`, `test_analyst_review_fixes.py`): zero false rejections on golden answers from a real Las Vegas replay; every seeded fault (10 kinds, ≥80 mutants) and every one of 13 review-found wrong-statement kinds is rejected.
- **Agentic benchmark v1.1** (`main/backend/benchmarks/agentic/`, results in `reports/agentic_transformation/AGENTIC_BENCHMARK_RESULTS.md`): 12 core items and 24 conversational items, 3 repeats, five sabotage modes (hallucinated refs, altered numbers, invented states, obeyed injection, malformed JSON, endless tool loop). Every sabotaged answer was rejected and served as a labelled deterministic fallback; zero unsupported claims accepted; SIA snapshots unchanged.
- **Not shown:** live LLM accuracy (the live arm needs `CALIBRE_ALLOW_LIVE_LLM=1` and was not run), and human comprehension ratings (rating sheet generated, not collected). Offline runs use scripted models, so they test the *harness*, not model intelligence.
