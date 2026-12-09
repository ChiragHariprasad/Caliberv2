# Invention Disclosure Report

**Title of the invention:** Integrity-Gated Race Intelligence: a streaming multi-agent system in which every analytical conclusion, and every AI-generated explanation of it, is admitted only through a deterministic, hash-chained, bitemporal evidence-integrity kernel

**Working names:** PULSE (streaming race-intelligence application), SIA — Scoped Integrity Algebra (`sia_core_v3`, integrity kernel), CALIBRE core (portable evidence archives), Ask PULSE / Race Analyst and Agents v2 (agentic AI layers)

**Repository:** `Caliberv2` (code as of merge on 2026-12-10)

**Date of this disclosure:** 2026-12-10

> **How to read this report.** Statements are drawn from the code and the project's own measurements. Where something has not been measured or could not be confirmed from the repository, the report says so. Items in square brackets marked *[inventor to confirm]* need facts that only the inventors hold (dates, people, events).

---

## Brief Description of the Invention

Fast-moving sports data — Formula 1 timing, flags, pit stops, weather — reaches analysts as a flood of events from several feeds. Dashboards display those events, but they do not say **what the events mean for each competitor**. When software does try to say it (for example, "a pit stop is now 12 seconds cheaper for car 16"), the reader cannot tell a measured fact from a guess, cannot tell whether the "independent" sources behind it are really one upstream feed, and cannot later prove what the system knew at the moment it spoke. Adding a large language model (LLM) makes this worse: an LLM writes fluent text that may cite evidence that does not exist or numbers that were never computed.

The invention solves this with **an integrity gate that sits between analysis and the reader**:

1. **Every event is normalised into one envelope** that carries its source, its interpretation (observed, derived, inferred, predicted, simulated) and three separate clocks (event time, ingest time, replay time). Events stream through Apache Kafka; Apache Flink routes them and stamps each with the race state (green, VSC, safety car, red flag) that held at the event's own time.
2. **Six deterministic software agents** analyse the stream: race-control events, track state, per-driver pace, tyre strategy, integrity, and a fusion agent that turns specialist findings into per-driver *consequence assessments* ("pit window favourable under VSC; ~X s saving; evidence laps 18–24").
3. **The integrity kernel (SIA)** evaluates, for every decision, a *Decision Evidence Contract*: is the required evidence present, fresh enough, consistent across sources, and really independent (by tracing every source back to its origin)? It returns one of four ordered verdicts — `HEALTHY > SUSPECT > UNKNOWN > DEGRADED` — and records it in an append-only, SHA-256 hash-chained revision log indexed on two time axes, so the system can answer "what did we conclude, as known at time K?".
4. **The fusion agent may mark an assessment `CONFIRMED` only if SIA reports `HEALTHY` and final, or if an independent model lineage corroborates it.** Otherwise the assessment stays `PROVISIONAL`, `UNCERTAIN` or is withheld, and its uncertainty, data coverage and integrity reasons travel with it.
5. **Two agentic AI layers** sit *beside* this core, never inside it. The **Race Analyst** answers a user's question by planning tool calls over a read-only snapshot, then passes its draft through a ten-rule deterministic validator that rejects any claim whose evidence reference, number, status label or lap is not present in the tool results. **Agents v2** turns a neutralisation into a per-driver recommendation through a LangGraph pipeline with a skeptic stage, an SIA gate and a human approval step. Both fall back to a labelled deterministic answer whenever the LLM fails or is caught inventing something.

The result is race intelligence whose every statement is traceable to evidence, graded by trust, provable after the fact, and explainable in natural language without letting the language model decide what is true.

---

## 5. Details of the Invention

### 5.1 System overview

