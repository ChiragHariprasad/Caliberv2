# PULSE / SIA / CALIBRE — Integrity-Gated Formula 1 Race Intelligence

**Project Report**

Repository: `Caliberv2` · Report date: 2026-12-10 · Code state: merge of the agentic work and the audit remediation (see `docs/20-merge-reconciliation.md`)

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

Caliberv2 is a research and demonstration platform for **Formula 1 race intelligence with verifiable evidence integrity**. It has three parts:

- **PULSE.** A streaming application. It ingests race events (laps, positions, pit stops, flags, weather) from the public F1 live-timing feed or from replayed captures of real races, and moves them through **Apache Kafka** and **Apache Flink**. Six deterministic software agents analyse the events and publish per-driver *consequence assessments* — for example, "a pit stop under this Virtual Safety Car is favourable for car 4, saving about 9–12 s". The results appear in a **React** cockpit.
- **SIA (Scoped Integrity Algebra, `sia_core_v3`).** A dependency-free Python kernel that decides, for every decision, whether the evidence behind it is present, fresh, consistent and independently sourced. It returns one of four ordered verdicts, `HEALTHY > SUSPECT > UNKNOWN > DEGRADED`. It records every conclusion in a SHA-256 hash chain on two time axes, so it can answer "what did we conclude, as known at time K?".
- **CALIBRE core.** A library that packs evidence and verdicts into self-verifying archive bundles. A third party can check a bundle offline.

Two **agentic AI layers** sit beside the deterministic core. Both can propose and explain, but neither can change what is trusted:

- **Ask PULSE (the Race Analyst).** It answers natural-language questions with cited evidence.
- **Agents v2.** It turns a neutralisation into per-driver recommendations that a human must approve.

The central idea is that **analytical outputs are gated by evidence integrity**. An assessment can become `CONFIRMED` only in one of two cases:

- the integrity kernel reports `HEALTHY` and final, or
- an independent model lineage corroborates the assessment.

### 1.2 Report Organization

| Chapter | Content |
|---|---|
| 2 | The problem and the literature behind it |
| 3 | Objectives |
| 4 | Tools and techniques |
| 5 | Implementation, with code from the repository |
| 6 | Measured results and an honest discussion |
| 7–8 | Conclusion and future work |
| 9 | Appendix: repository layout, API, configuration, how to run |
| 10 | Bibliography |

---

## 2. Problem Definition

### 2.1 Problem Statement

During an F1 race, events such as a **Safety Car (SC)**, a **Virtual Safety Car (VSC)**, a red flag or a weather change affect every driver at once:

- A pit stop that costs about 20 s under green flag may cost only about 10 s under a VSC.
- Whether a stop pays off depends on each driver's tyre age, degradation, gaps to other cars and whether the driver will rejoin in traffic.

Existing dashboards list these inputs, but they do not explain the consequences for each driver.

Software that does try to explain them faces three problems:

1. **Guesses look like facts.** A heuristic forecast and a measured lap time appear with the same authority.
2. **Independence is illusory.** Most public F1 data derives from one official timing source, so two feeds that agree prove little. Likewise, two analyses built on the same model are not two opinions.
3. **No proof after the fact.** When a conclusion is questioned, nothing shows what evidence the system had, and when it had it.

Adding a large language model (LLM) to explain results adds a fourth problem:

4. **Fluent fabrication.** The model may cite evidence that does not exist, alter numbers, or obey instructions hidden in race-control text.

**Problem statement.** Build a streaming system that turns race events into per-driver consequence assessments, and that:

- grades every assessment by the integrity of its evidence,
- confirms an assessment only on trusted or independently corroborated evidence,
- proves later what was known when, and
- explains its results in natural language without letting the language model decide what is true.

### 2.2 Background / Literature Review

**Race strategy modelling.**
- Heilmeier et al. (2020a) simulate races lap by lap with Monte Carlo methods, covering fuel, tyre wear, pit variance and probabilistic safety cars. This shows that pit loss and uncertainty must be explicit.
- Heilmeier et al. (2020b) train a neural "virtual strategy engineer" that makes pit decisions. It is accurate but hard to inspect.
- Planning approaches (MDP/UCT) show that a globally optimal strategy needs multi-agent rollouts.

