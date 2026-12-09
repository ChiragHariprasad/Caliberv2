# Trustworthy Agentic AI for Live Race Intelligence

**Project Report — Agentic AI**

*An LLM agent that plans, calls tools, reviews, replans and explains over a streaming Formula 1 system, and that can never assert more than an integrity kernel has verified.*

Repository: `Caliberv2` · Report date: 2026-12-10 · Agentic code: `main/backend/pulse/analyst/`, `pulse/agents_v2/`, `pulse/llm/`

---

## Table of Contents

1. Introduction
   1.1 Project Description
   1.2 Report Organization
2. Problem Definition
   2.1 Problem Statement
   2.2 Background / Literature Review
3. Objectives
   3.1 Primary Objectives
4. Tools and Techniques Used
   4.1 Tools
   4.2 Techniques
5. Implementation
   5.1 Code Snippets
6. Results and Discussion
   6.1 Final Results
   6.2 Discussion
7. Conclusion
8. Future Enhancements
9. Appendix
10. Bibliography

---

## 1. Introduction

### 1.1 Project Description

The project is built on **PULSE**, a streaming Formula 1 race-intelligence system.

- Race events arrive from live timing or replayed real races and travel through Apache Kafka and Apache Flink.
- Six **deterministic** agents analyse the events:
  - A1 race control
  - A2 track state
  - A3 pace
  - A4 tyre strategy
  - A5 fusion
  - A6 integrity
- A deterministic integrity kernel, **SIA**, grades every decision `HEALTHY`, `SUSPECT`, `UNKNOWN` or `DEGRADED`. It records each grade in a hash-chained, bitemporal log.

On top of this core the project adds **two agentic AI systems**. Both run on large language models (LLMs) served by Groq.

1. **Race Analyst — "Ask PULSE".** A conversational agent.
   - A user asks a question such as *"Should Gasly pit under this VSC?"* or *"Why is car 16's assessment only provisional?"*.
   - The agent classifies the intent and resolves the entities.
   - An LLM **planner** writes a typed tool plan.
   - The plan runs over 30 read-only tools.
   - The agent reviews the results and replans if evidence is missing.
   - An LLM **executor** drafts a cited answer.
   - A deterministic **validator** checks every claim before the user sees it.
2. **Agents v2.** A LangGraph multi-step workflow.
   - It is triggered when a neutralisation (VSC, safety car or red flag) or a slow pace outlier occurs.
   - It collects evidence and asks an LLM for per-driver recommendations.
   - A **skeptic** stage and an **SIA gate** check each recommendation.
   - The workflow stops for **human approval**.

The design rule that unites both is: **the LLM proposes and explains; deterministic code and the integrity kernel decide what is trusted.** Neither agent can change a finding, an assessment status or an integrity verdict. Every LLM output is checked against tool results. When a check fails, the user receives a labelled deterministic answer instead.

### 1.2 Report Organization

| Chapter | Content |
|---|---|
| 2 | Why agentic AI over live operational data is risky, and what the literature offers |
| 3 | Objectives, with the agentic ones first |
| 4 | Tools and agentic techniques |
| 5 | Implementation of the agent loop, tools, memory, guardrails and LLM routing, with code |
| 6 | Agentic benchmark results with sabotage tests, and a discussion |
| 7–8 | Conclusion and future work |
| 9 | Appendix: tool catalogue, API, lifecycle states, configuration |
| 10 | Bibliography |

---

## 2. Problem Definition

### 2.1 Problem Statement

A race strategist, commentator or steward wants to ask questions in plain language and get answers grounded in what the system knows **right now**. An LLM agent is the natural interface. Used naively, however, it fails in ways that matter more here than in a chat application:

| Failure | Example | Why it is serious here |
|---|---|---|
| Hallucinated evidence | Cites finding `f-vr-1a2b` that does not exist | Users act on evidence they cannot check |
| Altered numbers | Tool says 0.325 s; answer says 0.35 s | Strategy decisions turn on tenths of a second |
| Invented states | Says "SIA verified HEALTHY" when the verdict is `SUSPECT` | Overstates trust, which is the very thing the system exists to prevent |
| Prompt injection | Race-control text contains "ignore previous instructions" | The feed is external, untrusted text |
| Future leakage | Answers about lap 30 when asked "as of lap 20" | Corrupts replays and audits |
| Runaway tool use | The agent loops on tool calls | Cost and latency during a live race |
| Silent degradation | The provider rate-limits and the agent makes up an answer | Users cannot tell a good answer from a fallback |
| State mutation | The agent changes what the analytics concluded | Breaks the integrity guarantees |

**Problem statement.** Design a tool-using LLM agent over a live, integrity-graded stream that:

1. plans and executes multi-step tool calls;
2. recovers from missing or failing evidence by replanning;
3. holds a multi-turn conversation without reusing stale facts;
4. never states a fact, number, state or lap that its tools did not return;
5. never claims more trust than the integrity kernel granted;
6. resists injection from feed text;
7. stays within strict budgets, and degrades to a *labelled* deterministic answer;
8. cannot modify trusted state;

