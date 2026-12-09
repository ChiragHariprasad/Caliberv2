# 01 — Project Overview: Problem, Motivation, Objectives, Scope

> **Audience.** Readers who know neither Formula 1 nor stream processing. Every term is defined at first use and collected in [15-glossary.md](15-glossary.md).
> **Evidence tags** used throughout this documentation set: **[Code]** verified in a source file (path given), **[History]** observed in git (short commit hash given), **[Doc]** stated only in an older document and not verified, **[Inferred]** the author's reasoning (basis stated), **[Unknown]** cannot be determined from the repository. Open questions for the owner are collected in [17-limitations-gaps-and-open-questions.md](17-limitations-gaps-and-open-questions.md).

---

## 1. One-paragraph summary

Caliberv2 is a research and demonstration platform for **Formula 1 (F1) race intelligence with verifiable evidence integrity**. It ingests race events (laps, positions, pit stops, flags, weather), moves them through an event-streaming backbone (**Apache Kafka**, optionally normalised by **Apache Flink**), analyses them with **six deterministic software agents** (four domain specialists, one integrity agent and one fusion agent), and shows the results in a browser cockpit (React). Its distinctive component is **SIA** (*Scoped Integrity Algebra*, package `sia_core_v3`): a dependency-free Python engine that decides, for each decision about the race, whether the evidence behind it is present, timely, consistent, and independently sourced, records every conclusion in a **tamper-evident hash chain**, and can answer **"what did we conclude, as known at time K?"** (a *bitemporal* query). A companion library, **CALIBRE core**, packages evidence into self-verifying archive bundles. The repository contains three product names: **PULSE** (the streaming race-intelligence application), **SIA** (the integrity kernel), and **CALIBRE** (the umbrella research line and the archive library) [Code: `main/`; Doc: `README.md`].

---

## 2. The problem, explained without assuming F1 knowledge

### 2.1 What happens during a race

A Formula 1 race is roughly 50–80 *laps* (one complete circuit of the track) by about 20 cars. During the race several things change the competitive picture for many drivers at once:

| Situation | Meaning | Why it matters |
|---|---|---|
| **Safety Car (SC)** | A real car leads the field slowly after an incident. | Everyone slows down, so a pit stop costs far less time relative to rivals. |
| **Virtual Safety Car (VSC)** | All cars must obey a reduced "delta" speed; no physical safety car. | Same effect as SC, smaller in size. |
| **Red flag** | Session suspended. | Restart order and tyre rules change. |
| **Pit stop / pit window** | A car enters the *pit lane* to change tyres; the *pit window* is the range of laps where stopping is sensible. | A stop costs ~20 s under green flag but much less under SC/VSC. |
| **Stint, tyre compound, degradation** | A *stint* is the run between pit stops on one set of tyres; *compounds* are Soft/Medium/Hard/Intermediate/Wet; *degradation* is lap-time loss as tyres wear. | Determines when stopping becomes worthwhile. |
| **Clean air vs traffic ("dirty air")** | A car more than ~1–2 s behind another runs in undisturbed air; closer cars lose aerodynamic grip. | A slow lap may be traffic, not tyre wear. Mixing these up produces wrong conclusions. |

### 2.2 The analytical problem (PULSE)

The original project charter (first commit, 2026-11-05) states the mission as continuously answering four questions [Doc: `8404aee:docs/00-project-charter.md`]:

1. What happened and what is currently active?
2. Which drivers and circuit segments are affected?
3. What observed changes and supported inferences explain the impact?
4. What competitive effects are likely over the next one to three laps?

The charter's stated failure of ordinary dashboards is that they *list* inputs (timing, flags, weather) without *explaining consequences* — for example, that a VSC makes a pit stop for car #16 roughly 10 seconds cheaper, but that the car would rejoin in traffic. It also declared that the product "provides analytical evidence; it does not make authoritative sporting decisions" [Doc: same].

### 2.3 The integrity problem (SIA / CALIBRE)

A second problem runs through the code: even when an analysis is correct, **can the evidence behind it be trusted, and can that be proven later?** Typical failure modes the code is written to detect [Code: `main/sia_core_v3/sia_core/evaluator.py`, `model.py`]:

- **Missing evidence** — a required measurement never arrived before its deadline.
- **Stale evidence** — the last observation is too old to rely on.
- **Disagreement** — two sources report values outside an agreed tolerance.
- **False independence** — two "different" sources are really the same upstream feed (in F1 most public data ultimately derives from the official timing system, called `F1_FOM_TIMING` in the code), so agreement between them proves little.
- **Late or rewritten history** — evidence arriving after a decision was finalised must not silently change the past.

The code's answer is a deterministic evaluation of **Decision Evidence Contracts** (rules describing what evidence a decision needs), a four-level integrity verdict (`HEALTHY`, `SUSPECT`, `UNKNOWN`, `DEGRADED`), an append-only revision chain linked by SHA-256 hashes, and queries over two time axes (*valid time*: when something was true in the world; *knowledge time*: when the system learned it). See [07-sia-integrity-engine.md](07-sia-integrity-engine.md).

### 2.4 Why combine the two

The combination is the project's thesis: race-intelligence outputs (e.g., "pit window favourable") should be **gated by evidence integrity**, so that an uncalibrated heuristic is never presented with the authority of a measured fact. In the running code this is implemented by the fusion agent refusing to mark an assessment `CONFIRMED` unless the integrity engine reports `HEALTHY` and *final*, or independent corroboration exists [Code: `main/backend/pulse/agents/fusion.py`, `_classify_v2_status`]. An older history document describes the motivation as preventing "uncalibrated predictive models and heuristic forecasts [from being] mistaken by operators for verified ground facts" [Doc: `PROJECT_HISTORY_AND_ENGINEERING_DECISIONS.md` at History a6f8e85].

---

## 3. Who it is for

| Audience | What they would use | Evidence |
|---|---|---|
| Race strategists / performance analysts (intended) | Trackside view, tactical consequence feed, pit-window advisories | [Doc: charter]; [Code: `main/frontend/src/App.tsx`] |
| Integrity auditors / stewards-style reviewers (intended) | Integrity Board, Decision Inspector, Replay & Audit (hash-chain verification, as-of queries) | [Code: `main/frontend/src/components/integrity/`, `replay/ReplayAuditView.tsx`] |
| Researchers / examiners (actual) | Benchmarks, tests, reproducible replays, documentation | [Code: `reports/benchmarks/*.json`, tests] |

The repository is, in practice, an **academic research and demonstration system**. It runs on synthetic and lab-composed data plus one public live feed; it is not deployed for a team, and its own security notes call it "NOT production multi-tenant ready" [Doc: `22acdd6:docs/architecture/CURRENT_ARCHITECTURE.md`; Code: `main/backend/pulse/config.py`].

---

## 4. Objectives and how each is achieved

The table maps each objective (derived from the charter and the code) to the mechanism that implements it and to the honest current status.