PULSE therefore keeps its models inspectable and scopes strategy as **local and advisory**.

**Lap-time baselines and uncertainty.**
- Robust location and scale come from the median and the MAD (Hampel, 1974; Rousseeuw & Croux, 1993).
- Prediction intervals come from split-conformal and empirical-quantile methods (Vovk et al., 2005), which give coverage guarantees without assuming normal errors.
- Degradation slopes are pooled across stints by empirical-Bayes shrinkage (Efron & Morris, 1975).
- Lap residuals are autocorrelated within a stint, so confidence intervals use a block bootstrap (Künsch, 1989).

**Stream processing.**
- Kafka is a durable, partitioned log with consumer groups (Kreps et al., 2011).
- Flink is a stateful stream processor with event-time semantics and checkpoints (Carbone et al., 2015; Akidau et al., 2015).
- Replaying a log to rebuild state is event sourcing (Kleppmann, 2017).

**Evidence integrity and provenance.**
- SIA's four-valued verdict draws on many-valued logic (Belnap, 1977), but unlike Belnap's lattice it is a total order.
- Its diagnosis uses minimal hitting sets of conflicts (Reiter, 1987).
- Its two time axes come from temporal databases (Snodgrass & Ahn, 1985).
- Its tamper evidence comes from hash-linked time-stamping (Haber & Stornetta, 1991).
- Its canonical hashing follows RFC 8785.
- Provenance graphs follow W3C PROV (2013).
- Patents cover verifiable journal databases (US10614239B2), common-cause failure identification (US11567823B2) and race monitoring (US6020851A). None of them combines these ideas into a gate on analytical outputs.

**LLM agents.**
- Tool-using agents interleave reasoning with actions (ReAct; Yao et al., 2023).
- Retrieval-augmented generation grounds answers in documents (Lewis et al., 2020).

Both reduce fabrication but do not *prove* that each number in an answer equals a computed value. That gap motivates a deterministic validator.

---

## 3. Objectives

### 3.1 Primary Objectives

| # | Objective | Measured by |
|---|---|---|
| O1 | One canonical, provenance-carrying event format for every source, with event time, ingest time and replay time kept separate | Schema and tests |
| O2 | Independent specialist analyses fused into explainable, revisable per-driver assessments | Agents A1–A5; immutable revision chains |
| O3 | Never present a guess as a fact | Interpretation labels, finding status, confirmation policy |
| O4 | Verifiable integrity of evidence: verdicts, reasons, hash chain, as-of queries | SIA tests; 0 hash mismatches under load |
| O5 | Reproducible replay and crash recovery | Seek and WAL recovery benchmarks |
| O6 | Fault-tolerant, bounded-memory streaming | Kafka tests; 250 000-event soak |
| O7 | Scientific evidence that the analytics add value, reported honestly against naive baselines | 6-baseline comparison, ablation, 17-race generalisation |
| O8 | A usable cockpit with live updates | React views over Server-Sent Events |
| O9 | Natural-language explanations that are grounded, labelled and unable to change trusted state | Validator tests; agentic benchmark with sabotage |
| O10 | Portable, independently verifiable evidence | CALIBRE bundles and standalone verifier |

---

## 4. Tools and Techniques Used

### 4.1 Tools

| Area | Tool | Use |
|---|---|---|
| Language (backend) | Python 3.12 | PULSE, SIA, CALIBRE |
| Web API | FastAPI, Uvicorn | REST and Server-Sent Events |
| Data models | Pydantic v2 | Envelopes, findings, assessments, plans, answers |
| Streaming | Apache Kafka (KRaft mode), `aiokafka` | Raw and normalised topics, dead-letter queue |
| Stream processing | Apache Flink SQL | Deduplication, routing, event-time race-state stamping |
| Persistence | SQLite (WAL mode) | SIA ledger and write-ahead log, offset deduplication |
| Data sources | F1 live timing (SignalR), FastF1, OpenF1, Jolpica | Live feed; building replay captures from real races |
| Numerics | NumPy, pandas | Evaluation harness |
| LLM (Race Analyst) | Pydantic AI 1.107.12, Groq (`gpt-oss-120b`) | Planner and executor agents (optional `llm` extra) |
| LLM (Agents v2) | LangGraph, `httpx` against Groq's OpenAI-compatible API | Recommendation graph with human interrupt |
| Frontend | React 19, TypeScript 5.7, Vite 6 | Cockpit |
| Testing | pytest, pytest-asyncio, Hypothesis-style property tests, vitest | 68 backend, 8 SIA and 4 CALIBRE test files |
| Containers | Docker Compose | Kafka cluster (1 broker default, 3-broker resilience profile), Flink |
| Quality | ruff, TypeScript compiler | Linting and type checks |