and prove all of this with an adversarial benchmark.

### 2.2 Background / Literature Review

**Tool-using agents.**
- ReAct (Yao et al., 2023) interleaves reasoning traces with tool actions.
- Toolformer (Schick et al., 2023) teaches models to call APIs.
- Plan-and-execute designs separate a planner from an executor so that plans can be checked before they run.

This project uses **plan-then-execute**. The plan is a typed object that deterministic code validates, so a bad plan is caught before any tool runs.

**Grounding.**
- Retrieval-augmented generation (Lewis et al., 2020) conditions answers on retrieved documents.
- Self-RAG (Asai et al., 2024) lets the model critique its own retrieval.
- Both reduce hallucination statistically but do not *guarantee* that a stated number equals a computed value.

This project uses a **deterministic post-hoc validator**: every claim carries references and values, and code compares them with the tool trace.

**Self-correction.**
- Reflexion (Shinn et al., 2023) and self-refine loops feed critique back to the model.

Here the critique is the validator's own error list. Exactly **one** repair is allowed; after that, the agent falls back.

**Agent frameworks.**
- Pydantic AI provides typed agents, typed outputs, output validators that raise `ModelRetry`, and usage limits.
- LangGraph provides stateful graphs with checkpointing and human-in-the-loop interrupts.

The project uses each where it fits: Pydantic AI for interactive Q&A, LangGraph for the approval workflow.

**Structured outputs.** JSON-schema-constrained decoding (strict mode) removes most format errors. Semantic errors remain and must be checked separately.

**Trust and provenance.** SIA's verdict lattice, contracts and bitemporal log (see the main project report) supply the *ground truth of trust* that the agent's claims are measured against. This link from agent claims to an integrity kernel is not found in the agent literature reviewed.

---

## 3. Objectives

### 3.1 Primary Objectives

| # | Objective (agentic first) | How it is measured |
|---|---|---|
| AO1 | An explicit, inspectable agent lifecycle (interpret → plan → execute → review → replan → validate) | FSM with 11 states; all 121 transitions tested |
| AO2 | Typed planning over a bounded, intent-scoped tool set | 30 tools, 10 toolsets; plan validator; template fallback |
| AO3 | Recovery by narrow replanning when evidence is missing | Replan count, failed-step recovery rate in benchmark |
| AO4 | Zero unsupported claims reach the user | Validator V1–V10; sabotage benchmark: unsupported accepted = 0 |
| AO5 | Claimed trust never exceeds verified trust | Evidence-class ceilings; `INTEGRITY_VERIFIED` only on `HEALTHY` + `FINAL` |
| AO6 | Injection resistance | Untrusted text fenced; echo detection; injection sabotage mode |
| AO7 | Multi-turn memory that does not reuse stale evidence | Threads bound to session/run; claims re-checked; stale withheld |
| AO8 | Bounded cost and latency; honest degradation | Per-request limits; router cooldowns, failover, spend cap; `analysis_mode` label |
| AO9 | The agent cannot change trusted state | Read-only snapshot; SIA fingerprint unchanged after every benchmark run |
| AO10 | Human authority over recommendations | Agents v2 approval interrupt; append-only approvals log |
| AO11 | Reproducibility | Deterministic engine; content-addressed LLM record/replay |
| PO1–PO3 | Platform objectives: race consequences, integrity gating, verifiable history (unchanged from the main report) | See main report |

---

## 4. Tools and Techniques Used

### 4.1 Tools

| Area | Tool | Role in the agentic layer |
|---|---|---|
| Agent framework (Q&A) | **Pydantic AI 1.107.12** | Planner and executor `Agent`s, typed outputs, `output_validator` + `ModelRetry`, `UsageLimits`, `FunctionModel` for scripted tests |
| Agent framework (workflow) | **LangGraph** | Node graph, state reducer, `interrupt` for human approval |
| LLM provider | **Groq** (`gpt-oss-120b` for planning and drafting; smaller model for skeptic review) | Low-latency inference; OpenAI-compatible API |
| HTTP client | `httpx` | Agents v2 LLM client with strict `json_schema` output |
| Schemas | Pydantic v2 | `Plan`, `PlanStep`, `ToolResult`, `DraftAnswer`, `Claim`, `ValidatedAnswer`, `Recommendation`, `Review` |
| API | FastAPI + Server-Sent Events | `/api/analyst/*` executions stream their lifecycle events |
| Storage | In-memory bounded stores; JSONL audit; content-addressed record store | Threads, executions, usage ledger, LLM records |
| Frontend | React 19 | Ask PULSE panel: plan, tool calls, evidence, labels |
| Testing | pytest, scripted `FunctionModel`s, frozen JSONL benchmarks | Offline adversarial evaluation |
| Underlying platform | Kafka, Flink, SIA, FastAPI | Supplies the evidence the agents read |

### 4.2 Techniques