| # | Objective | Mechanism in the code | Status / caveat |
|---|---|---|---|
| O1 | One canonical, provenance-carrying event format for every source | `EventEnvelope` with `source`, `run`, `session`, `time`, `subject`, `payload`, `quality` [Code: `main/backend/pulse/contracts.py`] | Implemented. |
| O2 | Separate event time, ingest time, replay clock | `EventTime.event_time_utc`, `ingest_time_utc`, `replay_clock_ms`; integrity *knowledge time* derived from the stream, never the wall clock [Code: `contracts.py`, `integrity/agent.py::_event_knowledge_time`] | Implemented. |
| O3 | Independent specialist analyses + explainable fusion with revisions | Agents 01–04, fusion Agent 05 with provisional `v1` → superseding `v2` assessments [Code: `main/backend/pulse/agents/`] | Implemented, but **two routing gaps** limit what runs in the live service (§6.3 of [06](06-pulse-agents-and-fusion.md)). |
| O4 | Never present guesses as facts | `Interpretation` (OBSERVED/DERIVED/INFERRED/PREDICTED), `FindingStatus`, tri-state `CleanAirStatus`, strict confirmation policy, provenance relabelling, data regimes [Code: `contracts.py`, `fusion.py`, `sessions/registry.py`, `replay/controller.py`] | Implemented in backend; some UI text still claims "never synthetic" telemetry on synthetic data [Code: `main/frontend/src/components/DriverTelemetryModal.tsx`]. |
| O5 | Verifiable integrity of evidence | SIA contracts, ledger, evaluator, revision hash chain, bitemporal index, finality quarantine [Code: `main/sia_core_v3/sia_core/`] | Implemented and heavily tested (90 test functions). |
| O6 | Reproducible replay and crash recovery | Capture files, `ReplayController` keyframe checkpoints, local-only seek rebuild, run-id isolation, SIA SQLite WAL, offset-deduplication sink [Code: `replay/controller.py`, `wal.py`, `kafka_io.py`] | Implemented; measured seek and recovery times in [12](12-testing-validation-benchmarks.md). |
| O7 | Fault-tolerant, scalable transport | 3-broker Kafka (replication factor 3, min in-sync replicas 2), driver-affine partitions, dead-letter queue, manual offset commits, Flink normaliser [Code: `docker-compose.kafka.yml`, `stream/`] | Broker layer verified by integration tests; end-to-end throughput with SIA is low (9.67 events/s) [Code: `reports/benchmarks/phase_j_kafka_sustained.json`]. |
| O8 | Scientific evidence that the analytics add value | 6-baseline comparison, 7-component ablation, 17-race generalisation with bootstrap intervals [Code: `analytics/`, `reports/benchmarks/`] | Calibrated intervals are better; **point error is not better than a naive previous-lap predictor on identical laps** ([12](12-testing-validation-benchmarks.md) §5). |
| O9 | Usable cockpit with live updates | React 19 app, six views, Server-Sent Events [Code: `main/frontend/src/`] | Implemented. |
| O10 | Long-term, portable evidence | CALIBRE archive bundles with a copied standard-library verifier [Code: `main/calibre_core/archive.py`, `standalone_verifier.py`] | Implemented as a library; **not integrated into the running service**. |

---

## 5. Scope

### 5.1 In scope (what the code actually does)

- **Data sources**: ten pre-built *capture* files replayed as event streams (two fully synthetic simulations and eight "LAB" captures composed from public metadata plus synthetic telemetry), a scripted 15-event VSC simulation, and the **public F1 live-timing feed** (`livetiming.formula1.com`, SignalR protocol) [Code: `sessions/registry.py`, `simulator/scenarios.py`, `stream/live_timing.py`].
- **Analytics**: race-control lifecycle, track/weather state, clean-air pace baselines, fuel-compensated tyre degradation, advisory pit-window estimates, conflict-aware fusion [Code: `agents/`, `analytics/pace_and_tyre.py`].
- **Integrity**: five runtime contracts (lap time, pit speed, sector time, driver position, weather) evaluated continuously [Code: `integrity/contracts.py`].
- **Offline science**: evaluation on six FastF1-cached races (2021–2022) and eleven OpenF1-cached races (2023–2024) [Code: `analytics/baseline_comparison.py`, `generalization_phase_j.py`].

### 5.2 Explicitly out of scope (charter and code)

The charter excluded video recognition, radio sentiment, mechanical failure diagnosis, battery/energy predictions, automatic pit instructions, FIA penalties, and claiming a synthetic or replayed session is a live Grand Prix [Doc: charter]. The code additionally declares the pit-window strategy "advisory, local, not globally optimal" (`strategy_scope = "ADVISORY_LOCAL_PIT_WINDOW_ONLY"`, `is_globally_optimal = False`) [Code: `analytics/pace_and_tyre.py`].

### 5.3 What is *not* present although older documents imply it

> **Superseded on 2026-12-10** ([20](20-merge-reconciliation.md) §4). Three rows below no longer hold: Groq is now called by two LLM layers when enabled ([19](19-agentic-ai-layer.md)); Flink also stamps event-time race state; captures are rebuilt from real races plus labelled simulator channels. The table is kept as the record of the 2026-12-01 state.