### 4.2 Techniques

1. **Event sourcing and replay.** Every source becomes an `EventEnvelope`. A replay controller re-emits captures with keyframe checkpoints, which makes seeking fast and keeps runs isolated by run id.
2. **Driver-affine partitioning.** Kafka keys are driver numbers, so per-driver order is preserved.
3. **Generational deduplication.** Per-session digest sets (blake2b) are kept in "live" and "closed" generations with fixed caps, so memory stays bounded over long runs.
4. **Event-time race state.** Flink stamps each event with the race state (green, VSC, SC, red) that held at the event's own time.
5. **Disposition accounting.** Every agent records what it did with every event (handled, or ignored with a reason), and a replay must show zero accounting gaps.
6. **Shared pace-and-tyre model.** The model observes each lap once. It provides a robust clean-air baseline (median/MAD), fuel-compensated degradation with shrinkage, and conformal prediction intervals. Pit-loss priors are labelled `PRIOR_UNMEASURED` until they are measured.
7. **Lineage-aware fusion.** Corroboration is counted by model lineage and data origin, not by number of agents.
8. **Immutable revision chains.** Each driver has a PACE chain and a STRATEGY chain. A new revision supersedes only its own chain's head, and superseded revisions are frozen copies.
9. **Contract-based integrity evaluation (SIA).** Evaluation runs in five stages: presence, freshness, consistency, independence and finality. Verdicts are combined with AND = min and OR = max, and the kernel diagnoses faults by minimal hitting sets.
10. **Bitemporal hash chain.** The log has two time axes: valid time and knowledge time. Each record holds the SHA-256 hash of the previous record, computed over canonical JSON.
11. **Agentic planning with deterministic guards.** The agent runs a typed plan, bounded tool execution, deterministic review and replanning, a ten-rule grounding validator, and a labelled fallback.
12. **Record/replay of LLM calls.** Each call is stored under a content address, so offline replays are bit-identical.

---

## 5. Implementation

### 5.0 Architecture

```mermaid
flowchart LR
    SRC[Live timing / replay captures] --> ENV[EventEnvelope]
    ENV --> K[(Kafka raw)] --> FL[Flink: dedupe · route · race state] --> KN[(Kafka normalised)]
    KN --> A1[A1 Event Control] & A2[A2 Track State] & PM[(PaceTyreModel)] & A6[A6 Integrity]
    PM --> A3[A3 Vehicle Response] & A4[A4 Tyre Strategy]
    A6 --> SIA[SIA kernel\nverdict + hash chain]
    A1 & A2 & A3 & A4 --> A5[A5 Fusion]
    SIA -->|gate| A5
    A5 --> ST[(StateStore)] --> API[FastAPI REST + SSE] --> UI[React cockpit]
    ST --> AN[Race Analyst] --> API
    ST --> V2[Agents v2] --> API
```

*Figure 1 — Implementation architecture.* Kafka and Flink can be replaced by an in-memory bus (`PULSE_TRANSPORT_MODE=MEMORY`) for tests and laptops.

| Layer | Main code |
|---|---|
| Contracts | `main/backend/pulse/contracts.py` |
| Streaming | `pulse/stream/` (normalizer, Kafka client, live timing), `pulse/routing.py`, `pulse/stream/flink/` |
| Agents | `pulse/agents/` (event_control, track_state, vehicle_response, tyre_strategy, fusion, integrity) |
| Models | `pulse/analytics/pace_tyre_model.py`, `pace_and_tyre.py` |
| Integrity | `main/sia_core_v3/sia_core/`, adapter `pulse/integrity/` |
| Replay | `pulse/replay/controller.py`, captures in `captures/`, builder `main/scripts/build_captures.py` |
| Agentic | `pulse/analyst/`, `pulse/agents_v2/`, `pulse/llm/` |
| Frontend | `main/frontend/src/` |