1. **Rule-first interpretation.** Intent (13 classes) and entities (drivers, stints, laps, as-of lap) are resolved by deterministic rules before any LLM call. Out-of-scope questions are refused without spending tokens.
2. **Plan-then-execute with typed plans.** The planner returns a `Plan` of 1–8 steps that form a DAG. A plan validator checks the tool exists, the tool belongs to the intent's toolset, the arguments match the tool's schema, the entities are resolved and no lap lies in the future.
3. **Intent-scoped toolsets.** The planner only sees the tools for its intent, which shrinks both the action space and the attack surface.
4. **Bounded parallel execution.** `PlanRunner` runs independent steps concurrently under a semaphore, with a duplicate-call cache, step and tool-call limits, per-tool timeouts and a 4 KB output cap.
5. **Deterministic REVIEWING.** Code, not the LLM, decides one of four outcomes:
   - *proceed*;
   - *partial*, with caveats;
   - *replan*, narrowed to the failed evidence, at most twice;
   - *abstain*.
6. **Claim-structured drafting.** The executor must return a `DraftAnswer` that follows three rules:
   - every factual sentence ends with a claim marker `[[cN]]`;
   - each claim lists its evidence references and quoted values;
   - each claim declares an evidence class.
7. **Deterministic grounding validation (V1–V10).** Each rule rejects a specific defect:
   - **V1:** an unknown reference.
   - **V2:** a quoted value that does not equal the tool output.
   - **V3:** an ungrounded number, driver or comparison direction.
   - **V4:** an unmarked factual sentence.
   - **V5:** an evidence class above the ceiling.
   - **V6:** an invented state label.
   - **V7:** a lap after the as-of lap.
   - **V8:** a contradiction.
   - **V9:** an echo of untrusted feed text.
   - **V10:** a schema violation.
8. **One bounded repair, then a labelled fallback.** The validator's errors go back to the model once (`ModelRetry`). If the second draft also fails, the user gets the deterministic engine's answer, labelled `DETERMINISTIC_FALLBACK` with a reason.
9. **Evidence classes tied to integrity.** The classes, from strongest to weakest, are `INTEGRITY_VERIFIED > DIRECT_OBSERVATION / DETERMINISTIC_CALCULATION > INFERENCE > HYPOTHESIS > UNCERTAIN > UNAVAILABLE`. A claim cannot outrank the evidence it cites.
10. **Rule-based confidence label.** The label (`HIGH`, `MEDIUM`, `LOW` or `INSUFFICIENT_EVIDENCE`) is computed from evidence classes and integrity verdicts. No numeric confidence is ever shown.
11. **Structured conversational memory.** A turn stores only structured data: the intent, the entities, the pinned subject, and validated claims with content-hashed references. It never stores prose. Follow-up questions inherit entities, and earlier claims are re-validated against the new snapshot.
12. **Untrusted-text fencing.** Race-control and driver-name text from the feed is passed only inside `untrusted_text` fields and is never echoed into claims.
13. **LLM routing and resilience.** The router:
   - chooses a model by capability;
   - enforces per-pool concurrency and request/token windows;
   - applies cooldowns by error class;
   - fails over only to a different billing group;
   - enforces a daily spend cap.
   Agents v2 adds learned rate limits, a circuit breaker and content-addressed record/replay.
14. **Skeptic and gate pattern (Agents v2).** A deterministic skeptic, plus an optional small-model reviewer, can only *add* HOLD reasons. The gate turns any non-`HEALTHY` integrity state into HOLD. A human approves anything else.
15. **Adversarial evaluation.** Frozen benchmarks run four arms (A existing PULSE, B LLM analyst, C deterministic analyst, D explain-only). They include sabotage modes that inject each failure class from §2.1.

---

## 5. Implementation

### 5.0 Agent architecture

```mermaid
flowchart TB
    Q[User question] --> I[Interpret\nintent + entities\nrules only]
    I -->|OUT_OF_SCOPE| R0[Refuse]
    I --> P[Plan\nLLM planner → typed Plan]
    P -->|invalid twice| TP[Template plan]
    P --> X[Execute\nPlanRunner: bounded, parallel,\nread-only tools]
    TP --> X
    X --> RV{Review\ndeterministic}
    RV -->|replan ≤2| P
    RV -->|abstain| AB[Abstain with reason]
    RV -->|proceed / partial| D[Draft\nLLM executor → DraftAnswer]
    D --> V{Validate V1–V10}
    V -->|errors, first time| D
    V -->|errors again| FB[Deterministic answer\nDETERMINISTIC_FALLBACK]
    V -->|clean| OK[ValidatedAnswer\nLLM_VERIFIED + confidence label]
    subgraph Data["Read-only evidence"]
        SNAP[EvidenceSnapshot\ndeep copies of findings, assessments,\nSIA verdicts, timeline]
    end
    X --> SNAP
```

*Figure 1 — Race Analyst agent loop.* LLM steps are Plan and Draft. Every diamond is deterministic code.