```mermaid
flowchart TB
    subgraph S1["① Ingestion"]
        LT[F1 live timing\nSignalR] --> ENV
        CAP[Replay captures\nreal races + labelled sim] --> ENV
        ENV[EventEnvelope\nsource · interpretation · 3 clocks]
    end
    subgraph S2["② Transport"]
        ENV --> K[(Kafka raw topics\ndriver-affine partitions)]
        K --> F[Flink SQL job\ndedupe · route · event-time race state]
        F --> KN[(Kafka normalised topics)]
    end
    subgraph S3["③ Deterministic analysis"]
        KN --> A1[A1 Event Control]
        KN --> A2[A2 Track State]
        KN --> M[(Shared PaceTyreModel\none observation per lap)]
        M --> A3[A3 Vehicle Response]
        M --> A4[A4 Tyre Strategy]
        A1 & A2 & A3 & A4 --> A5[A5 Consequence Fusion]
        KN --> A6[A6 Integrity agent]
    end
    subgraph S4["④ Integrity kernel (SIA)"]
        A6 --> C[Decision Evidence Contracts]
        C --> EV[5-stage evaluation\npresence · freshness · consistency ·\nindependence · finality]
        EV --> V[Verdict lattice\nHEALTHY > SUSPECT > UNKNOWN > DEGRADED]
        V --> HC[(Hash-chained,\nbitemporal revision log + WAL)]
    end
    V -->|gate| A5
    A5 --> ST[(State store\nimmutable assessment revisions)]
    subgraph S5["⑤ Agentic AI layers (propose/explain only)"]
        ST --> SNAP[Read-only EvidenceSnapshot] --> RA[Race Analyst]
        ST --> AV2[Agents v2 LangGraph]
    end
    ST --> UI[React cockpit · SSE]
    RA --> UI
    AV2 --> HUM{Human approval}
    HC --> ARC[CALIBRE archive bundle\n+ standalone verifier]
```

*Figure 1 — Overall architecture.* Thick boundaries separate the five stages. Arrows into stage ⑤ are read-only; nothing flows from ⑤ back into ③ or ④.

### 5.2 Modules, what each contributes, and what is new

| # | Module | Contribution | Novelty |
|---|---|---|---|
| M1 | **Event envelope and three clocks** (`pulse/contracts.py`) | One schema for every source; explicit `interpretation` (OBSERVED, DERIVED, INFERRED, PREDICTED, SIMULATED); event time separated from ingest and replay time; integrity *knowledge time* derived from the stream, never the wall clock | Known individually; the combination with interpretation-aware integrity grading is new |
| M2 | **Streaming transport** (`pulse/stream/`, `pulse/routing.py`, Flink SQL) | Kafka KRaft topics partitioned by driver; dead-letter queue; Flink deduplication, routing and **event-time race-state stamping**; per-session generational deduplication with bounded memory | Standard technology, engineered for bounded memory over long replays |
| M3 | **Six deterministic agents** (`pulse/agents/`) | A1 race-control lifecycle; A2 track/weather state; A3 pace deviation against a clean-air baseline; A4 tyre degradation and pit-window advisories; A5 fusion; A6 integrity. Every event receives an explicit *disposition* (handled, ignored with a reason) so nothing is dropped silently | Disposition accounting with zero-gap proof per replay is new in this domain |
| M4 | **Shared pace-and-tyre model with lineage** (`pulse/analytics/pace_tyre_model.py`) | One model observes each lap once and serves A3 and A4; its *lineage* identifier lets fusion recognise that two agents using it are **not** independent corroboration | New: corroboration counted by model lineage, not by agent count |
| M5 | **Consequence fusion with integrity gate** (`pulse/agents/fusion.py`) | Per-driver assessment chains (PACE and STRATEGY) with immutable, superseding revisions; conflict detection; computed data coverage; signed pace deltas; bounded evidence references; status `CONFIRMED` only with `HEALTHY`+final integrity or independent-lineage corroboration | **Core inventive step** (see §5.4) |
| M6 | **SIA integrity kernel** (`main/sia_core_v3/`) | Decision Evidence Contracts; origin registry and lineage closures; five-stage evaluation; four-valued totally ordered verdict (AND = min, OR = max); conservative diagnosis by minimal hitting sets; finality with pre-admission quarantine of late evidence; bitemporal index; SHA-256 hash chain over canonical JSON; SQLite WAL recovery. Dependency-free Python | New as a combination; individual mechanisms have prior art (§8) |
| M7 | **CALIBRE core archives** (`main/calibre_core/`) | Packs evidence and verdicts into self-verifying bundles with a copied standard-library verifier, so a third party can check integrity offline | Known pattern applied to sports evidence |
| M8 | **Race Analyst (Ask PULSE)** (`pulse/analyst/`) | Natural-language Q&A: rule-based intent and entity resolution → typed plan (LLM or template) → bounded parallel tool execution over a read-only snapshot → deterministic review and narrow replanning → draft → **ten-rule grounding validator (V1–V10)** → labelled answer (`DETERMINISTIC`, `LLM_VERIFIED`, `DETERMINISTIC_FALLBACK`) | New: evidence-class ceilings tied to integrity verdicts; numeric grounding against tool output; stale-claim re-checking across conversation turns |
| M9 | **Agents v2** (`pulse/agents_v2/`) | LangGraph pipeline collect → consequence (LLM) → skeptic → SIA gate → explain (LLM) → human approval; strict JSON schemas; content-addressed record/replay of every LLM call for bit-identical replays | New in combination: an LLM recommendation that can never exceed the integrity verdict and needs a human to become operator-ready |
| M10 | **Cockpit** (`main/frontend/`) | React 19 + Vite; live updates by Server-Sent Events; trackside, consequence feed, integrity board, decision inspector, replay & audit, Ask PULSE panel; evidence drawer showing confidence basis, coverage, integrity reasons and conflicts | Presentation |