### 5.1 Code Snippets

**Snippet 1 — The integrity verdict algebra** (`main/sia_core_v3/sia_core/algebra.py`). A total order makes combination deterministic: a conjunction is only as healthy as its weakest input.

```python
class IntegrityState(IntEnum):
    DEGRADED = 0
    UNKNOWN = 1
    SUSPECT = 2
    HEALTHY = 3

def and_state(*s: S) -> S:
    return min(s) if s else S.HEALTHY

def or_state(*s: S) -> S:
    return max(s) if s else S.DEGRADED

def k_of_n_state(k: int, *s: S) -> S:
    if not s or not (1 <= k <= len(s)):
        raise ValueError(f"k_of_n requires 1 <= k <= n; got k={k}, n={len(s)}")
    return sorted(s, reverse=True)[k - 1]
```

**Snippet 2 — The confirmation gate** (`pulse/agents/fusion.py::_classify_v2_status`). Missing integrity evidence never grants confirmation.

```python
if any(c.startswith("SIA_INTEGRITY_DEGRADED") or c == "CONTRADICTING_EVIDENCE_REJECTED" for c in conflicts):
    return FindingStatus.REJECTED, "REJECTED_INTEGRITY_BREACH", f"Blocked/rejected due to {reason}"

cal_status = str(typed_result(strat_finding).calibration_status or "PRIOR_UNMEASURED")
cal_empirical = "EMPIRICAL" in cal_status and "PRIOR_UNMEASURED" not in cal_status
sia_healthy_finalized, indep_corrob = self._has_positive_corroboration(session_id, driver_number, strat_finding)

if not conflicts and cal_empirical and sia_healthy_finalized:
    basis = "FINALIZED_SIA_AND_EMPIRICAL" + ("_CORROBORATED" if indep_corrob else "")
    return FindingStatus.CONFIRMED, "PIT_WINDOW_FAVOURABLE", basis
if not cal_empirical:
    return FindingStatus.PROVISIONAL, "ADVISORY_PRIOR_UNMEASURED", "UNCALIBRATED_PRIOR_BASELINE"
if not sia_healthy_finalized:
    return FindingStatus.PROVISIONAL, "HOLD_VERIFY_INTEGRITY", "SIA_INTEGRITY_UNKNOWN:..."
```

**Snippet 3 — Corroboration counted by model lineage** (`pulse/agents/fusion.py::_has_positive_corroboration`). Two agents reading the same model count as one source.

```python
own = self._lineage(current_finding)
recent = [f for f in self._buf(session_id, driver_number) if self._lineage(f) != own]
distinct_calibrated_agents = len({
    self._lineage(f)
    for f in recent
    if f.assessment_status in {FindingStatus.CONFIRMED, FindingStatus.OBSERVED}
    and not self._finding_missing_telemetry(f)
})
return sia_healthy_finalized, (has_calibrated_pace or distinct_calibrated_agents >= 1)
```

**Snippet 4 — Bounded, per-session deduplication** (`pulse/stream/normalizer.py::_check_dedupe`). Closed sessions keep their digests, so a redelivery after a seek is still caught, but the closed generation never grows without bound.

```python
key = (envelope.run.session_instance_id, envelope.run.run_id)
if key in self._live:
    self._live.move_to_end(key)
    seen = self._live[key]
elif key in self._closed:
    seen = self._closed[key]
    if digest in seen:
        return True
    ...
else:
    if len(self._live) == self.max_live_sessions:
        self._retain(next(iter(self._live)))
    seen = self._live[key] = set()
if digest in seen:
    return True
if len(seen) >= self.events_per_session:
    raise RuntimeError("DEDUP_CAPACITY_EXCEEDED")
seen.add(digest)
```

**Snippet 5 — Evidence-class ceilings in the answer validator** (`pulse/analyst/verify/classes.py::check_classes`). An LLM claim cannot be more trusted than the evidence it cites.