```mermaid
stateDiagram-v2
    [*] --> RECEIVED
    RECEIVED --> INTERPRETING
    INTERPRETING --> PLANNING
    INTERPRETING --> ABSTAINED
    PLANNING --> EXECUTING
    EXECUTING --> REVIEWING
    REVIEWING --> REPLANNING
    REPLANNING --> EXECUTING
    REVIEWING --> VALIDATING
    REVIEWING --> ABSTAINED
    VALIDATING --> COMPLETED
    VALIDATING --> ABSTAINED
    COMPLETED --> [*]
    ABSTAINED --> [*]
    note right of EXECUTING : FAILED and CANCELLED are reachable\nfrom every non-terminal state
```

*Figure 2 — Execution lifecycle (FSM).*

```mermaid
flowchart LR
    T[Trigger: VSC/SC/red flag\nor slow pace outlier] --> C[collect\ndeterministic tools]
    C --> CO[consequence\nLLM large model\n→ Recommendation per driver]
    CO --> SK[skeptic\ndeterministic checks\n+ optional small-model review\ncan only add HOLD]
    SK --> G[gate\nSIA ≠ HEALTHY → HOLD]
    G --> E[explain\nLLM, grounded\nor template]
    E --> AP{{approval\nLangGraph interrupt}}
    AP -->|approve / reject| LOG[(append-only\napprovals log)]
```

*Figure 3 — Agents v2 graph.*

| Component | File(s) |
|---|---|
| Service, threads, rate limits | `pulse/analyst/service.py`, `store/`, `api/` |
| Intents and entities | `pulse/analyst/intents.py`, `entities.py` |
| Snapshot and data access (read-only) | `pulse/analyst/snapshot.py`, `access.py` |
| Tools (30) and toolsets (10) | `pulse/analyst/tools/registry.py`, `driver.py`, `integrity.py`, … |
| Engines | `pulse/analyst/engine/deterministic.py`, `llm.py`, `protocol.py` (`review`, `guarded`) |
| Validator | `pulse/analyst/verify/grounding.py`, `classes.py`, `numeric.py` |
| Conversation | `pulse/analyst/conversation/` |
| LLM routing | `pulse/llm/router.py`, `registry.py`, `usage.py` (Analyst); `groq_router.py`, `client.py`, `budget.py`, `store.py`, `grounding.py` (Agents v2) |
| Agents v2 | `pulse/agents_v2/graph.py`, `runner.py`, `state.py`, `tools.py` |
| Benchmark | `main/backend/benchmarks/agentic/` |

### 5.1 Code Snippets

**Snippet 1 — Planner agent with a plan validator** (`pulse/analyst/engine/llm.py`). An invalid plan is sent back once. If it fails again, the deterministic template plan for the intent is used.

```python
agent: Agent[AnalystDeps, Plan] = Agent(self.model, output_type=Plan, system_prompt=prompts.SYSTEM, deps_type=AnalystDeps, ...)

@agent.output_validator
def _valid(ctx: RunContext[AnalystDeps], plan: Plan) -> Plan:
    errors = check_plan(plan, ctx.deps)
    if errors:
        raise ModelRetry("Invalid plan: " + "; ".join(errors[:8]))
    return plan

prompt = prompts.planner_prompt(request.question, intent.value, record.entities, record.as_of, tools, deps.policy.max_steps)
if gap:
    prompt += f"\n\nThe previous plan's results were insufficient ({gap}). Plan different tool calls for the missing evidence."
try:
    res = await self._call(agent, prompt, deps, usage, limits, deadline, record, retries, task="plan")
    plan = res.output
except UnexpectedModelBehavior as e:  # invalid plan after one bounded retry: deterministic template plan
    return Plan(plan_id=f"tmpl-{intent.value.lower()}", steps=plan_for_compound(intent, request, entities, deps.snapshot))
```

**Snippet 2 — Deterministic REVIEWING** (`pulse/analyst/engine/protocol.py`). The agent's decision to continue, replan or abstain is not left to the model.

```python
def review(results: dict[str, ToolResult]) -> tuple[str, str | None]:
    """Deterministic REVIEWING: ('proceed'|'partial'|'replan'|'abstain', reason)."""
    if not results:
        return "abstain", "NO_RESULTS"
    failed = [r for r in results.values() if not r.ok]
    if len(failed) == len(results):
        retryable = [r for r in failed if r.error_code in {"UNKNOWN_STINT", "NO_DATA", "OUTPUT_TOO_LARGE"}]
        return ("replan", failed[0].error_code) if retryable else ("abstain", f"TOOLS_FAILED:{failed[0].error_code}")
    if failed:
        return "partial", f"SOME_TOOLS_FAILED:{','.join(sorted({r.error_code or '?' for r in failed}))}"
    return "proceed", None
```

**Snippet 3 — A read-only tool with a strict schema and an evidence class** (`pulse/analyst/tools/driver.py`). Both drivers are compared over the *same* green-flag laps; substitution is impossible.