### 5.3 Steps of the method (best mode)

```mermaid
flowchart TD
    S1[1 · Receive raw event] --> S2[2 · Normalise into EventEnvelope\nassign interpretation + 3 clocks]
    S2 --> S3[3 · Deduplicate per session\nstamp event-time race state]
    S3 --> S4[4 · Dispatch to agents;\nrecord a disposition for every event]
    S4 --> S5[5 · Specialist agents emit typed findings\nwith evidence refs and model lineage]
    S5 --> S6[6 · Integrity agent submits observations\nto SIA under the relevant contracts]
    S6 --> S7[7 · SIA evaluates presence, freshness,\nconsistency, independence, finality]
    S7 --> S8[8 · Verdict + reasons appended to\nhash-chained bitemporal log]
    S5 --> S9[9 · Fusion builds per-driver assessment\non the PACE or STRATEGY chain]
    S8 --> S10{10 · Gate}
    S9 --> S10
    S10 -->|HEALTHY & final, or\nindependent lineage| C[CONFIRMED]
    S10 -->|otherwise| P[PROVISIONAL / UNCERTAIN\nwith reasons]
    C & P --> S11[11 · Publish immutable revision;\nsupersede previous head of same chain]
    S11 --> S12[12 · Optional: Race Analyst / Agents v2\nexplain from read-only snapshot]
    S12 --> S13{13 · Grounding validator}
    S13 -->|all claims grounded| OK[Answer labelled LLM_VERIFIED]
    S13 -->|any claim ungrounded| FB[Labelled deterministic fallback]
```

*Figure 2 — Method flow chart.*