```python
if results:
    ceiling = max(CLASS_RANK[r.evidence_class] for r in results)
    if CLASS_RANK[c.evidence_class] > ceiling and c.evidence_class not in {EvidenceClass.INFERENCE, EvidenceClass.HYPOTHESIS}:
        errors.append(f"V5:{c.id}:class {c.evidence_class.value} exceeds the evidence ceiling")
if c.evidence_class == EvidenceClass.INTEGRITY_VERIFIED:
    statuses = {ref.sia_status for r in results for ref in r.evidence_refs if ref.ref_id in c.evidence_refs}
    if not results or statuses != {"HEALTHY"}:
        errors.append(f"V5:{c.id}:INTEGRITY_VERIFIED requires HEALTHY SIA evidence")
```

**Snippet 6 — One bounded repair, then a labelled fallback** (`pulse/analyst/engine/llm.py`). The validator's own error list goes back to the model once.

```python
@agent.output_validator
def _grounded(ctx: RunContext[AnalystDeps], draft: DraftAnswer) -> DraftAnswer:
    _, errors = validate(draft, ctx.deps.runner.trace, ctx.deps.snapshot)
    if errors:  # one bounded repair, carrying the validator's own error list
        raise ModelRetry("The answer failed validation. Fix exactly these problems: " + "; ".join(errors[:12]))
    return draft
```

**Snippet 7 — Deterministic review of tool results** (`pulse/analyst/engine/protocol.py::review`).

```python
def review(results: dict[str, ToolResult]) -> tuple[str, str | None]:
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

**Snippet 8 — The Agents v2 gate node** (`pulse/agents_v2/graph.py`). A skeptic's HOLD always wins, and nothing is final until a human approves it.

```python
async def gate(state: GraphState) -> dict[str, Any]:
    ...
    for p in state.proposals:
        r = rv[p.driver_number]
        decisions.append(Decision(
            driver_number=p.driver_number, option=p.option,
            net_delta_low_sec=p.net_delta_low_sec, net_delta_high_sec=p.net_delta_high_sec,
            status="HELD" if r.verdict == "HOLD" else "PROPOSED_AWAITING_APPROVAL",
            hold_reasons=r.reasons, ...))