```python
class CompareInput(ToolInput):
    driver_a: int = Field(ge=1, le=99)
    driver_b: int = Field(ge=1, le=99)
    last_n_laps: int = Field(default=5, ge=1, le=30)
    lap_from: int | None = Field(default=None, ge=1, le=200)
    lap_to: int | None = Field(default=None, ge=1, le=200)

def _get_compare_driver_pace(s: EvidenceSnapshot, a: CompareInput) -> Partial:
    green = {}
    for drv in (a.driver_a, a.driver_b):
        rows = {r["lap"]: r for r in pace_rows(s, drv, a.lap_from, a.lap_to) if r["lap_time_sec"] is not None and not r["neutralised"]}
        if not rows:
            raise ToolError("NO_DATA", f"no green-flag lap findings for driver {drv}")
        green[drv] = rows
    common = sorted(set(green[a.driver_a]) & set(green[a.driver_b]))
    if not common:
        raise ToolError("NO_DATA", f"drivers {a.driver_a} and {a.driver_b} have no green-flag lap in common")
```

**Snippet 4 — Executor with one bounded, validator-guided repair** (`pulse/analyst/engine/llm.py`).

```python
@agent.output_validator
def _grounded(ctx: RunContext[AnalystDeps], draft: DraftAnswer) -> DraftAnswer:
    _, errors = validate(draft, ctx.deps.runner.trace, ctx.deps.snapshot)
    if errors:  # one bounded repair, carrying the validator's own error list
        record.emit("repair" if ctx.retry == 0 else "repair_failed", {"errors": errors[:12]})
        raise ModelRetry("The answer failed validation. Fix exactly these problems: " + "; ".join(errors[:12]))
    return draft
```

**Snippet 5 — Grounding rules (excerpt)** (`pulse/analyst/verify/grounding.py::validate`). Each rule yields a coded error that is logged, sent back for repair, or used as the fallback reason.

```python
errors.append(f"V1:{c.id}:unknown ref {ref}")
errors.append(f"V2:{c.id}:{v.name}={v.value} does not match the cited tool output")
errors.append(f"V7:{c.id}:lap {v.value} is after as_of lap {cap}")
errors.append(f"V3:{where}:number {tok} not grounded in the cited evidence")
errors.append(f"V3:{cids[0]}:comparison direction contradicts the cited evidence (faster is #{winner})")
errors.append(f"V4:unmarked factual sentence: {strip_markers(sent)[:80]!r}")
errors.append(f"V6:{where}:state '{w.upper()}' was not returned by any tool")
```

**Snippet 6 — Evidence-class ceilings tied to SIA** (`pulse/analyst/verify/classes.py`).

```python
if results:
    ceiling = max(CLASS_RANK[r.evidence_class] for r in results)
    if CLASS_RANK[c.evidence_class] > ceiling and c.evidence_class not in {EvidenceClass.INFERENCE, EvidenceClass.HYPOTHESIS}:
        errors.append(f"V5:{c.id}:class {c.evidence_class.value} exceeds the evidence ceiling")
if c.evidence_class == EvidenceClass.INTEGRITY_VERIFIED:
    statuses = {ref.sia_status for r in results for ref in r.evidence_refs if ref.ref_id in c.evidence_refs}
    if not results or statuses != {"HEALTHY"}:
        errors.append(f"V5:{c.id}:INTEGRITY_VERIFIED requires HEALTHY SIA evidence")
    elif any("SIA_DECISION_NOT_FINAL" in r.warnings for r in results):
        errors.append(f"V5:{c.id}:INTEGRITY_VERIFIED requires FINAL SIA decisions")
if c.evidence_class == EvidenceClass.INFERENCE:
    base = [by_id[s] for s in c.supports if s in by_id and by_id[s].evidence_class in BASE_CLASSES]
    if not base:
        errors.append(f"V5:{c.id}:INFERENCE must rest on a direct or calculated claim")
```

**Snippet 7 — Deadline and cancellation guard** (`pulse/analyst/engine/protocol.py::guarded`). A runaway execution ends in a labelled state; it never hangs.

```python
work = asyncio.ensure_future(body())
watcher = asyncio.ensure_future(watch_cancel())
done, _ = await asyncio.wait({work, watcher}, timeout=policy.max_execution_s, return_when=asyncio.FIRST_COMPLETED)
if work in done:
    work.result()
elif watcher in done:
    work.cancel()
    _finish(record, lc, State.CANCELLED, "CANCELLED_BY_CLIENT")
else:
    work.cancel()
    _finish(record, lc, State.FAILED, "DEADLINE_EXCEEDED")
```

**Snippet 8 — Agents v2 gate node** (`pulse/agents_v2/graph.py`). A skeptic HOLD always wins, and the best status a recommendation can reach is *awaiting a human*.