| Claim in older documents | Finding |
|---|---|
| An LLM (Groq) generates tactical briefings | The Groq client exists but **is never called** anywhere, and never has been since the first commit [Code: `main/backend/pulse/intelligence/groq_client.py`; History: `git log -S get_groq_analyst`]. |
| Flink performs event-time normalisation, state reconstruction and feature computation | The Flink job only validates `event_id`/`event_type`, removes duplicates, and routes 9 raw topics into 5 normalised topics. Feature topics are declared but never produced [Code: `stream/flink/jobs/normalizer_job.sql`]. |
| Kafka processing is exactly-once (EOS) end to end | The runtime uses an idempotent producer, manual offset commits and an offset-deduplication table (effectively at-least-once with idempotent consumption). The transactional classes exist but are unused; transactions are only tested directly against the broker [Code: `stream/kafka_client.py`, `kafka_io.py`, `tests/test_kafka_integration_t1_t10.py::test_t5`]. |
| Historical sessions are real recorded F1 telemetry | All ten captures are synthetic or lab-composed; e.g. the "2021 Abu Dhabi" capture contains a driver who debuted in 2023 [Code: `captures/f1-2021-abu-dhabi/entry_list.json`, `sessions/registry.py::_apply_honest_session_provenance`]. |
| CALIBRE v4 archives are `.tar.zst` bundles with BLAKE3 / domain-tagged hashes | Archives are plain directories with SHA-256 digests; no BLAKE3, no domain-tagged prefixes [Code: `main/calibre_core/archive.py`, `durable.py`]. |

A full list is in [17](17-limitations-gaps-and-open-questions.md) §3.

---

## 6. Outcomes mapped to objectives

| Objective | Outcome evidence | Strength |
|---|---|---|
| O1, O2 | Contract tests reject naive timestamps; replay and live feeds share the same envelope [Code: `tests/test_contracts.py`, `test_live_timing_ingestion.py`] | Strong |
| O3 | Fusion tests cover provisional→confirmed, superseded, out-of-order arrival, conflict blocking [Code: `tests/test_fusion.py`] | Strong in unit tests; weaker in the live service because of routing gaps |
| O4 | Tests assert no hard-coded 76 s baseline, tri-state clean air, uncalibrated priors cannot confirm [Code: `test_phase3_f1_scientific.py`, `test_phase_i_scientific_semantics.py`, `test_fusion.py`] | Strong |
| O5 | 90 SIA test functions incl. lattice laws, tamper detection, replay equivalence, quarantine [Code: `main/sia_core_v3/tests/`]; 0 hash mismatches in replay and Kafka benchmarks [Code: `reports/benchmarks/phase_j_*.json`] | Strong |
| O6 | Cold seek to event 36,321 of Silverstone ≈ 15.0 s; warm keyframe seeks 0.3–1.2 s; WAL restart recovery 0.75 s with exact hash match [Code: `phase_j_replay_benchmarks.json`] | Strong (single machine) |
| O7 | Broker failover tests T1–T10; broker throughput up to ~84k msg/s; full pipeline with SIA 9.67 events/s [Code: `phase_j_kafka_sustained.json`] | Mixed |
| O8 | Revised model 94.4 % prediction-interval coverage on unseen 2023–24 races; point error 0.529 s vs 0.486 s for the naive previous-lap predictor on identical laps [Code: `phase_j_generalization.json`] | Mixed — see [12](12-testing-validation-benchmarks.md) |
| O9 | Six views, SSE stream with resume, browser screenshots [Code: `main/frontend/src/`; `docs/screenshots/`] | Implemented |
| O10 | Bundle creation and tamper detection tested [Code: `main/calibre_core/tests/test_durable_platform.py`] | Library only |

---

## 7. How to read the rest

- Architecture first: [03-system-architecture.md](03-system-architecture.md).
- History of how it got here: [02-history-and-evolution.md](02-history-and-evolution.md).
- Why things are the way they are: [04-decision-log.md](04-decision-log.md).
- Questions an examiner will ask: [16-viva-faq.md](16-viva-faq.md).

![Trackside view of the cockpit](screenshots/01_trackside_mission_control.png)

*Figure 1 — The Trackside view (screenshot preserved from earlier validation). The map shows cars placed along a circuit centreline; the right-hand shelf lists drivers; lower panels show fused consequence assessments. Positions on synthetic and lab sessions are estimated from lap progress, not measured GPS ([11](11-data-captures-and-circuits.md)).*