1. **Normalise.** Each raw event becomes an `EventEnvelope`. Simulated channels are marked `SIMULATED`; the integrity kernel later grades them no better than `SUSPECT`.
2. **Deduplicate and stamp.** Duplicates are removed per session with bounded memory (four live sessions, two closed, 250 000 digests per session). Flink attaches the race state at the event's own time, so late events are judged against the correct conditions.
3. **Analyse.** The shared pace model observes each completed lap once (pit laps excluded; leader's interval cleared). A3 reports pace deviations with prediction intervals; A4 estimates degradation and pit-window value, using circuit-specific pit-loss priors that are labelled `PRIOR_UNMEASURED` until measured.
4. **Check integrity.** A6 maps observations to contracts (lap time, pit speed, sector time, driver position, weather). SIA decides the verdict and records *why* (missing, stale, inconsistent, common-cause, late).
5. **Fuse and gate.** Fusion combines findings into an assessment for one driver and one chain, computes data coverage from the domains actually seen, bounds evidence references to 64, and assigns a status. It never fills an unknown with a default: a missing saving or uncertainty is published as unknown, with an `UNCERTAINTY_UNKNOWN` reason.
6. **Revise immutably.** A new assessment supersedes only its own chain's previous head; the previous revision is replaced by a frozen copy marked `SUPERSEDED`, so history is never edited in place.
7. **Explain.** On request, the Race Analyst or Agents v2 produces natural-language output from a read-only copy. A deterministic validator checks every reference, number, status label and lap number against the tool results before the text is shown.

### 5.4 The inventive core: how the parts interact

The key interaction is a **three-level admission rule**:

| Level | What is admitted | Admitted only if |
|---|---|---|
| Evidence → verdict | An observation contributes to a decision | It satisfies the contract's presence, freshness, consistency and independence rules; late evidence after finality is quarantined, not merged |
| Finding → confirmed assessment | An analytical conclusion is shown as `CONFIRMED` | SIA verdict is `HEALTHY` and final, **or** at least one finding from a *different model lineage* agrees |
| Draft → shown explanation | An LLM-written sentence is shown | Every cited reference exists, every number equals a tool output, no status label or lap is invented, and the evidence class of each claim does not exceed what the integrity verdict supports |

Each level is deterministic and testable. The LLM can only make the output *more readable*; it can never make it *more trusted*.

```mermaid
sequenceDiagram
    participant U as User
    participant RA as Race Analyst
    participant SN as EvidenceSnapshot (read-only)
    participant T as Tools (30, read-only)
    participant L as LLM (planner/executor)
    participant V as Validator V1–V10
    U->>RA: "Should Norris pit under this VSC?"
    RA->>RA: classify intent, resolve entities (rules)
    RA->>L: plan request (typed schema)
    L-->>RA: Plan (≤8 steps) or ModelRetry → template
    RA->>T: execute steps (bounded, parallel)
    T->>SN: deep-copy reads
    T-->>RA: tool results + evidence classes
    RA->>RA: deterministic review (proceed / replan / abstain)
    RA->>L: draft answer with claim markers
    L-->>RA: DraftAnswer
    RA->>V: validate against tool results
    alt all claims grounded
        V-->>U: answer, LLM_VERIFIED, confidence label
    else any violation (after one repair)
        V-->>U: deterministic answer, DETERMINISTIC_FALLBACK
    end
```

*Figure 3 — Agentic answer path with the grounding gate.*

### 5.5 Which parts are new

New in this disclosure, as far as the project's own prior-art review found (§8):

1. Gating sports-analytics conclusions on a formal, multi-valued, contract-based integrity verdict, rather than on model confidence.
2. Counting corroboration by **model lineage** and **data origin**, so that two agents sharing one model, or two feeds sharing one upstream, cannot confirm each other.
3. Separate, immutable revision chains per consequence domain (pace, strategy) for each competitor.
4. Tying the **evidence class** an LLM may claim to the integrity verdict of the evidence it cites (`INTEGRITY_VERIFIED` only if every cited decision is `HEALTHY` and `FINAL`).
5. Re-validating earlier conversational claims against a new snapshot and withholding changed ones as stale.
6. Content-addressed record/replay of LLM calls, so an agentic run over a recorded race replays bit-identically with no network.

---

## 6. Problem Solved, Advantages and Possible Product

### 6.1 Problem solved

| Problem | How it is solved |
|---|---|
| Dashboards list events but do not explain per-driver consequences | Fusion produces per-driver consequence assessments with savings, gap ranges, evidence laps and uncertainty |
| Guesses are shown with the same authority as facts | Explicit interpretation, finding status and integrity verdict on every output; confirmation only through the gate |
| "Independent" sources are often one feed | Origin registry and lineage closures; corroboration counted by origin and model lineage |
| It cannot be proven later what was known when | Bitemporal, hash-chained revision log; as-of queries; offline-verifiable archives |
| LLMs invent references and numbers | Ten-rule deterministic validator; evidence-class ceilings; labelled fallback; record/replay |
| Long sessions exhaust memory | Bounded stores, generational deduplication; 250 000-event soak with flat memory (§6.2) |

### 6.2 Advantages over competing technologies (measured by the project)

| Measure | Result | Source |
|---|---|---|
| False positives from fusion with SIA gating, 10 scenarios | 7 → 0 (precision 0.22 → 1.00); illustrative, n = 10 | `reports/benchmarks/ablation_study.json` |
| Pace prediction intervals, unseen 2023–24 races | PI95 coverage 94.4 % [93.7, 95.1], width 3.28 s, vs previous-lap 92.9 %, width 4.08 s on identical laps | `phase_j_generalization.json` |
| LLM sabotage (hallucinated refs, altered numbers, invented states, obeyed injection, malformed JSON, endless tool loop) | Every sabotaged answer rejected and replaced by a labelled fallback; 0 unsupported claims accepted | `AGENTIC_BENCHMARK_RESULTS.md` |
| Memory over 252 510 events, 10 sessions with seek and redelivery | Before: RSS rising to 95 MB, 12 500 false duplicates. After: flat at 66 MB, 0 false and 0 missed duplicates | `EXECUTION_LEDGER.md` (phase 14) |
| Crash recovery | WAL restart 0.75 s with exact hash match | `phase_j_replay_benchmarks.json` |
| Integrity of the record | 978 SIA decisions under load, 0 hash mismatches | `phase_j_kafka_sustained.json` |

Honest counterpoint: on identical laps a naive previous-lap predictor has a slightly lower point error (MAE 0.486 s vs 0.529 s). The invention's advantage is calibrated uncertainty, abstention and integrity, not raw accuracy.

### 6.3 What product it might become

- **Race-intelligence console** for teams, broadcasters and series operators: per-driver consequence feed, pit-window advisories and an "Ask" panel whose every sentence is cited.
- **Integrity-kernel SDK** (SIA) for any streaming analytics product that must prove what it knew and when.
- **LLM grounding gateway**: the validator, evidence classes and record/replay store as a service in front of any LLM used over operational data.

---

## 7. Alternatives and Limitations

### 7.1 Alternative ways to build it

| Part | Alternative | Trade-off |
|---|---|---|
| Transport | Apache Pulsar, Redpanda, or in-memory bus (already supported as `MEMORY` mode) | Same design; the gate is transport-independent |
| Normalisation | Kafka Streams or Python-only normaliser (already present) instead of Flink | Simpler, less scalable |
| Verdict | Probabilistic trust score instead of a four-valued lattice | Finer grading, but harder to explain and to make deterministic |
| Hash chain | Merkle tree, or an external transparency log | Cheaper proofs of inclusion; more infrastructure |
| LLM layer | A single framework for both layers (currently Pydantic AI and LangGraph/httpx) | Less duplication; the merge kept both because they serve different jobs |
| Models | Neural lap-time models | Possibly lower error; less inspectable |

### 7.2 Limitations

1. **Throughput with integrity checking is low:** 9.67 events/s end to end with SIA + WAL on one machine; SIA and WAL take about 89 % of replay time.
2. **Point accuracy:** not better than a naive previous-lap predictor on identical laps.
3. **Live LLM accuracy not measured:** the agentic benchmark used scripted models; the live arm and human ratings were not run.
4. **Data:** public, unofficial F1 timing; replay captures combine real races with labelled simulated channels (car telemetry is not public).
5. **Freshness rules are disabled** in runtime contracts because ingest time on replay is not event time.
6. **Strategy is local and advisory** (`ADVISORY_LOCAL_PIT_WINDOW_ONLY`), not a global race optimiser.
7. **Security:** single-tenant; not production multi-tenant ready.
8. **CALIBRE archives** are a library, not wired into the running service.

---

## 8. Current State of the Art

**i. How is the problem solved today?**
Teams use commercial telemetry and timing platforms (e.g. Catapult RaceWatch, ATLAS-style analysis suites) and in-house strategy simulators. These show data and run what-if simulations; trust in the data is handled by engineers' judgement, not by a formal verdict recorded with each output. Public tools (FastF1, OpenF1) give data access, not consequences. LLM features in analytics products typically use retrieval-augmented generation with citations, but citations are rarely checked deterministically against computed values.

**ii. What is the nearest method?**
For analysis: lap-wise Monte Carlo race simulation (Heilmeier et al., 2020) and neural strategy agents (Heilmeier et al., 2020, *Virtual Strategy Engineer*). For integrity: verifiable journal databases (US10614239B2, US11418345B2) and common-cause failure analysis (US11567823B2). For LLM grounding: ReAct-style tool-using agents and retrieval-augmented generation.

**iii. Is there anything that does the same thing differently?**
Race-control platforms synchronise telemetry, timing and video, but do not grade or prove evidence integrity per decision. Ledger databases prove that records were not altered, but do not decide whether the evidence was sufficient, fresh, consistent or independent. LLM guardrail tools (schema validation, moderation) check form, not that each number equals a computed value.

**iv. Is it a combination of existing methods?**
Partly. Hash chains, bitemporal tables, many-valued logic, model-based diagnosis, conformal intervals, Kafka/Flink and tool-using LLM agents all exist. The new contribution is their **combination into one admission path**, plus specific new mechanisms: lineage-aware corroboration, per-chain immutable consequence revisions, and integrity-tied evidence classes for LLM claims (§5.5).

**v. How does the invention perform better?**
It removes false confirmations (7 → 0 in the gating ablation), keeps calibrated uncertainty (PI95 ≈ 94 %), rejects every seeded LLM fabrication in the benchmark, replays bit-identically, and can prove after the fact what was known at any knowledge time. Competing tools do at most one of these.

**vi. References**

*Patent literature* (from the project's claim-by-claim review):

| Number | Topic |
|---|---|
| US6020851A | Auto race monitoring system |
| US20080036587A1 | Race tracking system |
| US8713073B2 | Canonical schema for temporal data |
| US10445698B2 | Executable contracts on hash-linked records |
| US10614239B2, US11418345B2 | Cryptographically verifiable journal databases; digest proofs |
| US11567823B2 | Common-cause failure identification |
| US11747360B2 | Cross-validating sensor modalities |
| US20180089328A1 | Quarantine of late or malformed metrics |
| US11943123B1 | Time-state analytics |

*Non-patent literature:*

1. Heilmeier, A., Graf, M., Betz, J., Lienkamp, M. (2020). Application of Monte Carlo Methods to Consider Probabilistic Effects in a Race Simulation for Circuit Motorsport. *Applied Sciences* 10.
2. Heilmeier, A., Thomaser, A., Graf, M., Betz, J. (2020). Virtual Strategy Engineer: Using Artificial Neural Networks for Making Race Strategy Decisions in Circuit Motorsport. *Applied Sciences* 10(21), 7805.
3. Reiter, R. (1987). A theory of diagnosis from first principles. *Artificial Intelligence* 32.
4. Belnap, N. (1977). A useful four-valued logic.
5. Snodgrass, R., Ahn, I. (1985). A taxonomy of time in databases. *ACM SIGMOD*.
6. Haber, S., Stornetta, W. S. (1991). How to time-stamp a digital document. *Journal of Cryptology* 3.
7. Vovk, V., Gammerman, A., Shafer, G. (2005). *Algorithmic Learning in a Random World*. Springer.
8. Kreps, J., Narkhede, N., Rao, J. (2011). Kafka: a Distributed Messaging System for Log Processing. *NetDB*.
9. Carbone, P. et al. (2015). Apache Flink: Stream and Batch Processing in a Single Engine. *IEEE Data Eng. Bull.*
10. Yao, S. et al. (2023). ReAct: Synergizing Reasoning and Acting in Language Models. *ICLR*.
11. Lewis, P. et al. (2020). Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks. *NeurIPS*.
12. W3C (2013). PROV-O: The PROV Ontology. RFC 8785 (2020): JSON Canonicalization Scheme.

The project's own patentability scoring (not legal advice) rated a broad software claim low and recommended open publication unless a narrower, hardware-linked scope is pursued; Indian Patents Act Section 3(k) applies to software per se. Counsel should be consulted.

---

## 9. Public Disclosures

| Item | Answer |
|---|---|
| **vii.** Published in a journal or presented at a conference? | No publication found in the repository. *[inventor to confirm]* |
| **viii.** Sent to a competition? | None recorded. *[inventor to confirm]* |
| **ix.** Presented to customers? | None recorded. The project is an academic research and demonstration system. *[inventor to confirm]* |
| **x.** Submitted to funding agencies? | None recorded. *[inventor to confirm]* |

**Other disclosure to check:** the code is hosted on GitHub (`ChiragHariprasad/Caliberv2`). If that repository is or was **public**, that is a public disclosure with a date; its visibility could not be checked from this machine. *[inventor to confirm visibility and first-public date]*

---

## 10. Possible Products, Solutions and Services

| Offering | Description | Users |
|---|---|---|
| Race-intelligence console | Live consequence feed, pit-window advisories, integrity board, replay & audit | Race teams (junior series especially), broadcasters, series operators |
| Ask PULSE assistant | Cited Q&A over the live race for commentators, journalists and fans | Broadcasters, media, fan apps |
| SIA integrity SDK | Dependency-free kernel: contracts, verdicts, hash-chained bitemporal log | Any streaming analytics vendor |
| Evidence archive service | CALIBRE bundles with an offline verifier for disputes and audits | Stewards, governing bodies, insurers |
| LLM grounding gateway | Validator + evidence classes + record/replay in front of any LLM | Enterprises deploying LLMs over operational data |
| Consulting / integration | Writing Decision Evidence Contracts for a customer's data | Industrial IoT, finance, healthcare monitoring |

---

## 11. Companies and Industries Likely to Be Interested

| Industry | Example organisations (illustrative, not contacted) | Why |
|---|---|---|
| Motorsport teams and series | F1 and feeder-series teams; Formula E; IMSA/WEC teams | Strategy under neutralisations; trusted data |
| Motorsport technology suppliers | Telemetry and timing vendors (e.g. Catapult, McLaren Applied, timing providers) | Add integrity and explainable consequences to existing platforms |
| Sports media and betting data | Broadcasters, sports-data companies, regulated betting-data suppliers | Auditable, timestamped claims; "what was known when" |
| Industrial IoT and process control | Plant monitoring, predictive-maintenance vendors | Sensor independence, freshness, common-cause faults |
| Financial market data | Trading-surveillance and market-data vendors | Bitemporal audit; provable as-of decisions |
| Healthcare monitoring | Patient-monitoring and clinical decision-support vendors | Do not confirm alerts without trusted evidence |
| Enterprise AI platforms | Vendors of LLM agents over company data | Deterministic grounding, sabotage resistance, replay |

---

## 12. Which of the following describes this disclosure

| Option | Applies? | Reason |
|---|---|---|
| (i) Significant commercial value | **Possibly** | The integrity gate and LLM grounding generalise beyond motorsport; value depends on validation with real customers and on a higher-throughput integrity path |
| (ii) A method or platform that can go into existing products | **Yes — best fit** | SIA and the grounding validator are dependency-free libraries that can sit inside existing telemetry, analytics or LLM products |
| (iii) A particular company may be interested | **Yes** | Telemetry/timing suppliers and sports-data companies are natural first licensees |
| (iv) A start-up could be built on it | **Possibly** | A "trusted AI over streaming data" product is plausible; needs live-LLM evaluation, customer pilots and throughput work first |

**Recommended framing:** (ii) primary, (iii) secondary.