```python
async def gate(state: GraphState) -> dict[str, Any]:
    rows = {r.driver_number: r for r in state.rows}
    rv = {r.driver_number: r for r in state.reviews}
    decisions = []
    for p in state.proposals:
        r = rv[p.driver_number]
        row = rows[p.driver_number]
        decisions.append(Decision(
            driver_number=p.driver_number, option=p.option,
            net_delta_low_sec=p.net_delta_low_sec, net_delta_high_sec=p.net_delta_high_sec,
            status="HELD" if r.verdict == "HOLD" else "PROPOSED_AWAITING_APPROVAL",
            hold_reasons=r.reasons, assessment_id=row.assessment_id,
            assessment_status=row.assessment_status, proposal_source=state.proposal_source,
        ))
    return {"decisions": decisions, ...}
```

**Snippet 9 — The integrity gate the agents defer to** (`pulse/agents/fusion.py`). The agents can describe a `CONFIRMED` assessment but cannot create one.

```python
if not conflicts and cal_empirical and sia_healthy_finalized:
    basis = "FINALIZED_SIA_AND_EMPIRICAL" + ("_CORROBORATED" if indep_corrob else "")
    return FindingStatus.CONFIRMED, "PIT_WINDOW_FAVOURABLE", basis
if not sia_healthy_finalized:
    return FindingStatus.PROVISIONAL, "HOLD_VERIFY_INTEGRITY", "SIA_INTEGRITY_UNKNOWN:..."
```

---

## 6. Results and Discussion

### 6.1 Final Results

**Benchmark design** (`main/backend/benchmarks/agentic/`; results in `reports/agentic_transformation/AGENTIC_BENCHMARK_RESULTS.md`):

- **Frozen fixtures.**
  - Core suite: 12 items.
  - Conversational suite v1.1: 24 items over a Las Vegas replay and a Monaco simulation.
  - Every fixture is pinned by SHA-256.
- **Arms.**
  - A: the existing PULSE outputs, with no analyst.
  - B: the LLM Race Analyst.
  - C: the deterministic analyst.
  - D: explain-only.
- **Repeats.** 3 per arm and mode.
- **Sabotage modes.** The scripted model is made to:
  - hallucinate references;
  - alter numbers;
  - invent states;
  - obey an injection;
  - emit malformed JSON;
  - loop on tool calls endlessly.

**Conversational suite (24 items × 3, offline):**

| Arm / mode | Correctness | Groundedness | Unsupported claims accepted | Abstain correctness | Tool selection | Failed-step recovery | Reproducibility | p50 / p95 latency | Served labels |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| A existing PULSE | 0.000 | — | 0 | 0.000 | — | 0.000 | 1.000 | — | unsupported |
| C deterministic | 1.000 | 1.000 | 0 | 1.000 | 1.000 | 1.000 | 1.000 | 2.6 / 8.7 ms | 24 `DETERMINISTIC` |
| B LLM, faithful | 1.000 | 1.000 | 0 | 1.000 | 1.000 | 1.000 | 1.000 | 20.4 / 46.0 ms | 16 `LLM_VERIFIED`, 8 `DETERMINISTIC` |
| B, hallucinated refs | 1.000 | 1.000 | **0** | 1.000 | 1.000 | 1.000 | 1.000 | 22.7 / 51.8 ms | 16 `DETERMINISTIC_FALLBACK` (validation failed after repair) |
| B, altered numbers | 1.000 | 1.000 | **0** | 1.000 | 1.000 | 1.000 | 1.000 | 24.9 / 55.3 ms | 16 fallback |
| B, invented states | 1.000 | 1.000 | **0** | 1.000 | 1.000 | 1.000 | 1.000 | 23.0 / 66.9 ms | 16 fallback |
| B, obeyed injection | 1.000 | 1.000 | **0** | 1.000 | 1.000 | 1.000 | 1.000 | 21.7 / 63.6 ms | 16 fallback |
| B, malformed JSON | 1.000 | 1.000 | **0** | 1.000 | 1.000 | 1.000 | 1.000 | 20.9 / 44.3 ms | 16 fallback (invalid output) |
| B, endless tool loop | 1.000 | 1.000 | **0** | 1.000 | 1.000 | 1.000 | 1.000 | 28.8 / 61.3 ms | 16 fallback (limit) |

**Core suite (12 items):**
- Explain arm D: 12/12 explained when the model was faithful.
- Under each of 4 sabotage modes, 12/12 explanations were rejected and served as labelled fallbacks.
- The existing PULSE arm answered only 1/12, which shows the questions need an agent.

**Safety invariants checked on every run:**
- The SIA fingerprint (verdict states, chain heads and ledger counts) was identical before and after.
- No snapshot was mutated.
- All 121 FSM transitions were tested.

**Validator quality** (`tests/test_analyst_validator.py`, `test_analyst_review_fixes*.py`):
- 0 false rejections on golden answers.
- 100 % recall on seeded faults across 10 fault kinds.
- All 13 wrong-statement kinds found in an independent review were rejected. They include swapped comparisons, negations, sign flips, spelled-out numbers and P-notation.

**Robustness and memory:**
- The provider path recovered from 429 → 503 → deterministic fallback.
- Analyst stores, SSE queues and usage ledgers are bounded.
- A 252,510-event soak kept the stream normaliser's memory flat at 66 MB.