```

---

## 6. Results and Discussion

### 6.1 Final Results

**Analytics accuracy and calibration** (`reports/benchmarks/`). The targets are green-flag, non-pit, clean-air laps.

| Comparison | Previous-lap baseline | Revised PULSE |
|---|---|---|
| Leave-one-race-out, 5 races, each model on its own laps | MAE 0.805 s, PI95 93.5 %, width 13.8 s | **MAE 0.509 s, PI95 93.9 %, width 3.28 s** |
| Unseen 2023–24 races, own laps | MAE 0.584 s, PI95 91.9 % | MAE 0.529 s [0.486, 0.574], PI95 94.4 % [93.7, 95.1] |
| Unseen 2023–24, identical 4 594 laps | **MAE 0.486 s**, PI95 92.9 %, width 4.08 s | MAE 0.529 s, PI95 94.4 %, width 3.28 s |

**Ablation.** Removing compound effects raises MAE from 0.509 s to 0.983 s, and removing track evolution raises it to 0.642 s. Pooled degradation beats unpooled ordinary least squares (MAE 0.477 s vs 0.685 s). SIA gating cut false positives from 7 to 0 across 10 synthetic scenarios.

**Systems.**

| Measurement | Result |
|---|---|
| Kafka broker throughput (batch sweep) | up to 83.8k msg/s (zstd) |
| Full pipeline (Flink + 6 agents + SIA WAL) | 9.67 events/s; SIA made 978 decisions with 0 hash mismatches |
| Cold seek to event 36 321 of 72 642 | 14.98 s (legacy: 83.8–87.5 s) |
| WAL restart recovery | 0.75 s, exact hash match |
| 252 510-event, 10-session soak with seek and redelivery | Memory flat at 66 MB (before the fix: rising to 95 MB). 0 false duplicates (before: 12 500). 550k events/s without tracing |

**Agentic layer** (offline, scripted models).

| Arm / mode | Correctness | Unsupported claims accepted | Outcome |
|---|---|---|---|
| Deterministic analyst, 24 conversational items × 3 | 1.000 | 0 | All `DETERMINISTIC` |
| LLM analyst, faithful model | 1.000 | 0 | 16 `LLM_VERIFIED`, 8 deterministic |
| LLM analyst under 6 sabotage modes | 1.000 | **0** | All 16 sabotaged answers rejected; served as `DETERMINISTIC_FALLBACK` |
| Explain arm, 4 sabotage modes, 12 items | — | 0 | 12/12 rejected in each mode |

**Tests.** The full backend suite was run on the merged code. The final count is recorded in the merge commit and in `docs/20-merge-reconciliation.md` §3. The only failures shared with both parents need a running Kafka/Flink cluster.

### 6.2 Discussion

1. **Integrity changes behaviour, not just labels.** With the gate in place, the fusion agent stopped confirming advisories that rested on unmeasured priors or on non-final integrity. This is the intended trade: fewer confirmations, each of them defensible.
2. **Calibration, not raw accuracy, is the analytic gain.** On identical laps the naive previous-lap predictor has the lowest point error. PULSE's model wins on **interval quality**: near-nominal 95 % coverage with narrower intervals. It also wins on **abstention**: it declines unstable laps where the older estimator's error averaged 7.1 s. The report states this plainly because earlier documents overstated the accuracy gain.
3. **Independence must be traced, not assumed.** Before the shared model was introduced, A3 and A4 each learned their own pace model from the same laps and could corroborate each other. Counting by model lineage removed that false double-counting.
4. **The integrity path is the bottleneck.** SIA plus the WAL take about 89 % of replay time, and end-to-end throughput with integrity on is under 10 events/s on one machine. That is enough for one race (about 20 cars × 1 lap/90 s plus race-control events), but not for many races at once.
5. **The agentic layer is safe by construction, but its intelligence is untested.** The sabotage benchmark shows that the harness rejects fabricated references, altered numbers, invented states, obeyed injections, malformed output and endless tool loops. Live-LLM accuracy and human comprehension were **not** measured.
6. **Merging two development lines.** Two lines were merged on 2026-12-09/10: the local agentic phases and the remote audit remediation. Neither line on its own had both sets of fixes. The merge produced a richer design, for example per-chain versioning, and found a committed syntax error that had broken every analyst import.

---

## 7. Conclusion

The project shows that a streaming race-intelligence system can be built so that:

- every conclusion carries its interpretation, uncertainty, coverage and integrity reasons;
- nothing is confirmed without trusted or independently corroborated evidence; and
- every verdict can be proven later through a bitemporal hash chain.

It also shows that LLM-based explanation can be added safely. The LLM works on a read-only copy, every claim is checked deterministically against tool output, and a labelled fallback is served whenever a check fails.

The main limits are throughput with integrity checking on, the lack of a live-LLM evaluation, and the reliance on public, unofficial timing data.

---

## 8. Future Enhancements

1. **Faster integrity path.** Batch SIA evaluations, make the WAL append-only with group commit, and move hot paths to Rust, with the goal of more than 1 000 events/s with integrity on.
2. **Live-LLM evaluation and human study.** Run the frozen benchmark against live models and collect the human comprehension ratings that were prepared but not collected.
3. **One LLM router** shared by the Race Analyst and Agents v2.
4. **Event-time freshness** in contracts, so that freshness rules can be re-enabled on replays.
5. **CALIBRE in the running service.** Write an archive bundle at the end of every session.
6. **Richer strategy.** Multi-car rollouts for global pit strategy, so it is no longer limited to local advice.
7. **Multi-tenant security.** Authentication per user, per-tenant data isolation and rate limits.
8. **Other domains.** Reuse SIA and the validator for industrial sensors or market data.

---

## 9. Appendix

### A. Repository layout

```
Caliberv2/
├─ main/backend/pulse/      PULSE: contracts, stream, agents, analytics, integrity, replay,
│                           analyst (Race Analyst), agents_v2, llm, api, state
├─ main/sia_core_v3/        SIA integrity kernel (dependency-free)
├─ main/calibre_core/       CALIBRE archives + standalone verifier
├─ main/frontend/           React 19 cockpit
├─ main/scripts/            build_captures.py, golden_replay.py, soak_normalizer.py, …
├─ captures/                Replay captures (envelopes rebuilt locally)
├─ reports/                 Benchmarks, agentic transformation records, audits
└─ docs/                    Documentation set (00–20) and these reports
```

### B. Main API endpoints

| Endpoint | Purpose |
|---|---|
| `GET /api/health` | Health, transport, LLM status |
| `GET /api/stream` (SSE) | Live findings and assessments |
| `POST /api/replay/*` | Start, seek, reset replay |
| `GET /api/integrity/*` | Verdicts, chain verification, as-of queries |
| `/api/analyst/*` | Threads, messages, executions (plan, tools, evidence, events), cancel, usage |
| `/api/agents/v2/status`, `/runs`, `/runs/{trace_id}`, `POST /runs/{trace_id}/decision` | Agents v2 runs and human decisions |

### C. Key configuration (names only)

`PULSE_TRANSPORT_MODE` (`MEMORY`/`KAFKA`), `PULSE_LLM_ENABLED`, `PULSE_ANALYST_ENABLED`, `PULSE_LLM_MODE` (`live`/`replay`/`off`), Groq API keys (see `.env.example`), control API key for write endpoints.

### D. How to run

```powershell
cd main\backend; pip install -e ".[dev]"
python ..\scripts\build_captures.py
uvicorn pulse.main:app --port 8000
cd ..\frontend; npm install; npm run dev
python -m pytest -q --ignore=tests/test_kafka_integration.py
```

---

## 10. Bibliography

1. Akidau, T. et al. (2015). The Dataflow Model. *PVLDB* 8(12).
2. Belnap, N. (1977). A useful four-valued logic. In *Modern Uses of Multiple-Valued Logic*. Reidel.
3. Carbone, P. et al. (2015). Apache Flink: Stream and Batch Processing in a Single Engine. *IEEE Data Engineering Bulletin* 38(4).
4. Efron, B., Morris, C. (1975). Data analysis using Stein's estimator and its generalizations. *JASA* 70.
5. Haber, S., Stornetta, W. S. (1991). How to time-stamp a digital document. *Journal of Cryptology* 3.
6. Hampel, F. R. (1974). The influence curve and its role in robust estimation. *JASA* 69.
7. Heilmeier, A., Graf, M., Betz, J., Lienkamp, M. (2020a). Application of Monte Carlo Methods to Consider Probabilistic Effects in a Race Simulation for Circuit Motorsport. *Applied Sciences* 10.
8. Heilmeier, A., Thomaser, A., Graf, M., Betz, J. (2020b). Virtual Strategy Engineer. *Applied Sciences* 10(21), 7805.
9. Kleppmann, M. (2017). *Designing Data-Intensive Applications*. O'Reilly.
10. Kreps, J., Narkhede, N., Rao, J. (2011). Kafka: a Distributed Messaging System for Log Processing. *NetDB*.
11. Künsch, H. R. (1989). The jackknife and the bootstrap for general stationary observations. *Annals of Statistics* 17.
12. Lewis, P. et al. (2020). Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks. *NeurIPS*.
13. Reiter, R. (1987). A theory of diagnosis from first principles. *Artificial Intelligence* 32.
14. Rousseeuw, P. J., Croux, C. (1993). Alternatives to the median absolute deviation. *JASA* 88.
15. Snodgrass, R., Ahn, I. (1985). A taxonomy of time in databases. *ACM SIGMOD*.
16. Vovk, V., Gammerman, A., Shafer, G. (2005). *Algorithmic Learning in a Random World*. Springer.
17. Yao, S. et al. (2023). ReAct: Synergizing Reasoning and Acting in Language Models. *ICLR*.
18. W3C (2013). PROV-O: The PROV Ontology. Rundgren, A. et al. (2020). RFC 8785: JSON Canonicalization Scheme.
19. Patents: US6020851A; US8713073B2; US10614239B2; US11418345B2; US11567823B2.
20. Software: Apache Kafka; Apache Flink; FastAPI; Pydantic; Pydantic AI; LangGraph; React; FastF1; OpenF1; Jolpica-F1.