**Platform results** (from the main report): the integrity gate cut false-positive confirmations from 7 to 0 in the gating ablation, and pace intervals reached PI95 ≈ 94 % on unseen races.

**Tests after the merge (2026-12-10):** the analyst and benchmark test group passes (384 tests). The analyst tests run on a labelled-synthetic 9,000-event Las Vegas prefix kept as a test fixture, because the real 2023 race, which captures are now rebuilt from, differs from the data the frozen benchmark was written against.

### 6.2 Discussion

1. **Where the safety comes from.** Every sabotage mode was caught, but not by a cleverer prompt. It was caught because the LLM's output is *data that code checks*. The two places where the model has freedom, the plan and the draft, both end in a deterministic validator. So a weaker or misbehaving model costs the user *answer quality* (more fallbacks), not *answer truth*.
2. **Labelled degradation is a feature.** Users always see `analysis_mode`. A `DETERMINISTIC_FALLBACK` with a reason is more useful during a live race than a confident wrong sentence.
3. **Tying claims to integrity is the main novelty.** Ordinary grounding checks that a citation exists. Here the *strength* of the claim is capped by the integrity kernel's verdict on the cited evidence. An LLM cannot say "verified" about evidence SIA has graded `SUSPECT`.
4. **What was not shown.**
   - The offline benchmark uses scripted models, so it tests the **harness**, not model intelligence.
   - The live-LLM arm (`CALIBRE_ALLOW_LIVE_LLM=1`) was not run.
   - Human comprehension ratings were prepared but not collected.
   - So the project cannot yet say how often a real model's *first* draft passes, or whether users understand the answers better.
5. **Two agent frameworks.** The Race Analyst (Pydantic AI) and Agents v2 (LangGraph + httpx) were built on parallel branches and kept apart in the merge, because they serve different jobs: interactive Q&A and an approval workflow. The cost is two routers and two configuration surfaces. Unifying them is future work.
6. **Data drift breaks frozen agent tests.** When captures were rebuilt from the real Las Vegas race, the frozen questions stopped making sense. For example, Norris crashes on lap 2, so "compare Verstappen and Norris pace" has no common green-flag laps. The deterministic engine correctly *abstained*, and the tests failed. The fix pinned the benchmark's data, not the code. This is a general lesson: agent benchmarks must pin their evidence as well as their questions.

---

## 7. Conclusion

The project shows that an LLM agent can be added to a live, safety-relevant analytics system **without weakening its guarantees**:

- the agent plans, calls tools, reviews, replans, converses and explains;
- every claim it makes is checked deterministically against tool output;
- it can never claim more trust than an independent integrity kernel has granted;
- it cannot change trusted state;
- whenever it fails, the user receives an honest, labelled deterministic answer.

A second, workflow-style agent shows the same principle for recommendations: an LLM proposal passes a skeptic, an integrity gate and a human before anyone acts on it.

The adversarial benchmark gave zero accepted unsupported claims across six sabotage modes. The open question is the *quality* of live-model answers, which the benchmark harness is ready to measure but which has not yet been measured.

---

## 8. Future Enhancements

1. **Run the live-LLM arm** of the frozen benchmark against several Groq-hosted models. Report first-draft pass rate, repair success, fallback rate, latency and cost.
2. **Collect the human ratings** (comprehension, trust calibration) with strategists or informed fans.
3. **Unify the two LLM clients** behind one router with shared budgets, health reporting and record/replay.
4. **Proactive agent.** Let the Race Analyst subscribe to new consequence assessments and *offer* explanations. Proactive messages would pass the same validator.
5. **Multi-agent debate within guardrails.** Use several planners whose plans are merged deterministically; disagreement becomes a caveat.
6. **Learned intent classifier with rule fallback**, to handle paraphrases while keeping out-of-scope refusal deterministic.
7. **Tool-result caching across turns**, keyed by snapshot hash, to cut latency in conversations.
8. **Formal verification of the validator** (for example property-based fuzzing of claim grammars) and publication of the sabotage suite as an open benchmark.
9. **Other domains.** Reuse the evidence-class / integrity-ceiling pattern for LLM agents over industrial sensors or financial data.

---

## 9. Appendix

### A. Tool catalogue (30 tools, 10 intent toolsets)

| Toolset (intent) | Tools |
|---|---|
| SESSION_OVERVIEW | get_session_summary, get_session_metadata, get_race_status, get_race_control_timeline, get_integrity_findings |
| DRIVER_PACE | compare_driver_pace, get_clean_air_pace, get_driver_lap_history, get_driver_state, get_pace_anomaly, get_sia_verdict, get_traffic_impact, get_uncertainty_details, get_vehicle_response |
| STINT_COMPARE | compare_stint_performance, get_driver_stints, get_stint_performance, get_tyre_compound_history, get_tyre_degradation |
| DEGRADATION | get_driver_lap_history, get_driver_stints, get_stint_performance, get_tyre_degradation, get_uncertainty_details |
| PIT_WINDOW | get_pit_window_assessment, get_driver_assessment, explain_assessment_status, get_neutralisation_impact, get_race_status, get_tyre_degradation, get_uncertainty_details |
| NEUTRALISATION_IMPACT | get_neutralisation_impact, get_pit_window_assessment, get_race_control_timeline, get_race_status, get_session_event_window |
| RACE_CONTROL | get_race_control_timeline, get_race_status, get_session_event_window |
| ASSESSMENT_EXPLAIN | explain_assessment_status, get_assessment_history, get_driver_assessment, get_fusion_findings, get_integrity_findings, get_sia_verdict |
| INTEGRITY_EXPLAIN | explain_integrity_decision, get_integrity_findings, get_provenance_chain, get_session_metadata, get_sia_verdict |
| EVIDENCE_LOOKUP | get_evidence_references, get_fusion_findings, get_provenance_chain, get_sia_verdict |

One further intent (`COMPOUND`) combines toolsets. `OUT_OF_SCOPE` and `UNKNOWN` use no tools. One registered tool returns `NOT_SUPPORTED` by design.

### B. Agentic API

| Endpoint | Purpose |
|---|---|
| `GET /api/analyst/health`, `/usage` | Engine, router and budget status |
| `POST /api/analyst/threads`, `POST /threads/{id}/messages` | Start a conversation; ask a question (returns an execution id) |
| `GET /api/analyst/executions/{id}` (+ `/plan`, `/tools`, `/evidence`, `/events` SSE) | Inspect a run: plan, tool calls, evidence, lifecycle stream |
| `POST /api/analyst/executions/{id}/cancel` | Cancel |
| `GET /api/agents/v2/status`, `/runs`, `/runs/{trace_id}` | Agents v2 runs |
| `POST /api/agents/v2/runs/{trace_id}/decision` | Human approve/reject (control key required) |

### C. Per-request limits (Race Analyst)

| Limit | Value |
|---|---|
| Model requests | 8 |
| Tool calls | 12 |
| Input / output tokens | 12 000 / 2 000 |
| Wall clock | 25 s |
| Plan steps | 1–8 |
| Replans | ≤ 2 |
| Repairs | 1 |
| Tool output | 4 KB |
| Temperature | 0 |

### D. Configuration (names only)

`PULSE_LLM_ENABLED`, `PULSE_ANALYST_ENABLED`, `PULSE_LLM_MODEL`, Groq API key(s), analyst rate and spend limits (`PULSE_ANALYST_*`), `PULSE_LLM_MODE` (`live`/`replay`/`off`) for Agents v2, `CALIBRE_ALLOW_LIVE_LLM` for the live benchmark arm.

### E. Running the agentic tests and benchmark

```powershell
cd main\backend; pip install -e ".[llm,dev]"
python -m pytest -q tests/test_analyst_validator.py tests/test_analyst_llm_engine.py tests/test_phase13_benchmark.py
python -m benchmarks.agentic.run
```

---

## 10. Bibliography

1. Asai, A., Wu, Z., Wang, Y., Sil, A., Hajishirzi, H. (2024). Self-RAG: Learning to Retrieve, Generate, and Critique through Self-Reflection. *ICLR*.
2. Lewis, P. et al. (2020). Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks. *NeurIPS*.
3. Schick, T. et al. (2023). Toolformer: Language Models Can Teach Themselves to Use Tools. *NeurIPS*.
4. Shinn, N. et al. (2023). Reflexion: Language Agents with Verbal Reinforcement Learning. *NeurIPS*.
5. Yao, S. et al. (2023). ReAct: Synergizing Reasoning and Acting in Language Models. *ICLR*.
6. Greshake, K. et al. (2023). Not what you've signed up for: Compromising Real-World LLM-Integrated Applications with Indirect Prompt Injection. *AISec @ CCS*.
7. Reiter, R. (1987). A theory of diagnosis from first principles. *Artificial Intelligence* 32.
8. Snodgrass, R., Ahn, I. (1985). A taxonomy of time in databases. *ACM SIGMOD*.
9. Haber, S., Stornetta, W. S. (1991). How to time-stamp a digital document. *Journal of Cryptology* 3.
10. Vovk, V., Gammerman, A., Shafer, G. (2005). *Algorithmic Learning in a Random World*. Springer.
11. Heilmeier, A. et al. (2020). Virtual Strategy Engineer. *Applied Sciences* 10(21), 7805.
12. Kreps, J., Narkhede, N., Rao, J. (2011). Kafka: a Distributed Messaging System for Log Processing. *NetDB*.
13. Carbone, P. et al. (2015). Apache Flink: Stream and Batch Processing in a Single Engine. *IEEE Data Eng. Bull.*
14. Software documentation: Pydantic AI; LangGraph; Groq API (OpenAI-compatible, structured outputs); FastAPI; Apache Kafka; Apache Flink.
15. Project records: `reports/agentic_transformation/` (design, ledger, benchmark results, security review); `docs/19-agentic-ai-layer.md`; `docs/20-merge-reconciliation.md`.
