# CALIBRE / Caliberv2: Independent Technical Audit

**Auditor:** Claude (Opus), acting as principal engineer, streaming architect, applied-AI reviewer and patent-landscape analyst
**Date:** 2026-12-01
**Commit audited:** `220f98e` (`main`, "Merge pull request #4 from ChiragHariprasad/docs-rebuild"). Your local `E:\Caliberv2` is on the same commit. I compared all 222 non-ignored files under `main/` by size and they are identical. The only local-only files are `.env` files and the Flink connector JAR, which is not in git.
**Mode:** Read-only. The only file created in your repo is this report. All runs happened on a separate clone in a cloud container.

> **Legend.** **CLAIMED** = what the vision or docs say. **IMPLEMENTED** = what the code does. **PROVEN** = what a test or run I executed shows. Severity: **CRITICAL / HIGH / MEDIUM / LOW**. Confidence: **(H/M/L)**. **UNVERIFIED** = I could not check it.
>
> **Important input gap.** `docs/PROJECT_DESCRIPTION.md` **does not exist**, either in the repo or in your local folder. I searched every `.md` file and the 94-page `Caliberv2_Full_Project_Report.pdf`. Neither "Anticipate the Consequences", "Trust the Evidence" nor the five operator questions appear anywhere. For Phase 2, the claims list therefore comes from (a) the vision text in your audit request, (b) `README.md`, and (c) `docs/01-project-overview.md`. Each claim is tagged with its source.

---

## 1. Executive summary

### Verdict (one paragraph)

Caliberv2 has two parts. One is a **genuinely good, carefully engineered integrity kernel** (`sia_core_v3`: content-addressed evidence, decision contracts, a 4-state lattice, origin-lineage independence, and hash-chained bitemporal revisions). The other is a **race-intelligence layer that does not yet deliver the vision.** That layer is six deterministic rule modules called "agents"; none uses an LLM. Every race it replays is **synthetic or lab-composed while labelled `OBSERVED`**. The flagship "driver-specific consequence" path, which turns a VSC/SC into a pit-window assessment, **never produces an assessment on a full race** because of a versioning bug. Kafka is configured with care at the producer and topic level, but the runtime has several real defects. Topic creation is a silent no-op. Driver partitioning is not deterministic. Flink re-keys away driver affinity. And on my run it **did not keep up with real time** (0.67× at 1× replay). The repo's own documentation is unusually candid about many of these gaps, which is a strength. The README, however, still oversells. **As a portfolio piece for Amazon it is risky as-is.** A good interviewer would find the synthetic-as-OBSERVED labelling or the dead pit-window path within minutes. Two to three weeks of P0 fixes, refocused on SIA plus an honest streaming story, would make it strong.

### Scorecard (0–10)

| Area | Score | One-line justification |
|---|---|---|
| Architecture | **5** | Clean envelope/finding/assessment contracts and a well-separated kernel. But there are two parallel agent architectures (`calibre_core/agents` is never used at runtime), 40+ dead topics, and Kafka is used as a side-effect log. |
| Core correctness | **4** | The SIA kernel is solid (deterministic, verified chains). The PULSE fusion has three confirmed logic bugs (§4), and the Kafka topic bootstrap is broken (§6). |
| Agent design | **3** | Rule-based `if/elif` modules dressed as "agents". Duplicated models produce correlated "independent" corroboration. Affected drivers come from pre-baked capture payloads. |
| Streaming design | **4** | Good producer and topic hygiene in intent, and broker-level tests pass on a live 3-broker cluster. But keying and partitioning are inconsistent, consumer state can't be rebuilt, and real time is not met. |
| Evidence/uncertainty rigor | **5** | Excellent inside SIA. Undermined by synthetic data labelled `OBSERVED`, hard-coded `COMPLETE` coverage in the fusion engine and UI, and the frontend silently falling back to fabricated data. |
| Testing/validation | **6** | 474 tests, 71% line coverage, SIA property tests, and Kafka tests passing live. But no test caught the pit-window bug, nothing asserts full-race outputs, and nothing evaluates assessment quality against ground truth. |
| Frontend | **4** | Builds cleanly, uses SSE, and has a real drill-down to SIA atoms. Silently mixes fabricated fallback data with live data, has static "COMPLETE" coverage, and has zero tests. |
| Documentation | **7** | `docs/01` and `docs/17` are honest and evidence-tagged, which is rare. The README overclaims, there are about 60 overlapping docs plus `legacy/` and `redundant/`, and the description file is missing. |
| Originality | **5** | SIA's combination (contracts + lineage-closure independence + bitemporal hash chain + finality quarantine) is a thoughtful synthesis. Each ingredient has strong prior art. |
| Production-readiness | **2** | Single-process, in-memory agent state with no rebuild from Kafka, no lockfile, committed SQLite WAL files, and an unofficial live-timing source. |

### Top 10 findings (ranked)

1. **CRITICAL (H). All replayed races are synthetic or lab-composed but every event is labelled `quality.interpretation = OBSERVED`.** 72,642 of 72,642 Silverstone envelopes are `OBSERVED`, with 110–114 s integer lap times, 31 laps in a "52-lap" race, and identical speed/gear/rpm on the grid. The loader rewrites `source.provider` but not `interpretation`. This defeats the observed/derived/inferred separation at its root. (`captures/*/envelopes.jsonl`, `replay/controller.py:157–178`)
2. **CRITICAL (H). The driver-specific pit-window consequence never reaches an assessment on a full race.** Fusion only publishes the pit-window v2 `if not current or current.assessment_version < 2` (`fusion.py:355`). Pace-deviation assessments have already bumped every driver past v2, so all 8 `PIT_WINDOW_OPPORTUNITY` findings are silently dropped. Measured: 213/213 assessments on Silverstone are `PACE_DEVIATION`, and 0 are pit-window assessments.
3. **CRITICAL (H). In Kafka mode the backend never creates topics, and SIA verdicts never reach fusion.** `if not self._admin: return` (`kafka_client.py:144`) is always true, because a confluent `AdminClient` has `len()==0` and so is falsy. Broker auto-create is off (`docker-compose.kafka.yml`). The integrity topic is also missing from the catalogue. Every `IntegrityAgent` publish failed in my run (116 failures in 90 s), and the bus raises before local dispatch, so the integrity gate is disconnected.
4. **HIGH (H). Integrity verdicts are attributed to the wrong driver.** `IntegrityAgent` emits every changed decision with `subject=trigger_event.subject` (`integrity/agent.py:560`). A verdict about car 44's lap gets keyed to whichever car's event triggered the tick, and fusion then blocks or rejects the wrong driver.
5. **HIGH (H). "Driver-specific" consequences are not driver-specific.** The drivers who get pit-window findings come from the capture's pre-baked `affected_drivers` list, or else the **4 lowest car numbers** (`tyre_strategy.py:320–326`). Savings were identical for all drivers (10.5 s ± 3.01, then 13.0 s ± 3.01) because they use generic priors that never calibrate on these captures.
6. **HIGH (H). "Agents" are deterministic rule functions, and two of them are the same model twice.** There are no LLM calls (the Groq client is dead code and `groq` is not even a dependency). Vehicle-Response and Tyre-Strategy each instantiate the same `RollingCleanAirPaceEstimator` and `FuelCompensatedDegradationModel` on the same laps, and fusion counts "≥2 distinct agents" as independent corroboration (`fusion.py:218–224`).
7. **HIGH (H). Not real-time in Kafka mode, by the repo's own benchmark and by my run.** The repo's benchmark shows an end-to-end p50 latency of 27.8 s, p95 of 71.9 s, and 9.67 ev/s (`reports/benchmarks/phase_j_kafka_sustained.json`). My run reached 0.67× real time at 1× replay, and only ~1.6× when asked for 5×. The cause is a synchronous `acks=all` round-trip per event and per finding inside the replay loop.
8. **HIGH (H). Kafka partitioning does not deliver the ordering it advertises.** `DriverSlots` is never seeded (`kafka_io.py:291`), so driver→partition depends on arrival order and differs across processes and restarts. The Flink upsert sinks key by `event_id`, which re-hashes a driver's events across all 11 partitions. Race-wide events sit on single-partition topics with no ordering relative to driver topics.
9. **HIGH (H). The UI fabricates certainty and data.** The `EvidenceDrawer` shows a static "COMPLETE (Agent 1–4)" coverage matrix and "AI Tactical Intelligence Briefing" (`EvidenceDrawer.tsx:83–103`). `loadSnapshot()` silently substitutes hard-coded mock drivers and assessments per field (`api.ts:78–90`). The telemetry modal says channels are "strictly never synthetic" on synthetic data.
10. **MEDIUM (H). No ground-truth evaluation of the agents' actual outputs.** The real-data evaluation (6 FastF1 races) covers only next-lap pace prediction. The interval logic credited with 93.9% coverage exists only in the evaluation harness, not in the runtime agent. The fuel-compensation ablation shows no benefit (MAE 0.5141 vs 0.5094). VSC/SC consequences, pit recommendations and integrity gating are never scored against what actually happened.

### Patent verdict (summary)

Not legal advice: **have a registered patent agent or attorney review before filing.** Of seven candidate concepts, none is STRONG. **Two are MODERATE at best** if reframed as a technical improvement to a data-processing system: (P1) decision-scoped evidence contracts evaluated against valid-time and knowledge-time with slot deadlines and finality quarantine; (P2) lineage-closure source-independence scoring used to gate verdicts. **Three are WEAK** (hash-chained bitemporal revisions, deterministic replay rebuild, integrity-gated advisory status). **Two are NOT PATENTABLE as-is** because the code doesn't actually implement them as claimed (enforced evidence-class separation; driver-specific uncertainty-aware fusion). **Disclosure risk is serious.** The repo is **public** at `github.com/ChiragHariprasad/Caliberv2`. I cloned it anonymously on 2026-12-01, and all 47 commits are authored by "Chirag H"/"ChiragHariprasad". Inventorship and ownership must be settled first, and for Europe (absolute novelty) and very likely India, earlier public disclosure is probably already novelty-destroying. See §11.

---

## 2. What the system actually is (Phase 1, written before reading the description)

### 2.1 Repo map

| Area | Path | Lang | Size | Role (verified) |
|---|---|---|---|---|
| Backend app "PULSE" | `main/backend/pulse/` | Python 3.12 | ~14k LOC | FastAPI app, replay controller, live SignalR client, in-process event bus, Kafka client, 6 agents, state store, SSE |
| Integrity kernel "SIA" | `main/sia_core_v3/sia_core/` | Python (stdlib only) | ~3.2k LOC | Contracts, ledger, evaluator, lattice, hash-chained revisions, WAL |
| "CALIBRE core" | `main/calibre_core/` | Python | ~2.4k LOC | Archive bundles, admission chain, **a second set of 5 agents**. **Not imported by the runtime** (only by tests and `scripts/archive_capture.py`). |
| Frontend | `main/frontend/src/` | React 19 + TS + Vite | ~9.9k TSX + 7k CSS | 6-view cockpit, SSE + polling |
| Flink job | `main/backend/pulse/stream/flink/jobs/normalizer_job.sql` | Flink SQL | 352 | Dedup + route 9 raw topics → 5 normalized topics |
| Infra | `docker-compose.kafka.yml` | YAML | 110 | 3-broker KRaft Kafka (RF 3, min.isr 2), Kafka-UI, Flink JM/TM |
| Scripts | `main/scripts/` | Python | ~8k LOC | Acquisition, benchmarks, Playwright checks |
| Data | `captures/` (10 × 26–80 MB JSONL), `data/` (FastF1/OpenF1 caches, SQLite) | — | ~520 MB | Replay inputs, offline-eval inputs |
| Tests | `main/backend/tests`, `main/sia_core_v3/tests`, `main/calibre_core/tests` | pytest | 474 tests | See §4.5 |
| Docs | `docs/` (19 files + Obsidian map), `legacy/`, `redundant/`, `reports/` | MD/JSON | ~60 docs | See §9 |

Entry points: `uvicorn pulse.main:app` (`main/backend/pulse/main.py:427`), `vite` dev server, and the root CLIs `f1_live.py` and `f1_ui.py`. Run modes: `PULSE_TRANSPORT_MODE` = `KAFKA` (default, fail-fast) | `MEMORY` | `SIMULATOR` (`config.py`).

### 2.2 What it actually does, in my own words

PULSE **replays a JSONL file of pre-built "envelopes"** (or, optionally, connects to the unofficial F1 live-timing SignalR feed) and pushes each event through a pipeline:

1. A **normalizer** validates the envelope schema, dedups by `event_id`, and routes by `event_type` into 5 "normalized" streams. Nothing is transformed. "Normalize" here means validate-and-route.
2. **Five rule modules plus one integrity module** subscribe to those streams:
   - *Event-Control* turns race-control events into lifecycle findings (SC/VSC/flags/retirements).
   - *Track-State* tracks sector and weather state.
   - *Vehicle-Response* runs a causal rolling clean-air lap-time baseline and classifies each lap as nominal, dirty air, thermal degradation, or outlier.
   - *Tyre-Strategy* runs the same estimators plus a pit-loss simulator and, on VSC/SC, emits pit-window "opportunities".
   - *Integrity* converts events to SIA atoms, evaluates 5 decision contracts, and emits verdict findings.
3. A **fusion** module combines findings per driver into versioned **Assessments**, gated by conflict rules and by the latest SIA verdict.
4. A **state store** projects everything into snapshots, which go to the browser over **SSE**.

In `KAFKA` mode, raw events are produced to Kafka, normalized either by Flink or by the same Python normalizer re-publishing to Kafka, and consumed back by one consumer loop **in the same process**. Agent findings and assessments are also produced to Kafka, but **nothing consumes them**. They are write-only audit topics, and the agents hand findings to fusion through the local in-process bus.

**Seek and replay** works by resetting state and re-running events locally (no Kafka side effects), with in-memory keyframe checkpoints every 2,000 events. SIA writes its ledger and verdict chains to SQLite WAL.

### 2.3 Actual data-flow diagram

```mermaid
flowchart LR
  subgraph SRC[Sources]
    CAP["captures/*/envelopes.jsonl<br/>(all synthetic or LAB;<br/>labelled OBSERVED)"]
    LIVE["livetiming.formula1.com<br/>SignalR (unofficial)"]
  end
  RC["ReplayController<br/>controller.py"] -->|publish=True| PRAW
  LIVE --> LTS["LiveTimingService<br/>live_timing.py"] --> RC
  CAP --> RC

  subgraph K["KAFKA mode only"]
    PRAW["pulse.raw.* (9 topics)<br/>partition = DriverSlots(arrival order) % 11"]
    FL["Flink SQL (optional)<br/>dedup by event_id, keyed upsert<br/>(re-hashes by event_id)"]
    PYN["Python StreamNormalizer<br/>(fallback, in-process)"]
    PNORM["pulse.norm.* (5 topics)"]
    CONS["Single aiokafka consumer<br/>group pulse-backend-normalised-consumer-v2<br/>offset dedup → data/pulse_verdicts.sqlite"]
    DEAD["pulse.agent.*, pulse.intelligence.*<br/>WRITE-ONLY (never consumed)<br/>+ 40 calibre.* topics never used"]
  end
  PRAW --> FL --> PNORM
  PRAW -. "if Flink offline" .-> PYN --> PNORM
  PNORM --> CONS

  subgraph MEM["MEMORY mode / seek rebuild"]
    BUS["PulseEventBus (in-process)"]
  end
  RC -. "MEMORY or seek (publish=False)" .-> BUS

  CONS --> AG
  BUS --> AG
  subgraph AG["Rule 'agents' (same process, sequential awaits)"]
    A1["01 Event-Control"]
    A2["02 Track-State"]
    A3["03 Vehicle-Response<br/>(pace estimator #1)"]
    A4["04 Tyre-Strategy<br/>(pace estimator #2 = same model)"]
    A6["06 Integrity → sia_core_v3<br/>ledger, contracts, hash chain"]
  end
  A1 & A2 & A3 & A4 & A6 -->|"Finding via local bus<br/>(+ Kafka publish, must ack first)"| FU["05 Fusion<br/>rule gates → Assessment v1..vN"]
  A6 --> WAL[("data/sia_ledger.sqlite<br/>WAL")]
  FU --> ST["StateStore / projections"]
  ST -->|"SSE /api/stream<br/>+ REST polling"| UI["React cockpit<br/>(falls back to mock data.ts)"]
```

### 2.4 What ran and what didn't (details in Appendix)

| Item | Result |
|---|---|
| `pytest` (all 3 suites, no Kafka) | **454 passed, 1 failed, 19 skipped** in 95 s. Coverage **71%** (11,728 statements). |
| The failure | `test_phase10_audit_regressions.py:112`. FastAPI 0.165 wraps included routers (`_IncludedRouter`), so `app.routes` no longer lists `/api/replay/status`. This is not a code bug: **dependencies are unpinned (no lockfile)**. |
| Kafka tests on a live 3-broker KRaft cluster I started from the repo's compose file | **37 passed, 6 skipped** (Flink). The broker layer (RF/ISR, transactions, DLQ, failover tests T1–T10) works. |
| Flink | Not run. The connector JAR the compose file mounts (`main/docker/flink/lib/flink-sql-connector-kafka-3.1.0-1.18.jar`) is **not in git**, so a fresh clone can't start Flink. UNVERIFIED beyond static reading. |
| Headless full-race replay (MEMORY, Silverstone, 72,642 events, via seek) | 64 s, **~1,130–1,210 ev/s**, 0 agent failures. Output mix in §4. |
| Same replay twice | **Semantic output identical** (same digests of assessment content and SIA verdict hashes). **IDs differ** (`uuid4` in finding IDs and run IDs). |
| KAFKA mode, Python normalizer, 1× and 5× replay | 1× → **0.67× real time**. 5× → **~1.6× achieved**. First-start consumer join took ~30 s. 116 integrity publishes failed (missing topic). |
| Frontend `npm ci && tsc -b && vite build` | Clean. 489 kB JS bundle. **No tests, no ESLint.** |
| `ruff` | 486 findings, mostly pyupgrade style. **64 `BLE001` blind `except`.** |
| `mypy pulse` | 26 errors, all in `live_timing.py` (websockets API typing). |

---

## 3. Claim → Implementation → Proof

### 3.1 Claims list

Sources: **[V]** = your vision text, **[R]** = `README.md`, **[D]** = `docs/01-project-overview.md`.

- **C1 [V]** Real-time F1 race intelligence.
- **C2 [V]** Driver-specific consequence assessment.
- **C3 [V]** Evidence-aware: every conclusion traces to evidence.
- **C4 [V]** Explainable: the "why" is available for each assessment.
- **C5 [V]** Uncertainty-honest: uncertainty is quantified and never hidden.
- **C6 [V]** Human-in-the-loop decision support (advisory, not authoritative).
- **C7 [V]** Answers "What is happening?"
- **C8 [V]** Answers "Who is affected?"
- **C9 [V]** Answers "Why does it matter?"
- **C10 [V]** Answers "What could happen next?"
- **C11 [V]** Answers "How much can we trust this?"
- **C12 [R]** "Multi-agent" analytics with 5 specialist agents plus an integrity agent.
- **C13 [R][D]** Observed / derived / inferred / predicted are distinguished ("Never fabricate certainty or synthetic telemetry").
- **C14 [R][D]** Public feeds sharing an upstream are detected as common-cause, not independent corroboration.
- **C15 [D]** Tamper-evident hash-chained conclusions with bitemporal as-of queries.
- **C16 [R]** Seek plus deterministic rebuild gives bit-identical hashes and chains.
- **C17 [R][D]** Fault-tolerant Kafka (RF 3, min.isr 2), driver-affine partitions, DLQ, manual commits.
- **C18 [R]** Flink stream normalization.
- **C19 [D]** Fusion never marks `CONFIRMED` without a HEALTHY+final SIA verdict or independent corroboration.
- **C20 [R]** Live public F1 SignalR ingestion.
- **C21 [D]** Calibrated prediction intervals on unseen races.
- **C22 [D]** CALIBRE archive bundles for long-term portable evidence.

### 3.2 Traceability matrix

| Claim | Where implemented | Status | Evidence of correctness |
|---|---|---|---|
| C1 real-time | `replay/controller.py` loop, `main.py` consumer, `live_timing.py` | **PARTIAL / CONTRADICTED in KAFKA mode** | MEMORY: ~1,100 ev/s offline (my run). KAFKA: 0.67× real time (my run); repo's own p50 27.8 s, p95 71.9 s (`phase_j_kafka_sustained.json`). |
| C2 driver-specific | `tyre_strategy.py:310–418`, `fusion.py:346–360, 437–521` | **CONTRADICTED** | Silverstone: 0 pit-window assessments (version-gating bug). Affected drivers come from payload or the 4 lowest numbers. Identical savings across drivers. |
| C3 evidence-aware | `Finding.evidence_refs`, `Assessment.evidence_refs`, SIA `raw_event_ids` | **PARTIAL** | SIA atoms carry `raw_event_ids` and the UI Decision Inspector resolves them (`bridge.py:374–417`). Assessment evidence is a flat ID list with no resolver in the UI. Fusion **mutates already-published assessments in place** (`fusion.py:333–338`). |
| C4 explainable | Template strings in `fusion.py:459–464, 575–584`; `sia_core.explain` | **PARTIAL (templated)** | Narratives are deterministic f-strings, which is good: no hallucination. They're shallow. The SIA explanation is real and grounded. |
| C5 uncertainty-honest | `Assessment.uncertainty`, `calibration_status`, SIA states | **PARTIAL / CONTRADICTED at edges** | Backend tags priors honestly (`PRIOR_UNMEASURED`). But fusion v1 hard-codes `data_coverage` COMPLETE (`fusion.py:393–398`), the UI hard-codes COMPLETE (`EvidenceDrawer.tsx:83–103`), and synthetic data is `OBSERVED`. |
| C6 human-in-the-loop | Advisory labels (`strategy_scope="ADVISORY_LOCAL_PIT_WINDOW_ONLY"`) | **PARTIAL** | Purely display. No operator acknowledgment, override or feedback capture anywhere (grep: none). |
| C7 what is happening | Event-Control and Track-State findings, timeline | **FULLY (heuristic)** | 10 lifecycle findings on Silverstone. Correct mapping is tested (`test_agents.py`). |
| C8 who is affected | Event-Control `affected_drivers` from payload; Tyre-Strategy target list | **STUB (hard-coded inputs)** | Exposure is `CRITICAL_OPPORTUNITY` for list index 0, else `HIGH_TRAFFIC_RISK` (`event_control.py:143`). |
| C9 why it matters | Fusion narratives | **PARTIAL (templated)** | e.g. "pace deviation (BASELINE_INITIALIZING)". 213/213 outputs are pace notes. |
| C10 what next | `Forecast` with `horizon_laps=2` | **STUB / hard-coded** | `position_delta_range=(0,1)` (v1), `(0,0)` (v2), `(-1,0) if in_traffic` (pace). Constants, not a model. Never evaluated. |
| C11 how much to trust | SIA verdict, conflicts list, status policy | **REAL in SIA, wrongly wired** | Works in MEMORY mode. Disconnected in KAFKA mode (finding #3) and mis-attributed by driver (finding #4). |
| C12 multi-agent | `pulse/agents/*.py` | **CONTRADICTED (rule pipeline)** | No LLM, no autonomy, no planning or tools. These are deterministic subscribers (§5). |
| C13 class separation | `Interpretation` enum in `contracts.py:99–103` | **PARTIAL (labels only, not enforced)** | Nothing prevents `OBSERVED` on synthetic data, or "NOMINAL_PACING" (a judgement) being labelled `OBSERVED` (`vehicle_response.py:224–227`). |
| C14 common-cause detection | `OriginRegistry.closure / max_independent` (`model.py:89–126`); bridge origins (`bridge.py:32–48`) | **IMPLEMENTED in SIA, never exercised by runtime data** | Every capture has one provider, so depth is always 1. SIA flagged `COMMON_CAUSE_EXPOSURE` on all 601 lap-time decisions (my run), which is correct but trivially so. |
| C15 hash chain + bitemporal | `verdict.py:122–176`, `engine.py:306–431`, `wal.py` | **FULLY** | `verify_chains()` → 1,221/1,221 OK (my run). Tamper tests in `sia_core_v3/tests`. Unkeyed SHA-256, so not tamper-*proof* (§4.1). |
| C16 bit-identical rebuild | Seek path plus logical knowledge time | **PARTIAL** | SIA verdict hashes identical across runs (my digest). Finding and assessment IDs are random (`uuid4`). |
| C17 fault-tolerant Kafka | `kafka_io.py`, compose | **PARTIAL** | Broker tests pass live. But topic bootstrap is broken, partitions aren't deterministic, there's no state rebuild, the DLQ is fed only on validation errors, and the runtime is at-least-once (not EOS). |
| C18 Flink normalization | `normalizer_job.sql` | **STUB (dedup + route only)** | No transformation, watermarks unused, breaks driver keying. JAR missing from git. |
| C19 confirmation policy | `fusion.py:226–260` | **FULLY (as code), untested at full race** | Unit-tested in `test_fusion.py`. On Silverstone, 0 assessments reached CONFIRMED (all HOLD or REJECTED). |
| C20 live ingestion | `live_timing.py`, `live_service.py` | **IMPLEMENTED, UNPROVEN live** | Parser tests use recorded frames (`test_live_timing_ingestion.py`). I did not test against a live session (none on 2026-12-01). Legal/ToS risk (§7). |
| C21 calibrated intervals | `analytics/baseline_comparison.py:442–466` | **PARTIAL (harness-only)** | 93.9% coverage comes from evaluation-only interval code. The runtime uses fixed 2.6σ, about 90.4% per README L481. |
| C22 archive bundles | `calibre_core/archive.py` | **IMPLEMENTED as library, not integrated** | `test_durable_platform.py` passes. Never called by the service. |

### 3.3 The five operator questions

| Question | Where answered | Nature of the answer | Verdict |
|---|---|---|---|
| What is happening? | `EventControlAgent`, `TrackStateAgent` → timeline and race-control feed | **Heuristic mapping of observed race-control messages.** Correct for clean inputs. | Real (shallow) |
| Who is affected? | `payload["affected_drivers"]` (pre-baked in captures), or `sorted(driver numbers)[:4]` | **Hard-coded.** The system does not compute exposure from positions, gaps or pit-lane timing. | Hard-coded |
| Why does it matter? | Fusion f-string narratives | **Templated text** filled from finding fields. Grounded but generic. | Heuristic |
| What could happen next? | `Forecast.position_delta_range` constants; pit-loss arithmetic `saving = prior_green − prior_vsc` | **Constants plus generic priors.** Never back-tested. | Hard-coded / heuristic |
| How much can we trust this? | SIA verdict + conflict list + `calibration_status` | **Real, principled lattice**, but driver-misattributed (#4), disconnected in Kafka mode (#3), and computed over data whose provenance labels lie (#1). | Real but compromised |

No answer anywhere is LLM-generated. That is good for grounding, but it means the "AI" framing in the UI ("AI Tactical Intelligence Briefing") is inaccurate.

---

## 4. Core audit

### 4.1 SIA kernel (`main/sia_core_v3/sia_core/`)

**OK, and here is why.** This is the strongest code in the repo.

- **Content-addressed identity.** `EvidenceAtom.atom_id = sha256(RFC8785 canonical JSON)` (`model.py:164–207`). Re-ingesting the same observation is a `DUPLICATE`, not new evidence (`ledger.py:149–151`). That makes "replay looks like corroboration" impossible.
- **Lineage-closure independence.** `OriginRegistry.closure()` follows declared upstreams, so `PITWALL` and `TRACINGINSIGHTS` both resolve to `F1_FOM_TIMING` and are not independent (`model.py:89–126`). This is a real implementation of correlated-source handling.
- **Monotonic knowledge time.** Admission rejects knowledge-time regression (`ledger.py:133–134`), and the bridge clamps to the clock (`integrity/agent.py:313–336`). "As of K" answers can't change retroactively.
- **Timeline semantics.** Before its first breakpoint the state is `UNKNOWN`, never back-filled (`algebra.py:148–150`).
- **Hash chain.** `record_hash = H(content_hash, prev, rev, kt, reason)` with full re-verification (`verdict.py:122–143`). 1,221/1,221 chains verified in my run.
- **Determinism.** Decimal quantization, sorted canonical JSON, and no wall clock in the replay path. Identical verdict hashes across two runs (Appendix A.6).
- **Test quality is genuinely good.** Lattice laws, formal invariants, property tests, tamper and quarantine tests (`tests/test_formal_invariants.py`, `test_properties.py`).

**Findings**

| ID | Sev | Conf | Finding | Evidence |
|---|---|---|---|---|
| S-1 | MEDIUM | H | The hash chain is **tamper-evident only against naive edits**. It uses unkeyed SHA-256 with no signature, no external anchor and no Merkle root publication. Anyone with write access to the SQLite file can recompute the whole chain. | `verdict.py:122–126`, `wal.py` |
| S-2 | LOW | H | `max_independent` is brute-force over all subsets, exponential in the number of origins. Fine at n≤10, unbounded otherwise. | `model.py:117–126` |
| S-3 | MEDIUM | H | **Finality quarantine fires constantly in practice.** 1,999 `POST_FINALITY_QUARANTINED` events on one race for `driver_position` decisions (my run). The contract's deadlines don't match a 1 Hz position stream, so either the contract or the decision granularity is wrong for this data. | Appendix A.5 |
| S-4 | MEDIUM | H | **Every lap-time decision is DEGRADED on every capture** (600/600 Silverstone). The cause is the single-origin `COMMON_CAUSE_EXPOSURE` witness. That is "honest", but it means the integrity layer can never say HEALTHY on any data the project ships, so the confirmation path in fusion is unreachable in practice. | Appendix A.5 |
| S-5 | LOW | M | The time-class mismatch looks plausible but is UNVERIFIED in impact. The `lap_time` contract requires `ABSOLUTE_UTC` for `lap_record` (`integrity/contracts.py:41`), while the bridge types atoms `SESSION_ELAPSED` whenever `session_elapsed_ms` is present (`bridge.py:292–296`), which is always. | static reading |

### 4.2 PULSE pipeline correctness

| ID | Sev | Conf | Finding | Evidence |
|---|---|---|---|---|
| P-1 | **CRITICAL** | H | **The pit-window assessment is suppressed once pace assessments exist.** `if not current or current.assessment_version < 2: _publish_superseding_v2(...)`. Pace assessments increment the version on every deviation. On a real race the pit-window v2 is never published, and its ID (`...-v2`) would collide with a pace v2 anyway. | `fusion.py:346–360, 523–526`. Measured: 8 PIT_WINDOW findings → 0 assessments. |
| P-2 | HIGH | H | **Published assessments are mutated in place.** On `DRIVER_EVENT_EXPOSURE`, fusion edits `current.supersedes_assessment_id` and appends evidence to an object already sent over Kafka and SSE. It also overwrites a v5 pace assessment's `supersedes` pointer to `v1`, corrupting the revision chain. | `fusion.py:327–338` |
| P-3 | HIGH | H | **Cross-driver integrity attribution** (finding #4). | `integrity/agent.py:466–539, 560` |
| P-4 | MEDIUM | H | The **pace sign is discarded**: `gap_range = (-|Δ| − u, −|Δ| + u)`, so a faster-than-baseline lap is forecast as a time loss. | `fusion.py:568–571` |
| P-5 | MEDIUM | H | **Silent defaults fabricate facts.** A retirement reason defaults to "Mechanical failure". The lap number defaults to 2 (`vehicle_response.py:164`) or 1 (`tyre_strategy.py:171`). Uncertainty defaults to 0.5 or 3.0 s. A missing team in the UI defaults to "Ferrari" (`EvidenceDrawer.tsx:13`). | `event_control.py:284` etc. |
| P-6 | MEDIUM | H | **Hard-coded coverage claims.** Provisional v1 always reports `event_context: COMPLETE, track_state: COMPLETE`, whatever the data. | `fusion.py:393–398` |
| P-7 | MEDIUM | H | **Errors are swallowed and processing advances.** Normalized handlers `log.error` and continue (`main.py:133–171`), and then the consumer still records the offset in the verdict sink and commits (`main.py:333–335`). A failed agent step is never retried and never DLQ'd. Only parse/validation errors reach the DLQ. | `main.py:125–171, 311–340` |
| P-8 | MEDIUM | H | **The pause buffer can lose data.** `deque(maxlen=5000)` silently drops the oldest buffered messages, while later messages in the same partition advance the committed offset past them. A crash loses the buffered events. | `main.py:256, 322–335` |
| P-9 | MEDIUM | H | **Test-environment filters live in the production consumer.** It drops run IDs starting `bench-`/`diag-` and sessions starting `e2e-session-`/`sess-ph-`. | `main.py:303–310` |
| P-10 | MEDIUM | M | **Unbounded memory.** `StreamNormalizer._seen_events` is an unbounded set for the life of a run (`normalizer.py:16`). Assessment `evidence_refs` accumulate every predecessor's evidence (`fusion.py:586–589`), so payload size grows linearly with the number of revisions. | static |
| P-11 | LOW | H | **Routing diverges between the Python and Flink paths.** `PIT_SPEED`/`SPEED_TRAP` go to `driver_state` in Python, but to `raw.race_control` → `norm.race_events` via Flink, because `raw_topic_for_event` falls through to race_control. So agent inputs depend on deployment mode. | `normalizer.py:62–67`, `topics.py:78` |
| P-12 | LOW | H | **Time compression.** Replay caps inter-event gaps at 2.5 s (`controller.py:554`), so long SC periods and red flags are compressed in wall time. | static |

### 4.3 Evidence-aware, observed vs derived vs inferred

- **Typed in schema: yes** (`Interpretation`, `Completeness`, `FindingStatus`, `CleanAirStatus`).
- **Enforced: no.** No validator checks that an `OBSERVED` finding's evidence is itself observed, or that synthetic regimes can't emit `OBSERVED`. The loader fixes `provider` but leaves `interpretation=OBSERVED` (`controller.py:166–178`). SIA's `_interpretation_to_grade` maps `OBSERVED → HEALTHY` (`bridge.py:129–136`), so **synthetic data is graded as healthy, observed evidence.**
- **Missing data:** handled explicitly in many places (tri-state clean air, `INSUFFICIENT_DATA` outcomes, `PRIOR_UNMEASURED`). Silently defaulted in others (P-5, P-6). **Mixed.**

### 4.4 Is confidence principled?

- **SIA:** yes. It's a lattice with declared tolerances, freshness, deadlines and k-of-n. These are magic numbers, but declared per contract and versioned (`integrity/contracts.py`), which is the right pattern.
- **PULSE:** no probabilities at all, which is honest. But thresholds are fixed constants: 1.8 s clean-air threshold, 0.35 s / 1.5σ outlier, tyre age ≥10, `2.6σ` intervals, priors 21.5/11.0/8.5 s pit loss (`pace_and_tyre.py:22–41, 82, 326`; `vehicle_response.py:200–212`). The priors are explicitly tagged as unmeasured, which is good. **Pit-loss priors are not circuit-specific** (Monaco and Silverstone get the same 21.5 s).
- **Correlated sources:** implemented in SIA (C14). **Not** implemented in fusion: "≥2 distinct calibrated agents" counts two agents running the same estimator on the same laps as independent (`fusion.py:218–224`).

### 4.5 Test quality

| Aspect | Assessment |
|---|---|
| Volume | 474 tests, 71% coverage. SIA 85–99%; agents 51–95%; `kafka_client.py` 30%; `main.py` 49%; `orchestrator.py` 12%. |
| Meaningful assertions | SIA and fusion unit tests assert semantics (statuses, conflicts, hashes). Good. |
| Property/replay tests | Present in SIA (`test_properties.py`, `test_formal_invariants.py`). |
| **Missing, on the riskiest paths** | (a) No full-race golden test asserting that a VSC produces a pit-window assessment, which would have caught P-1. (b) No test that integrity verdicts reach fusion in KAFKA mode (#3). (c) No test of the driver attribution of SIA findings (P-3). (d) No test that `KafkaBroker.start()` actually creates topics on an empty cluster. (e) No frontend tests at all. (f) No test that synthetic regimes can't emit OBSERVED. |
| Environment fragility | 1 failure from an unpinned FastAPI. 19 tests silently skip without Docker. |

---

## 5. Agent architecture audit

### 5.1 Inventory

| Agent | Purpose | Inputs | Outputs | "Model" | State | Orchestration |
|---|---|---|---|---|---|---|
| 01 Event-Control (`event_control.py`) | Race-control lifecycle; driver exposure on VSC | `norm.race_events` | `RACE_EVENT_LIFECYCLE`, `DRIVER_EVENT_EXPOSURE`, `STEWARD_ACTION`, `DRIVER_RETIREMENT` | `if/elif` on `event_type` | Current lifecycle | Awaited inline by the consumer or bus |
| 02 Track-State (`track_state.py`) | Sector flags and weather | race_events, track_segments | `WEATHER_STATE`, `TRACK_CONDITION_STATE`, … | Rules | Sector dict | Inline |
| 03 Vehicle-Response (`vehicle_response.py`) | Lap pace vs causal clean-air baseline; classify | driver_laps, driver_state | `PACE_DEVIATION` | `RollingCleanAirPaceEstimator` + `FuelCompensatedDegradationModel` | Per-driver memory | Inline |
| 04 Tyre-Strategy (`tyre_strategy.py`) | Degradation; pit-window under VSC/SC | race_events, driver_state, tyre_stints | `DEGRADATION_ANALYSIS`, `PIT_WINDOW_OPPORTUNITY` | **Same two estimators again** + `PitWindowStrategySimulator` | Per-driver memory | Inline |
| 05 Fusion (`fusion.py`) | Combine into Assessments | All findings (local bus) | `Assessment` v1..vN | Rule gates (`_detect_conflicts`, `_classify_v2_status`) | Per-driver buffers (25) | Called per finding |
| 06 Integrity (`integrity/agent.py`) | SIA evaluation | All normalized streams | `INTEGRITY_ASSESSMENT` | `sia_core_v3` | Ledger + chains (+WAL) | Inline |
| (unused) `calibre_core/agents/*` | Timing, VehicleTelemetry, Spatial, SessionContext, FeedSupervisor archetypes | — | `EvidenceAtom`s | — | — | **Never wired into the runtime** (only tests) |
| (dead) `GroqRaceAnalyst` | LLM briefing | — | — | `openai/gpt-oss-120b` via Groq | — | **Never called**. The fallback hard-codes `"confidence": 84` and "Box box" radio text (`groq_client.py:50–60`). |

### 5.2 Is it really multi-agent?

**No.** It is **one sequential event pipeline with six deterministic subscriber functions**, all in the same process and the same event loop, awaited one after another (`main.py:125–171`). There is no autonomy, no goals or planning, no tool use, no negotiation, no LLM, and no independent deployment or scaling. Calling these "agents" is a naming choice. In an Amazon-level review it will read as **over-claiming**, unless you deliberately frame them as "specialist analyzers" or "stream operators".

**Are the boundaries justified?** Partly. Event-Control, Track-State and Integrity are separable concerns. **Vehicle-Response and Tyre-Strategy should be one "pace & tyre model" operator**, because they duplicate the same estimators on the same input. Fusion is legitimately separate. A single typed `RaceStateModel` with pure functions would be **simpler, cheaper and more testable**, with identical outputs.

### 5.3 Contracts and failure handling

- **Typed I/O:** yes, Pydantic `EventEnvelope`/`Finding`/`Assessment` (`contracts.py`). But `result` and `uncertainty` are untyped `dict[str, Any]`, and fusion reads 20+ keys by string (`fusion.py:442–451`). There is no per-finding-type schema, so a renamed key silently degrades to defaults.
- **Malformed/empty output:** validation errors are logged and dropped (`fusion.py:268–272`).
- **Retries/timeouts/circuit breakers:** none at agent level. `CalibreConsumer` has retry/backoff but is **unused**.
- **Hallucination controls:** not needed, since there's no LLM. **Grounding:** every Finding carries `trigger_event_id` and `evidence_refs`. Assessments carry `supporting_finding_refs`. There is **no path where free text enters an assessment without a finding behind it.** The text, however, can state things the evidence doesn't support (P-5, P-6, hard-coded forecasts).

### 5.4 Latency and cost

- Per event: microseconds to sub-millisecond per agent (p95 ≤ 4.3 ms for Integrity, my run).
- LLM calls per event: **0**. Cost per race: about $0 compute plus Kafka.
- **The bottleneck is transport, not agents.** Each finding publish awaits an `acks=all` delivery (`kafka_client.py:197–224`) before local dispatch. With ~8,200 integrity findings per race, that serializes thousands of broker round-trips. That is why KAFKA mode is slower than real time (finding #7).
- Back-pressure: none between replay and consumer (the replay loop is simply slowed by awaits). SSE queues are bounded with drop-oldest (`store.py:434–488`), which is OK.

### 5.5 Conflict resolution and fusion

Fusion is a **priority rule list, not an average**: integrity reject > traffic conflict > uncalibrated > awaiting corroboration (`fusion.py:226–260`). That is principled in shape: it is conservative and explicit, with conflicts surfaced as strings. Its weaknesses:

1. It is defeated by P-1, P-2 and P-3.
2. It treats correlated agents as independent.
3. It has no notion of evidence weight or recency beyond "last 25 findings".

### 5.6 Failure isolation

Everything runs in one process, so if any agent raises, the shared handler catches it and the others still run (`main.py:125–134`). A slow agent, though, **stalls all agents and the consumer** (sequential awaits). The Kafka consumer task dying is logged once (`main.py:345–347`) with no restart and no health signal. Agent state is in memory, so **a process restart loses all agent state**, and the consumer resumes from committed offsets with empty models. Seek can rebuild from the capture file, but **not from Kafka**.

### 5.7 Driver-specific modelling

**Generic.** Inputs that would make it driver-specific (position, gap ahead/behind, pit-lane loss at this circuit, rejoin position, tyre age vs compound life) are mostly available in the envelopes but unused in exposure. The pit simulator does compute a re-entry rank from field gaps (`pace_and_tyre.py` `evaluate_pit_window`), but because the targets are pre-selected and pit loss never calibrates on these captures, the measured outputs were identical across drivers (Appendix A.5).

### 5.8 Evaluation: what exists and what's missing

- **Exists:** walk-forward next-lap pace prediction on 6 FastF1 races plus a 17-race generalization, against 6 baselines, with an ablation (`reports/benchmarks/*.json`). This is credible work. Two caveats: (a) the headline "revised" intervals are harness-only code; (b) MAE comparisons are made on different subsets (1,560 vs 1,866 predicted laps, because the model abstains).
- **Missing:** any ground-truth evaluation of **assessments**: VSC/SC consequence, pit-window recommendation quality, "who is affected", forecasts, and integrity-gate precision.

**Proposed evaluation design (concrete):**

1. **Dataset:** every SC/VSC/red-flag window in 2019–2024 from FastF1 race-control plus lap and pit data (roughly 150–250 events), split by season (train ≤2022, test 2023–24).
2. **Labels per driver per event:** did the driver pit within the neutralization (yes/no); net position change over the next 3 laps vs a counterfactual estimated from drivers in similar positions who didn't pit; observed pit loss vs green pit loss at that circuit.
3. **Metrics:**
   - (a) pit-window "favourable" as a classifier → precision/recall/Brier against "pitting gained ≥1 position net", plus a reliability diagram;
   - (b) `gap_delta_seconds_range` → interval coverage and width against observed net time delta;
   - (c) "affected drivers" → recall against drivers who actually changed strategy;
   - (d) integrity gate → inject known faults (stale feed, duplicated provider, unit error) and measure detection precision/recall and false-hold rate.
4. **Baselines:** "always pit under VSC", "pit if tyre age > median stint", and team-actual decisions.
5. **Report** per-circuit and pooled results with bootstrap CIs, and publish the harness as a script that consumes the same runtime code (not a parallel harness).

---

## 6. Kafka / streaming audit (with teaching)

> **How to read this section.** Each item follows the pattern **What it is → Why it's OK (or not) → Alternative → Verdict.**

### 6.1 Inventory

| Item | Value | Where |
|---|---|---|
| Cluster | 3 KRaft brokers (combined broker+controller), cp-kafka 7.7.0 | `docker-compose.kafka.yml` |
| Replication | RF=3, `min.insync.replicas=2`, unclean election off | compose + `TopicSpec.configs()` (`kafka_io.py:64–74`) |
| Topics declared | **72** in `build_topic_catalogue` (+1 missing: `pulse.agent.integrity.findings.v1`) | `kafka_io.py:77–172`, `topics.py` |
| Topics actually used at runtime | 9 raw + 5 normalized (read and write) + 6 agent + 1 intelligence (write-only) + `calibre.dlq` | grep (Appendix A.7) |
| Topics never produced or consumed | All 40 `calibre.*` except `calibre.dlq`; `pulse.features.*`; `pulse.ops.*`; 3 of 4 intelligence topics | grep |
| Partitions | "driver tier" = 11; race-wide = 1; ops/DLQ = 3 | `kafka_io.py` |
| Keys | `"{session}:{driver}"` or `"{session}:{segment}"` or `"{session}"` (`topics.py:81–86`); **but the partition is set explicitly** via `DriverSlots`, and Flink sinks key by `event_id` | `kafka_client.py:180–181`, `normalizer_job.sql` |
| Retention/cleanup | `delete`, 7 days (30 for DLQ and verdict history); one `compact` topic (unused) | `kafka_io.py` |
| Producer | confluent-kafka, `acks=all`, `enable.idempotence=true`, `max.in.flight=5`, gzip, linger 5 ms | `kafka_io.py:345–358`, `kafka_client.py:231–235` |
| Consumer | 1 × aiokafka, group `pulse-backend-normalised-consumer-v2`, `auto_offset_reset=latest`, manual commit, `read_committed` | `main.py:272–277` |
| Serialization | JSON bytes, `schema_version` field in the envelope, **no schema registry** | `kafka_client.py:169–176` |
| Guarantees | **At-least-once + idempotent consumption by (topic, partition, offset)**. `TransactionalProcessor` and `CalibreConsumer` exist but are **unused** | `kafka_io.py:513–747` |
| DLQ | `calibre.dlq` with `x-src-*` headers; only on parse/validation failure | `main.py:336–340` |
| Flink | 9 raw sources → 5 upsert-kafka sinks, ROW_NUMBER dedup by `event_id`, state TTL 5 min, checkpoint 5 s, `earliest-offset` | `normalizer_job.sql` |

### 6.2 Design decisions, judged

**K1. Three brokers, RF=3, `min.insync.replicas=2`, unclean election off, `acks=all`.**
**What:** every partition has 3 copies, and a write succeeds only once at least 2 replicas have it. **Why OK:** this is the textbook durability setting. Losing one broker loses no acknowledged data and doesn't stop writes. The live tests T1–T10 confirm failover behaviour (37/37 non-Flink tests passed on my cluster). **Alternative:** a single broker with RF=1 for a demo; or a managed service (MSK/Confluent Cloud). **Verdict: OK for correctness, over-provisioned for scale.** Running 3 brokers on one laptop protects against nothing real (one host). It demonstrates the concept; say so explicitly.

**K2. Idempotent producer (`enable.idempotence`, `max.in.flight=5`).**
**What:** the broker de-duplicates producer retries using a producer ID plus sequence numbers, so a network retry can't write a message twice or reorder messages within a partition. **Why OK:** it's free safety and the correct default. **Verdict: OK.**

**K3. Awaiting each delivery before continuing (`await fut` per message).**
**What:** every publish waits for the broker's ack before the next event is processed. **Why not OK:** it turns a batching system into a request/response system. That is the root cause of 0.67× real time. **Alternative:** produce asynchronously (fire, then track futures), flush at a checkpoint boundary, and dispatch locally without waiting for Kafka. Or, cleaner, make Kafka the *only* path: produce, then consume in a separate consumer. **Verdict: Wrong (for a real-time claim).**

**K4. Partitioning: 11 "driver" partitions, explicit partition = `DriverSlots(arrival order) % 11`.**
**What:** Kafka only guarantees order *within one partition*. Pinning a driver to one partition keeps that driver's events in order. **Why it's not achieved:**
- (a) `DriverSlots` is never seeded (`kafka_io.py:288–292`), so the slot is "the n-th driver this process happened to see", which differs between producer processes, restarts and replays;
- (b) Flink writes `pulse.norm.*` with `upsert-kafka` keyed by `event_id`, so Kafka's default hash partitioner spreads one driver's events over all 11 partitions. Per-driver ordering is lost exactly where the agents consume.

**Is ordering even needed?** For lap→baseline updates, yes. Out-of-order laps corrupt rolling baselines. **Is 11 justified by throughput?** No. A race is about 20–100 msg/s, and one partition handles ~10⁴–10⁵ msg/s (the repo's own benchmark: 30–84k msg/s). "11" is "22 drivers ÷ 2", not a throughput number. **Hot partitions:** not an issue at this rate. **Alternative:** key by `session:driver` and let the default murmur2 partitioner do its job (deterministic, no slot table), and make Flink sinks key by the same driver key. Or use **1 partition per topic per session**, which gives total order for free at this scale. **Verdict: Wrong (as implemented); Questionable (as designed).**

**K5. Race-wide events (SC, VSC, flags, weather) on 1-partition topics, separate from driver topics.**
**What:** race control is totally ordered with itself, but there is **no ordering between "SC deployed" and a driver's lap events**, because they're different topics and partitions, read by one consumer in whatever order `getmany` returns. A lap that happened *after* SC deployment can be processed *before* it, and get classified as a green-flag pace outlier. **Alternative:** (a) a single session-ordered topic (`pulse.session.events`, key=session, 1 partition) for everything the agents reason about together; or (b) event-time processing with watermarks, buffering driver events until the race-control watermark has passed their timestamp; or (c) broadcast state (the Flink broadcast pattern) to join race-control state onto each driver stream. **Verdict: Wrong for correctness of consequence reasoning; acceptable only because everything currently runs in one process at low rate.**

**K6. Topic layering raw → norm → agent → intelligence.**
**What:** each stage writes to its own topics. **Why OK in principle:** raw is an immutable, replayable record of input, and downstream topics can be recomputed. **Problems:**
- (a) raw retention is **7 days**, so "replay from raw" only works for a week (replay actually comes from JSONL files, not Kafka);
- (b) agent and intelligence topics are **write-only**, since fusion is fed in-process, so they're an audit copy, not a dataflow stage;
- (c) `features.*` is declared and never produced.

**Alternative:** keep raw on `compact`+infinite retention (or tiered storage) keyed by `event_id` if Kafka is to be the system of record; delete unused layers. **Verdict: Questionable (sound idea, half-used).**

**K7. Event time vs processing time; watermarks; late data; duplicates.**
**What:** envelopes carry `event_time_utc`, `ingest_time_utc` and `replay_clock_ms` (`contracts.py:170–182`), and SIA uses logical knowledge time (`integrity/agent.py:313–336`). That is good. Flink declares `WATERMARK FOR kafka_ts` (broker time, not event time) but **uses no windows**, so the watermarks do nothing. Agents process in arrival order. Duplicates: Flink dedups by `event_id` for 5 minutes (state TTL), Python dedups for the whole run, and the consumer dedups by (topic, partition, offset). **Gap:** offset-based dedup doesn't catch a duplicate *event* re-produced at a new offset (e.g., Flink restarting with `earliest-offset` after its 5-minute TTL expires). **Alternative:** idempotency keyed by `event_id` at the consumer (the envelope already has it). **Verdict: Questionable.**

**K8. Consumer group, offset commits, crash/restart.**
**What:** one consumer, manual commit after processing (`main.py:341–342`), and a SQLite table of processed offsets. **Why partly OK:** commit-after-process gives at-least-once delivery, and the offset table prevents double-processing on redelivery. **Problems:**
- (a) `auto_offset_reset="latest"`: a new group skips everything produced before it started;
- (b) **agent state is in memory and not rebuilt** on restart (no snapshot, no replay from offset 0), so after a crash the agents resume mid-race with empty baselines;
- (c) handler failures are committed as processed (P-7);
- (d) the pause buffer can drop and commit past events (P-8).

**Alternative:** snapshot agent state with the committed offset (or rebuild from the session's raw topic on start, which is cheap at 72k events). **Verdict: Wrong for "fault-tolerant" claims.**

**K9. Schema evolution.**
**What:** JSON with `schema_version: int` and topic names suffixed `.v1`. **Why partly OK:** versioned names allow parallel v2 topics. **Missing:** no schema registry, no compatibility checks, and `result: dict[str, Any]` is effectively schemaless. **Alternative:** Avro/Protobuf/JSON-Schema in a registry with BACKWARD compatibility, or at least committed JSON Schemas tested in CI. **Verdict: Questionable.**

**K10. DLQ, monitoring, lag.**
**What:** a DLQ with source coordinates and error headers (`kafka_io.py:454–476`), which is good practice. `CalibreConsumer.lag()` exists but is unused at runtime, and Kafka-UI is in compose. **Gaps:** the DLQ only receives deserialization/validation failures; there are no lag or health metrics on `/api/health`; the consumer task's death isn't surfaced. **Verdict: Questionable.**

**K11. Topic bootstrap.**
**What:** `KafkaBroker.ensure_topics()` should create the catalogue on startup. **Bug:** `if not self._admin: return` is always true, because `bool(AdminClient)` is `False` (I verified: `len 0 bool False`). With broker auto-create off, a fresh cluster has **no topics**, and every publish fails until someone runs `python -m pulse.stream.kafka_io --ensure`. Even then `pulse.agent.integrity.findings.v1` is **not in the catalogue**, so it is never created, every integrity finding publish raises, and the bus doesn't dispatch locally after a failed publish (`bus.py:63–73`). **Verdict: Wrong (CRITICAL).** Fix: `if self._admin is None`, and add the topic to the catalogue (or derive the catalogue from `ALL_TOPICS`).

**K12. Is the architecture self-consistent (no side channel bypassing the log)?**
**No.** Findings and assessments flow to fusion and the UI through the **in-process bus**, not through Kafka. Kafka only carries raw→normalized→consumer. The seek/rebuild path is entirely local. So Kafka is **not** the system of record for conclusions. If you delete every `pulse.agent.*` topic, nothing changes in the product. **Verdict: Questionable.** Either make Kafka the backbone for findings (separate consumer per stage), or present it honestly as "ingest log + audit tap".

**K13. Flink.**
**What:** a streaming SQL job that only dedups and routes. **Why not OK:** it adds a JVM cluster, a missing JAR, a re-keying bug (K4) and mode-dependent routing (P-11) for work that is 30 lines of Python. **Alternative:** drop Flink, or give it real work: event-time join of race control onto driver streams (K5), or windowed pace features. **Verdict: Over-engineered as used.**

### 6.3 Is Kafka necessary here?

**At the current scale, no.** That's one race, about 20 cars, about 20 msg/s in these captures (72k events over 3,600 s), and maybe 100–150 msg/s with full car telemetry. A single process with an in-memory queue, plus an append-only file or SQLite log, handles that with room to spare. The repo's own MEMORY mode runs about 1,100 ev/s.

**Where Kafka genuinely pays off** (and how to say it in an interview):

1. **Durable, replayable input log** shared by several independent consumers: a live dashboard, an offline evaluator, an archiver, and SIA, each with its own consumer group and offsets. That's the real story to tell, and it requires K12 to be fixed.
2. **Decoupling ingestion from analysis** so a slow analyzer doesn't drop live frames.
3. **Multiple concurrent sessions or teams** (fan-in of 10+ live feeds, multi-tenant).
4. **Audit:** immutable, ordered input history with retention policy, which supports the SIA "what did we know when" story.

**Balanced verdict.** The design is **over-engineered in breadth** (72 topics, 3 brokers, Flink, transactional classes, unused consumers) and **under-engineered in depth** (keying, ordering, state rebuild, bootstrap, throughput). For a portfolio, **less, but correct** beats more but broken. Keep Kafka with about 8 topics, correct keying, a separate consumer per stage, state rebuild, and a lag metric. Drop Flink unless it does event-time work.

### 6.4 Kafka for beginners (as used in this codebase)

> 1. **Topic** = a named, append-only log (e.g., `pulse.raw.timing.laps.v1`). Producers append; consumers read. Nothing is deleted on read.
> 2. **Partition** = a topic is split into N ordered sub-logs. **Order is guaranteed only within a partition**, which is why "key by driver" matters for lap-by-lap models.
> 3. **Key → partition**: by default Kafka hashes the message key to pick the partition, so the same key always lands in the same partition. This repo overrides that with `DriverSlots`, and Flink then re-keys by `event_id` (K4).
> 4. **Offset** = a message's position in a partition. A consumer remembers ("commits") the offset it has processed; after a crash it resumes from there (`main.py:341`).
> 5. **Consumer group** = consumers sharing a `group.id` split the partitions between them; different groups each get every message. Here there's one group, so one reader.
> 6. **Replication (RF=3) and `min.insync.replicas=2`** = each partition is copied to 3 brokers, and a write with `acks=all` succeeds once 2 have it. One broker can die without losing data.
> 7. **Idempotent producer** = the broker discards duplicate retries from the same producer, so retries don't create duplicates (they still can't stop a consumer reprocessing after a crash).
> 8. **At-least-once vs exactly-once** = this runtime is at-least-once (it may re-read after a crash) plus a dedup table. Real exactly-once needs transactions that commit outputs and offsets together (`TransactionalProcessor`, which is unused here).
> 9. **Retention / cleanup** = `delete` drops old segments after `retention.ms` (7 days here). `compact` keeps the latest value per key forever. That determines whether "replay from Kafka" is possible later.
> 10. **DLQ** = a side topic (`calibre.dlq`) where unprocessable messages go, with headers saying where they came from, so one bad message doesn't block the stream.

---

## 7. Data sourcing and reliability

| Source | Used for | Real or synthetic | Licensing / terms | Risk |
|---|---|---|---|---|
| `captures/*/envelopes.jsonl` (10 sessions) | **All runtime replay** | **Synthetic or LAB-composed.** Manifests say `is_synthetic: true`, but envelopes claim `FIA_OFFICIAL_TIMING` / `OBSERVED`. Silverstone: 110–114 s integer laps (actual race laps were around 1:31–1:33, UNVERIFIED exact), 31 laps for a "52-lap" race, `season: 2024` for the 2023 race. "Suzuka 2026" has 2024 timestamps. | `licence_reference` values invented (`FIA-F1-DATA-ACQUISITION-V1`) | **Credibility risk in any demo** |
| `livetiming.formula1.com` SignalR | Live mode | Real | **Undocumented and unofficial.** Formula 1's terms restrict commercial and automated use of F1 data. UNVERIFIED whether all streams remain unauthenticated in 2026. The README itself tells operators to "assess ToS compliance". | Availability and legal |
| FastF1 cache (`data/fastf1_cache`, 44 MB SQLite) | Offline evaluation | Real (FastF1 wraps the same F1 live-timing archive plus Ergast/Jolpica) | FastF1 is MIT-licensed. The data belongs to F1/FOM; fine for research, not for redistribution. **The cache is committed to a public repo.** | Redistribution risk |
| OpenF1 cache (`data/openf1_cache`, 11 races) | Generalization evaluation | Real | OpenF1 is community-run; historical API is free, real-time access is sponsor-gated per their docs (UNVERIFIED current terms) | Redistribution risk |
| Jolpica (Ergast successor) | Metadata | Real | Open | Low |

**Is "real-time" true?** Only in the sense that a live mode exists. **It has not been demonstrated against a live race in this repo**: there is no recorded live run in `reports/` that I could find. UNVERIFIED.

**End-to-end latency, reasoned:** F1 live timing itself lags real events by about 1–3 s for timing streams. The repo's own Kafka+Flink e2e p50 is 27.8 s. My Kafka run fell behind real time. **MEMORY mode** would add milliseconds. **Honest claim today:** "near-real-time in single-process mode; Kafka mode currently not real-time."

---

## 8. Frontend audit

| Aspect | Finding | Sev/Conf |
|---|---|---|
| Exposes evidence, reasoning, uncertainty? | **Partly, and well in the integrity views.** The Decision Inspector resolves SIA atoms with `raw_event_ids`, values, origins and grades (`bridge.py:374–417` → `components/integrity/DecisionInspector.tsx`). Replay & Audit offers chain verification and as-of queries. **Poorly in the operator view.** The `EvidenceDrawer` lists opaque evidence IDs with no links, and its coverage matrix is **static "COMPLETE"** (`EvidenceDrawer.tsx:83–103`). Its "Certainty" card shows static text ("Strictly zero hallucinated probability"). | HIGH/H |
| Drill-down conclusion → raw observation | **Not connected end to end.** You can go SIA verdict → atom → raw event ID, but not assessment → findings → events → SIA verdict in one path. | MEDIUM/H |
| Fabricated fallback | `loadSnapshot()` returns the hard-coded `fallbackSnapshot` when offline, and **merges it per field** when partially online (`api.ts:78–90`). An operator can see fake assessments ("Pit window opens") next to live data with no indicator except `lastUpdated: 'live'`. Mock telemetry carries invented sources (`CAN_BUS/ECU`, `TYRE_RFID`) (`data.ts`). | **HIGH/H** |
| Misleading copy | "AI Tactical Intelligence Briefing" (no AI). Telemetry modal: "strictly never synthetic" on synthetic sessions (`DriverTelemetryModal.tsx:244`). | MEDIUM/H |
| Real-time mechanism | SSE (`/api/stream`, resume via `Last-Event-ID`) **plus** 1–5 s polling loops in several views (`App.tsx:151, 306`; `AgentsPipelineView.tsx:193`; `DriverTelemetryModal.tsx:36`). Redundant, and polling at 1 s per modal adds load. | LOW/H |
| State management | `useState` in a 660-line `App.tsx`; no store, no query cache. Acceptable for a prototype. | LOW/M |
| Error/empty/loading | Errors silently swallowed (`catch {}` throughout `api.ts`). An empty-state screenshot exists (`docs/screenshots/22_*`). | MEDIUM/H |
| Control auth | `postJson` never sends `X-PULSE-API-Key`, so with `PULSE_REQUIRE_CONTROL_AUTH=true` the UI's controls just fail (`api.ts:33–52`). | LOW/H |
| Accessibility | 76 `aria-*` attributes, labelled buttons, `role="dialog"`. No keyboard-trap handling observed, no automated a11y test. UNVERIFIED contrast. | LOW/M |
| Code quality | `tsc -b` clean, bundle 489 kB. **No tests, no ESLint**, and a 7,077-line `styles.css`. | MEDIUM/H |

**Changes that would make the differentiators demo-able:**

1. **A "Why?" panel per assessment.** Show the chain Assessment vN → supporting findings (agent, type, interpretation, status) → trigger events (raw payload) → SIA verdict for the same driver and lap (state, witnesses, origins, depth). Every node should be clickable.
2. **A provenance badge everywhere.** Use `SYNTHETIC / LAB / PUBLIC-LIVE` from the session regime, plus the evidence class, on every number. Never render `fallbackSnapshot` outside an explicit "demo mode" banner.
3. **Uncertainty visuals.** Show interval bars for `gap_delta_seconds_range` and calibration status as a chip (`PRIOR_UNMEASURED` in amber). Bind data coverage to backend `data_coverage`, not static text.
4. **Driver-consequence board for each SC/VSC:** a table of all 20 drivers with gap ahead/behind, tyre age, projected rejoin position, net saving ± uncertainty, and status. This is the "who is affected" answer made visible.
5. **A "What we knew at lap N" slider** driving the existing `/verdicts/{id}/as-of` endpoint. This is the bitemporal story in one interaction.

---

## 9. Security, robustness, ops, quality

| ID | Sev | Conf | Finding | Evidence |
|---|---|---|---|---|
| O-1 | MEDIUM | H | **No lockfile and open version ranges** (`fastapi>=0.115,<1.0`). A fresh install already breaks a test (FastAPI 0.165). | `requirements.txt`; test failure A.2 |
| O-2 | MEDIUM | H | **Generated state committed to git:** SQLite DB + WAL + SHM files (`data/*.sqlite*`, `main/backend/data/*`, `reports/.../logs/*.sqlite*`), the FastF1 HTTP cache (44 MB), a `.coverage` file locally, and ~520 MB of captures in a public repo. | `git ls-files` (A.7) |
| O-3 | MEDIUM | H | **Not reproducible from a clean clone:** the Flink connector JAR mounted by compose is not in git; the topic bootstrap is broken (K11); there's no single command that runs the whole stack. | compose L80–95; A.4 |
| O-4 | OK | H | **Secrets.** `.env` and `.env.*` are git-ignored (`!.env.example`); `git ls-files` shows no `.env`. The local `E:\Caliberv2\.env` exists (293 bytes); I did not open it. The API key is compared with `secrets.compare_digest` (`api/security.py:33`); startup refuses weak keys off-loopback (`config.py` `_WEAK_API_KEYS`). Git history was only partially fetched (400 commits deep; the repo has 47), so the history secret scan is UNVERIFIED. | `.gitignore`, `security.py` |
| O-5 | LOW | H | **GET endpoints are unauthenticated**, including the full integrity ledger and SSE. Acceptable for loopback; document it. SSE capped at 64 listeners with bounded queues (OK). | `router.py`, `store.py:434–488` |
| O-6 | LOW | H | **64 blind `except Exception`** (ruff BLE001), many swallowing errors silently. | A.3 |
| O-7 | MEDIUM | H | **Dead code and abandoned experiments:** `calibre_core/agents/*` (unused), `GroqRaceAnalyst` (unused), `TransactionalProcessor`/`CalibreConsumer`/`UnifiedKafkaBroker` (unused), `pulse/testing/orchestrator.py` (1,306 lines, 12% covered), 40 unused topics, `legacy/` (36 files), `redundant/` (9 files plus duplicate assets), and the same PDF committed twice. | grep A.7 |
| O-8 | LOW | H | **Observability:** logs only. No metrics endpoint (consumer lag, agent latency histograms, DLQ rate). `get_metrics()` exists per agent and could be exported. | — |
| O-9 | MEDIUM | M | **Docs vs code.** `docs/01` and `docs/17` are accurate and self-critical. They already list the unused Groq client, unused EOS, the Flink limitations and synthetic captures. The **README overclaims** ("5 domain specialist agents", "real-time streaming", "Never Fabricate … Synthetic Telemetry", an "Exactly-once" heading in `kafka_io.py:9`). There are about 60 documents with overlapping content; an examiner can't tell which is authoritative. | README L36–55; `kafka_io.py:1–13` |
| O-10 | INFO | H | **Authorship.** All 47 commits are by `Chirag H` / `ChiragHariprasad`, and the repo is public under that account. If you present it as your portfolio work, be ready to state your role precisely. (This also matters for inventorship, §11.) | `git log` A.8 |

---

## 10. Viability and job/review readiness

| Question | Verdict | Why |
|---|---|---|
| (1) Technically sound? | **Partly.** The kernel is sound; the application layer is not. | §4.1 vs §4.2 and §6 |
| (2) Delivers the stated vision? | **No, not yet.** It delivers "What is happening" and a strong "How much to trust" engine. It does not deliver "Who is affected", "What next", driver-specific consequences or real-time. | §3.3 |
| (3) Research contribution? | **Plausible, if narrowed** to "decision-scoped evidence contracts with lineage-aware independence and bitemporal finality for streaming decision support", evaluated with fault injection (detection precision/recall), not with F1 pace MAE. | §5.8, §11 |
| (4) Product/prototype? | **Prototype yes, product no.** No real data licence, unofficial live source, single-process state. | §7, §9 |
| (5a) Amazon portfolio (SDE II/III bar)? | **Not as-is; strong after P0.** Amazon interviewers probe *ownership, correctness under failure, and "dive deep"*. Today, three questions sink it: "show me a pit-window assessment from a real VSC", "why is synthetic data labelled OBSERVED?", and "what happens to agent state when the consumer restarts?". After the P0 fixes, it becomes a good "I built a provenance-aware streaming system and found and fixed X" story. | — |
| (5b) Phase-II academic review? | **Pass with major revisions likely.** Reviewers will credit SIA and the honest docs. They'll flag synthetic-only evaluation of the main thesis and the missing ground-truth evaluation of consequences. | — |

**Top risks that would embarrass you in a review or demo:**

1. Someone opens a capture and sees `"provider": "FIA_OFFICIAL_TIMING"` and `"interpretation": "OBSERVED"` on synthetic laps.
2. The live demo never shows a pit-window assessment after a VSC (P-1).
3. Kafka mode on a fresh machine: no topics, integrity findings fail (K11).
4. The UI shows "COMPLETE" coverage and "AI briefing" while the backend says PARTIAL and no AI.
5. The UI keeps showing mock drivers when the backend is down.
6. "Multi-agent" questioned: no LLM, no autonomy.
7. Asked "why Kafka for 20 msg/s?", and the answer is only "scalability".
8. Asked "who wrote this?", and the git history shows a different author.
9. Asked "is the 94% coverage what the product ships?", and it isn't (harness-only).
10. Real-time claimed, while the repo's own benchmark shows a 28 s p50.

---

## 11. Patent assessment

> **I am not a lawyer, and this is not legal advice.** This is technical groundwork for a **registered patent agent/attorney** (an Indian patent agent if filing at IPO India), who must review it before any filing. The prior-art sweep is a first pass from web search. For several references I read only titles and abstracts, as marked. A professional search (Derwent/Orbit, IPO InPASS, Espacenet full-text, Google Patents CPC G06F16/23, G06F21/64, G06Q10, A63B71/06) is required.

### 11.1 Candidate inventive concepts actually in the code

| # | Concept | Implemented? | Where |
|---|---|---|---|
| P1 | **Decision-scoped evidence contracts.** Each decision instance (scope: session/driver/lap/sector) declares roles, admissible origins, time class, freshness, slot deadline + allowed lateness, agreement tolerance, and a combination formula. It is evaluated into a 4-state lattice timeline with witnesses, maturity and finality. | **Yes** | `sia_core/contract.py`, `evaluator.py`, `pulse/integrity/contracts.py` |
| P2 | **Lineage-closure source independence.** Declared upstream DAG → transitive closure → maximum pairwise-disjoint set → corroboration depth and common-cause exposure, used to gate the verdict. | **Yes** (kernel) | `model.py:89–126`, `bridge.py:426–448` |
| P3 | **Hash-chained, bitemporal verdict revisions with post-finality quarantine.** Monotonic knowledge time, revision only on content change, quarantine of late evidence after finality. | **Yes** | `verdict.py`, `engine.py`, `ledger.py` |
| P4 | **Evidence-class separation enforced in the pipeline** (observed/derived/inferred). | **No.** Labels exist but aren't enforced; synthetic data is labelled OBSERVED. | `contracts.py` |
| P5 | **Uncertainty-aware driver-specific consequence fusion.** | **No.** The pit-window path is dead (P-1), targets are hard-coded, and fusion is a rule list. | `fusion.py` |
| P6 | **Deterministic replay rebuild under logical knowledge time** (seek with keyframes, no transport side effects). | **Yes** | `replay/controller.py`, `bus.py:49–61` |
| P7 | **Integrity-gated advisory status.** An analytic recommendation can't be CONFIRMED unless a HEALTHY+final integrity verdict or independent corroboration exists. | **Yes** (with bugs) | `fusion.py:226–260` |

### 11.2 Problem → solution → effect, prior art, and verdict

**P1. Decision-scoped evidence contracts**
- *Technical problem:* in streaming systems, data-quality checks are global per stream, so one stale feed poisons unrelated decisions, and "no data yet" is indistinguishable from "data bad".
- *Technical solution:* scope-local contracts with slot deadlines and allowed lateness, evaluated into valid-time timelines with explicit `UNKNOWN` before the deadline and `DEGRADED` after, plus named witnesses.
- *Technical effect:* deterministic, scope-isolated, explainable admission decisions; less false alarming; reproducible verdicts.
- *Closest prior art:*
  - [US 11,816,079 "Decision implementation with integrated data quality monitoring"](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/11816079) (title/abstract level)
  - [US 12,423,281 "System and method for determining data quality during data processing"](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12423281) (title level)
  - [US 11,017,467 "Measuring data quality over time"](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/11017467) (title level)
  - [Stream DaQ: stream-first data quality monitoring (arXiv 2506.06147)](https://arxiv.org/html/2506.06147v1)
  - "Data contracts" practice generally
  - Flink/Beam watermark plus allowed-lateness semantics, which are standard (Akidau et al., *The Dataflow Model*, VLDB 2015)
- *Differences:* the combination of per-decision scope, lattice timeline, slot deadlines tied to *valid time*, and finality appears less common. UNVERIFIED against full claims.
- **Verdict: MODERATE (weak-moderate).** Novelty is plausible in the specific combination. Non-obviousness is the hurdle, because watermarks + rules + data contracts are known. Enablement is good (code exists). **Strengthen** by claiming the *system effect*: e.g., a measured reduction in false-hold or false-healthy rate, and bounded memory or latency per decision under late data, demonstrated with a fault-injection benchmark.

**P2. Lineage-closure independence scoring**
- *Problem:* redundant feeds that share an upstream (F1 FOM timing → OpenF1, FastF1, TracingInsights) look like independent corroboration.
- *Solution:* a declared provenance DAG, closure, maximum independent subset, and corroboration depth gating the verdict.
- *Effect:* prevents false confidence from correlated inputs.
- *Closest prior art:*
  - [US 8,190,546 "Dependency between sources in truth discovery"](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/8190546) and [Dong, Berti-Equille & Srivastava, arXiv 0909.1776](https://arxiv.org/pdf/0909.1776), which *infer* source dependence statistically
  - W3C PROV lineage models
  - Common-cause failure analysis in safety engineering (fault trees, IEC 61508 β-factor), well known
  - [Common-mode failure in scientific data pipelines (arXiv 2609.37603)](https://arxiv.org/pdf/2609.37603) (abstract level)
- *Differences:* CALIBRE uses *declared* lineage closure, a deterministic maximum-disjoint set and contract-level `min_source_depth`, rather than statistical inference.
- **Verdict: MODERATE-WEAK.** The deterministic declared-lineage variant is close to an obvious application of graph reachability to known CCF concepts. **Strengthen** with automatic lineage discovery (e.g., detecting a shared upstream from timing jitter or co-failure) combined with declared closure, and show measured detection of injected correlated faults.

**P3. Hash-chained bitemporal verdict revisions with finality quarantine**
- *Prior art:*
  - Schneier & Kelsey, "Secure audit logs" (1998/99)
  - [Crosby & Wallach, tamper-evident logging (USENIX Security 2009)](https://www.usenix.org/conference/usenixsecurity09/technical-sessions/presentation/efficient-data-structures-tamper-evident)
  - [Snodgrass TSQL2 / SQL:2011 bitemporal tables](https://www.wikipedia.org/wiki/TSQL2)
  - [US 9,015,107 temporal relational DBMS](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/9015107)
  - Datomic/XTDB bitemporal stores
  - Recent agent-audit work: [IETF draft agent audit trail](https://www.ietf.org/archive/id/draft-sharif-agent-audit-trail-05.txt), [Quipu bitemporal KG (arXiv 2608.16813)](https://arxiv.org/pdf/2608.16813)
- **Verdict: WEAK / likely NOT PATENTABLE as a standalone.** It could at most be a dependent claim under P1. Better protected by **publication** (defensive) and **copyright**.

**P4 & P5. NOT PATENTABLE-AS-IS.** They are not implemented as described. Enablement fails, and a claim drafted from the description would be unsupported. P5 also has heavy prior art in motorsport strategy: [Heilmeier et al., "Virtual Strategy Engineer", Applied Sciences 2020](https://www.doi.org/10.3390/APP10217805); [TUM race simulation](https://mediatum.ub.tum.de/doc/1647512/1647512.pdf); team-internal tools ([Deloitte/F1 case](https://www.deloitte.com/uk/en/about/story/impact/back-to-back-formula-1-constructors-championships-are-won-with-split-second-decisions.html)); [Frontiers in AI 2025 F1 strategy](https://www.frontiersin.org/articles/10.3389/frai.2025.1673148). **Reframe or implement first.**

**P6. Deterministic replay rebuild** is event sourcing, plus snapshotting, plus a logical clock. These are standard patterns. **WEAK.**

**P7. Integrity-gated advisory status** is likely seen as a business rule or presentation of information. **WEAK.** It could be a dependent claim of P1 ("controlling a downstream actuator or output channel based on verdict state").

### 11.3 Jurisdiction and eligibility

- **India, Section 3(k)** excludes "a mathematical or business method or a computer programme per se or algorithms". The [CRI Guidelines 2025](https://www.ipindia.gov.in/writereaddata/images/pdf/CRI/1.%20GUIDELINES%20FOR%20EXAMINATION%20OF%20COMPUTER%20RELATED%20INVENTIONS%20(CRIs)%20-%202025.pdf) look for a **technical effect / technical contribution** beyond the program itself. Frame P1/P2 as an improvement to *the functioning of a distributed stream-processing system*: bounded-memory scoped evaluation, deterministic recovery, reduced false propagation of corrupted data, and fault isolation across partitions. Don't frame them as "assessing race strategy".
- **US (35 U.S.C. §101 / *Alice*):** abstract-idea risk is high for "evaluating data quality and producing a verdict". Eligibility improves if the claims recite a *specific improvement to computer functionality* (*Enfish*, *McRO*-style). Claim concrete data structures (content-addressed atoms, indexed per-scope ledgers, chain verification) and measurable effects (latency or memory bounds, deterministic replay equivalence).
- **EPO (Art. 52 / COMVIK):** only features contributing to a *technical* effect count toward inventive step. The F1 or business framing contributes nothing. A "technical purpose": data-integrity assurance in a distributed system, or controlling a technical process (e.g., sensor fusion in vehicles or industrial telemetry).
- **Best framing overall:** **"A data-processing system for scope-isolated, lineage-aware admission of streaming evidence with bitemporal finality"**, domain-agnostic. F1 becomes one embodiment. The repo already has `test_sia_domain_independence.py`, which supports that.

### 11.4 Disclosure risk: check this before doing anything else

- **The repo is public.** I cloned `https://github.com/ChiragHariprasad/caliberv2` anonymously on 2026-12-01. The first commit is dated 2026-11-05. *When it became public* is UNVERIFIED (check GitHub's repo settings or event history). A public portfolio and your IEEE Access paper are further disclosures. Their content and dates are UNVERIFIED by me: check whether the paper describes SIA-like contracts, lineage independence or hash-chained verdicts.
- **Europe (EPC Art. 54):** absolute novelty. Your own prior publication destroys novelty. The grace period (Art. 55) covers only evident abuse and certain official exhibitions. **If disclosed, EP is very likely lost.**
- **US (35 U.S.C. §102(b)(1)(A)):** a **1-year grace period** for the inventor's own disclosure. You must file within 12 months of the *earliest* public disclosure, and the grace is less protective against intervening third-party disclosures.
- **India (Patents Act ss. 29–31):** grace is **narrow**. Section 31 covers specific cases (e.g., display at a notified exhibition, or a paper *read before a learned society*, with filing within 12 months), not general publication on GitHub or in a journal. **A public GitHub repo or journal article likely destroys novelty in India.** Confirm with an Indian patent agent.
- **Inventorship and ownership:** all commits are under the Chirag H account. Determine (a) who conceived each claimed element (inventorship is about conception, not commits); (b) whether a university, employer or sponsor owns the IP (institutional IPR policy, funded project?); (c) whether co-authors of the IEEE paper are co-inventors.
- **Before filing, check:** the dates of the first public push and of the paper's online-first publication; the content overlap between the paper/repo and the intended claims; the institution's IPR policy; and whether any element was presented at a conference (possible Sec. 31(c) route in India).

### 11.5 Recommendations

- **Probably better protected by publication** (defensive, priority of ideas, academic credit): P3, P6, P7, and the F1 application as a whole.
- **Copyright:** the code (automatic). Choose a licence deliberately. The repo currently has **no LICENSE file** I could find, so the default is "all rights reserved", which is confusing for a public portfolio.
- **Trade secret:** not viable for anything already public. It is viable for future calibrated parameters or datasets if kept private.
- **If you still want to file (P1+P2 combined):**
  1. Implement automatic lineage inference + declared closure, plus scope-isolated evaluation, in a domain-agnostic package.
  2. Produce a fault-injection benchmark with measurable technical effect (false-healthy rate, isolation, memory/latency bounds).
  3. File in the US within any remaining grace window. Get an Indian agent's opinion on Sec. 31 before assuming India is possible.
- **Have a registered patent attorney/agent review before filing.**

---

## 12. Prioritised change list (Phase 6)

Effort S ≤ 1 day, M ≤ 1 week, L > 1 week. **No changes have been implemented.**

| ID | Title | Area | Problem (evidence) | Proposed change | Why it matters | Effort | Risk | Pri | Depends | Patent? |
|---|---|---|---|---|---|---|---|---|---|---|
| CH-01 | Make provenance labels honest at the source | Data/Core | Synthetic captures carry `OBSERVED` and `FIA_OFFICIAL_TIMING` (#1) | Regenerate captures (or rewrite at load) with `interpretation` reflecting regime (e.g. `SIMULATED`/`DERIVED`), real `provider`, a correct `season`. Add a validator: a regime of SYNTHETIC or LAB must never emit `OBSERVED`. | Removes the #1 credibility risk; makes C13 true | S | Low | **P0** | — | Yes, P4 |
| CH-02 | Fix pit-window suppression and assessment versioning | Agents | `fusion.py:355` gating; ID collision (#2) | Version all assessments by `existing.version+1`; give each a type (`PACE`, `PIT_WINDOW`) or keep separate per-type chains; never hard-code `-v2`. Add a full-race golden test: VSC ⇒ ≥1 PIT_WINDOW assessment. | Makes the flagship feature actually work | S | Low | **P0** | — | Yes, P5 |
| CH-03 | Stop mutating published assessments | Agents/Core | `fusion.py:327–338` | Make `Assessment` frozen (`model_config frozen=True`); emit a new revision instead of editing. | Integrity of the revision chain | S | Low | **P0** | CH-02 | Yes, P3 |
| CH-04 | Fix Kafka topic bootstrap | Kafka | `kafka_client.py:144` falsy `AdminClient`; integrity topic missing from catalogue (#3) | `if self._admin is None`; derive the catalogue from `ALL_TOPICS`; fail startup if required topics are missing. Add a test on an empty cluster. | Kafka mode works from a clean clone; integrity gate connected | S | Low | **P0** | — | No |
| CH-05 | Attribute SIA verdicts to their own scope | Core/Agents | `integrity/agent.py:560` (#4) | Build `subject` from the assessment's `scope` (`driver_id`, `lap_number`), not the trigger event. Add a test with two drivers. | Correct trust answers per driver | S | Low | **P0** | — | Yes, P1/P7 |
| CH-06 | Remove fabricated UI data and static certainty | Frontend | `api.ts:78–90`, `EvidenceDrawer.tsx:83–103`, misleading copy | Delete per-field fallback merging; show explicit "Backend offline" / "Demo data" states; bind coverage to `data_coverage`; remove "AI" and "never synthetic" copy. | Uncertainty-honesty visible in the demo | S | Low | **P0** | — | No |
| CH-07 | Rename "agents" honestly or make them agents | Agents/Docs | §5.2 | Either rename to "specialist analyzers / stream operators" across README and UI, or add a real LLM-assisted explanation agent that is strictly grounded (it cites finding IDs and is validated). Recommend renaming. | Avoids an over-claim challenge | S | Low | **P0** | — | No |
| CH-08 | Make "who is affected" computed | Agents | `tyre_strategy.py:320–326`; `event_control.py:143` | On SC/VSC, evaluate **all running drivers**: gap ahead/behind, tyre age, compound, stint plan, pit-lane loss per circuit, projected rejoin position. Ignore payload `affected_drivers` except as a comparison label. | Delivers C2/C8 | M | Med | **P1** | CH-02 | Yes, P5 |
| CH-09 | Circuit-specific pit-loss priors + in-race calibration that actually fires | Agents/Data | Identical 10.5/13.0 s across drivers; pit flags absent so calibration never triggers | Per-circuit green and VSC/SC loss tables from FastF1 history; derive pit-in/out from `PIT_ENTRY`/`PIT_EXIT` events, not lap payload flags. | Driver-specific numbers | M | Low | **P1** | CH-08 | Yes, P5 |
| CH-10 | Merge duplicate estimators and fix correlated corroboration | Agents | Same models in agents 03 and 04; `fusion.py:218–224` | One `PaceTyreModel` shared by both; fusion counts independence by **model lineage** (reuse SIA `OriginRegistry` for agents). | Honest corroboration; fewer LOC | M | Med | **P1** | — | Yes, P2 |
| CH-11 | Correct Kafka keying and ordering | Kafka | §6.2 K4/K5 | Key = `session:driver`, default partitioner (delete `DriverSlots`); Flink sinks keyed by the same key; either a single session-ordered topic for agent inputs or an event-time join of race control (watermarks). | Ordering guarantees become real | M | Med | **P1** | CH-04 | No |
| CH-12 | Remove per-message ack waits from the hot path | Kafka | `kafka_client.py:197–224`; 0.67× real time | Async produce with a bounded in-flight window and flush on checkpoints; local dispatch not blocked by the broker ack. Measure the p50/p95 e2e latency again. | Real-time claim becomes defensible | M | Med | **P1** | CH-04 | No |
| CH-13 | Rebuildable agent state | Kafka/Core | §6.2 K8 | On startup, replay the session's raw/normalized topic from offset 0 (cheap: 72k events) or snapshot agent state with committed offsets. Use `earliest` for a fresh group. | Crash recovery claim becomes true | M | Med | **P1** | CH-11 | Yes, P6 |
| CH-14 | Proper DLQ and retry semantics | Kafka | `main.py:125–171, 333–335` | Let handler exceptions propagate to the consumer loop; retry N times, then DLQ, then commit. Remove the `bench-`/`diag-` filters from production code. Fix the pause-buffer loss. | No silent data loss | S | Low | **P1** | — | No |
| CH-15 | Event-ID idempotency at the consumer | Kafka | §6.2 K7 | Dedup by `event_id` (bounded LRU or TTL plus SQLite) instead of / in addition to offsets. | Correct under Flink restarts | S | Low | P2 | — | No |
| CH-16 | Ground-truth evaluation of consequences | Tests/Data | §5.8 | Implement the evaluation design (SC/VSC windows 2019–24, Brier/precision/recall/coverage) **against runtime code**. | Turns the project into research with evidence | L | Med | **P1** | CH-02, 08, 09 | Yes (enablement and effect) |
| CH-17 | Ship the evaluated interval method | Agents | Harness-only conformal intervals | Move the evaluated interval logic into `RollingCleanAirPaceEstimator`, or report the runtime's 90.4% honestly. | Claim C21 becomes true | S | Low | P2 | — | No |
| CH-18 | Fault-injection benchmark for SIA | Tests/Patent | §11 | Inject stale, duplicated-origin, unit-error and late-after-final faults; report detection precision/recall, false-hold rate, latency/memory. | Patent "technical effect" plus research result | M | Low | **P1** | CH-05 | **Yes, P1/P2** |
| CH-19 | Fix pace sign, silent defaults, hard-coded coverage | Agents | P-4, P-5, P-6 | Signed deltas; `None` plus `UNKNOWN` instead of default values; compute coverage from what arrived. | Uncertainty honesty | S | Low | **P1** | — | Yes, P4 |
| CH-20 | Typed per-finding schemas | Core | `result: dict[str, Any]` | A Pydantic model per `finding_type`; fusion reads typed fields. | Contract safety | M | Low | P2 | — | No |
| CH-21 | Assessment → evidence → SIA drill-down UI | Frontend | §8 | The "Why?" panel, SC/VSC driver-consequence board, provenance badges and as-of slider. | Makes differentiators demo-able | M | Low | **P1** | CH-02, 05, 06 | No |
| CH-22 | Frontend tests and lint | Frontend | No tests, no ESLint | Vitest + React Testing Library for the snapshot reducer and drawers; ESLint; one Playwright smoke in CI. | Quality signal for reviewers | M | Low | P2 | — | No |
| CH-23 | Pin dependencies and add CI | Ops | O-1; failing test | `uv`/`pip-tools` lockfile; `package-lock` already present; GitHub Actions: pytest + Kafka service container + tsc. | Reproducibility | S | Low | **P1** | — | No |
| CH-24 | One-command run | Ops | O-3 | `make demo` / compose profile: Kafka (1 broker) + backend + frontend; `make full` for 3 brokers. Vendor or download the Flink JAR, or drop Flink. | Reviewer can run it in 5 minutes | S | Low | **P1** | CH-04 | No |
| CH-25 | Repo hygiene | Ops/Docs | O-2, O-7 | Remove committed SQLite/WAL/caches and duplicate PDFs; move captures to a release asset or Git LFS; delete `legacy/`, `redundant/`, unused classes and topics; add a LICENSE. | Professionalism; repo size | S | Low | **P1** | — | No |
| CH-26 | README truthfulness pass | Docs | O-9 | Make README match `docs/01`: "near-real-time (single process)", "rule-based specialist analyzers", "synthetic/lab captures", "at-least-once + idempotent". Write the missing `docs/PROJECT_DESCRIPTION.md` with the five operator questions. | Credibility | S | Low | **P0** | CH-01, 07 | No |
| CH-27 | Lag/health metrics | Ops | O-8 | `/metrics` (Prometheus): consumer lag, per-agent latency, DLQ count, SIA state counts. | Operability story | S | Low | P2 | — | No |
| CH-28 | Unify the two agent architectures | Core | `calibre_core/agents` unused | Either wire calibre_core archetypes in as the atom producers for SIA, or delete them. | Removes confusion | M | Low | P2 | — | Maybe (P1 enablement) |
| CH-29 | Sign or anchor the verdict chain | Core | S-1 | Ed25519-sign each record or periodically publish a Merkle root (e.g., to a transparency log or git tag). | Tamper-*resistant*, not just evident | S | Low | P3 | — | Weak (P3) |
| CH-30 | Contract fit for position decisions | Core | S-3, S-4 | Coarsen `driver_position` decisions (per lap, not per sample) and tune deadlines; add a second independent origin where possible (e.g., FastF1 + OpenF1 with declared shared upstream). | SIA outputs become informative | M | Med | P2 | CH-18 | Yes, P1/P2 |
| CH-31 | Settle authorship, IP ownership and disclosure dates | Patent-readiness | O-10, §11.4 | Written agreement on inventorship/ownership; collect first-public dates; attorney consult. | Prerequisite for any filing or portfolio claim | S | — | **P0** | — | Yes (all) |

### Do first (top 10, in order)

1. **CH-31** Settle authorship, ownership and disclosure dates (it gates the patent question and how you present the project).
2. **CH-01** Honest provenance labels.
3. **CH-02** + **CH-03** Fix pit-window versioning and assessment immutability (one PR, with a golden full-race test).
4. **CH-05** Attribute SIA verdicts to their own driver/lap.
5. **CH-04** Fix Kafka topic bootstrap.
6. **CH-06** Remove fabricated UI fallback and static certainty.
7. **CH-07** + **CH-26** Rename "agents" and run the README truthfulness pass; write `PROJECT_DESCRIPTION.md`.
8. **CH-23** + **CH-24** Lockfile, CI, one-command demo.
9. **CH-08** + **CH-09** Compute "who is affected" and circuit-specific pit loss.
10. **CH-18** → **CH-16** SIA fault-injection benchmark, then the consequence ground-truth evaluation.

### Do NOT do / delete / simplify

- **Don't add an LLM "agent" to look more agentic.** If you add one, it must only paraphrase grounded findings with cited IDs, and be evaluated.
- **Delete** the 40 unused `calibre.*` topics, `pulse.features.*`, `pulse.ops.*`, unused intelligence topics, `TransactionalProcessor`, `CalibreConsumer`, `UnifiedKafkaBroker`, `GroqRaceAnalyst`, `legacy/`, `redundant/`, and duplicate PDFs and screenshots.
- **Drop Flink** unless it does event-time joins or windowing. As a dedup router it adds a JVM, a missing JAR and a keying bug.
- **Drop the 3-broker default for the demo** (keep it as a "resilience profile"). One broker is enough to show the design; three on one laptop proves nothing.
- **Don't claim exactly-once.** Claim "at-least-once with idempotent consumption" (or implement EOS with transactions properly).
- **Don't present the 76 s constant baseline** ("legacy_76s_mae") as a comparator. It's a strawman; use previous-lap and rolling median only.
- **Stop generating more audit/phase report documents.** Consolidate into README + `docs/01–05` + this audit.

### Open questions for you

1. **Role and ownership:** what exactly did you build versus Chirag H, and who owns the IP (you, Chirag, the institution)? This shapes both the portfolio narrative and any filing.
2. **Target story:** is the portfolio headline "F1 race intelligence" or "provenance-aware streaming integrity (with F1 as the demo)"? I recommend the latter.
3. **Data:** are you willing to switch the demo to **real** FastF1/OpenF1 races (labelled PUBLIC, non-redistributed, fetched at setup) instead of synthetic captures?
4. **Kafka scope:** keep Kafka as the backbone (and fix K3/K4/K5/K8/K12), or demote it to "ingest log + audit tap" with an honest note? Either is defensible; half-way is not.
5. **"Agents":** rename them, or invest in a genuinely agentic component (with evaluation)?
6. **Patent:** do you want to pursue it given the public disclosure? If yes, what are the dates of the first GitHub publicity and the IEEE Access online-first? Should I prepare a claim-mapping memo for an attorney?
7. **Review deadline:** when is the Phase-II review, so the P0/P1 ordering fits the time available?

---

## 13. Appendix

### A.1 Environment

Cloud container, Python 3.13.18 (the repo targets 3.12), Node 22.23, Docker 29.9 (daemon started by me). The clone is at `/home/user/chiraghariprasad/caliberv2` (shallow, `main@220f98e`). Equivalence with `E:\Caliberv2` was checked by comparing sizes of all 222 non-ignored files under `main/` (0 differences) and reading `E:\Caliberv2\.git\refs\heads\main` = `220f98e…`.

### A.2 Commands and outputs (abridged)

```text
$ pip install -r main/backend/requirements.txt ruff mypy hypothesis pytest-cov
  → fastapi 0.165.0, pydantic 2.14.4, aiokafka 0.15.0, confluent-kafka 2.16.2, pytest 8.4.2

$ pytest -q --cov=main/backend/pulse --cov=main/calibre_core --cov=main/sia_core_v3/sia_core
  1 failed, 454 passed, 19 skipped in 95.47s ; TOTAL 11728 stmts, 3345 miss, 71%
  FAILED main/backend/tests/test_phase10_audit_regressions.py::test_api_routes_deduplicated_and_validation_enforced
    assert len(replay_status_routes) == 1  →  0 == 1
  (diagnosis) app.routes types: ['Route','Route','Route','Route','_IncludedRouter','_IncludedRouter','APIRoute']

$ docker compose -f docker-compose.kafka.yml up -d kafka-1 kafka-2 kafka-3   → 3 × healthy
$ pytest test_kafka_integration_t1_t10.py test_fault_injection.py test_phase4_reliability.py \
         test_phase_h_verification.py test_phase3_contracts_and_integration.py
  37 passed, 6 skipped (all 6: "Flink cluster is offline")
```

### A.3 Static analysis

```text
$ ruff check main/backend/pulse main/calibre_core main/sia_core_v3/sia_core --statistics
  Found 486 errors: 187 UP006, 64 BLE001 (blind except), 59 UP045, 51 UP035, 32 I001, 29 UP017, 11 G201 ...
$ mypy pulse --ignore-missing-imports   → Found 26 errors in 1 file (live_timing.py, websockets connect kwargs)
$ (frontend) npm ci && npx tsc -b && npx vite build  → tsc exit 0; dist/assets/index-*.js 488.72 kB (gzip 134.66 kB)
```

### A.4 Kafka-mode measurement (scratch harness `kafka_lag.py`; Python normalizer, no Flink)

```text
1x requested, Silverstone: t=35s produced 445 / processed 445 … t=90s produced 1183 / processed 1183
   event-time advanced 24.0s→60.9s in 55s wall  ⇒ 0.67× real time ; first ~30s: consumer join, nothing processed
   116 × "Failed to publish to Kafka topic pulse.agent.integrity.findings.v1" (UNKNOWN_TOPIC_OR_PART)
5x requested: 60s wall → 1931 events, event-time 98.3s  ⇒ ~1.6× achieved ; consumer kept pace with producer
Root cause check:  AdminClient → len 0, bool False   (kafka_client.py:144 `if not self._admin: return`)
Catalogue check:   [t for t in ALL_TOPICS if t not in catalogue] → ['pulse.agent.integrity.findings.v1']
```

### A.5 Full-race headless replay (scratch harness `run_pipeline.py`; MEMORY mode, seek to end, WAL disabled)

```text
events 72642, wall 64.2s (1132 ev/s); repeat runs 1159, 1214 ev/s
agents: 01 in=14 out=17 | 02 in=22 out=11 | 03 in=72560 out=213 | 04 in=72034 out=8 | 05 in=8474 out=213 | 06 in=72642 out=8225 ; failures 0
findings: INTEGRITY_ASSESSMENT 8225, PACE_DEVIATION 213, RACE_EVENT_LIFECYCLE 10, PIT_WINDOW_OPPORTUNITY 8,
          WEATHER_STATE 7, DRIVER_EVENT_EXPOSURE 4, TRACK_CONDITION_STATE 3, ...
assessments 213: trigger PACE_DEVIATION 213 (PIT_WINDOW 0) ; status SUPERSEDED 124, REJECTED 78, PROVISIONAL 11 (CONFIRMED 0)
recommendations: HOLD_VERIFY_INTEGRITY 135, REJECTED_INTEGRITY_BREACH 78
conflicts: SIA_EVIDENCE_NOT_FINALIZED 213, INSUFFICIENT_SAMPLE_SIZE 52, SIA_INTEGRITY_DEGRADED 78, PACE_BASELINE_INITIALIZING 6
PIT_WINDOW findings: drivers [16,4,1,44] saving 10.5±3.01 PRIOR_UNMEASURED ; [1,4,44,81] saving 13.0±3.01 PRIOR_UNMEASURED
SIA: decisions 1221 (driver_position 620 HEALTHY, lap_time 600 DEGRADED via COMMON_CAUSE_EXPOSURE S:LAB_ARCHIVE, weather 1)
     chains OK 1221/1221 ; ledger atoms 5316, facts 601, rejections 0 ; POST_FINALITY_QUARANTINED 1999
```

### A.6 Determinism

```text
run1 semantic_digest 0373a7cd55c9d65c | run2 0373a7cd55c9d65c   (assessment content minus run/finding IDs)
run1 sia_digest      5dae26a03ef9107b | run2 5dae26a03ef9107b   (decision_id, verdict_hash pairs)
run1 id_digest       0353526ae0ed427d | run2 20027f195efbb55b   (assessment/finding ID lists; uuid4)
```

### A.7 Usage greps and data checks

```text
TransactionalProcessor / CalibreConsumer / UnifiedKafkaBroker → only in kafka_io.py and its alias module
calibre.evidence|raw|out|guard|config → only in kafka_io.py catalogue
FEATURE_TOPICS / OPS_TOPICS → only in topics.py
GroqRaceAnalyst / generate_tactical_briefing → only in groq_client.py and __init__ (never called); 'groq' absent from requirements
calibre_core imports from runtime → none (only scripts/archive_capture.py and tests)
git ls-files: data/*.sqlite(-wal/-shm), main/backend/data/*.sqlite*, reports/phase_k_independent_audit/logs/*.sqlite*, fastf1_http_cache.sqlite
Silverstone capture: 72642 events, all provider=FIA_OFFICIAL_TIMING, all interpretation=OBSERVED;
                     manifest: is_synthetic=true, provider JOLPICA_OPEN_AND_SYNTHETIC_TELEMETRY; laps 110–167s (42 distinct), max lap 31
```

### A.8 Repo history

```text
git log origin/main (fetched depth 400): 47 commits; authors: ChiragHariprasad 43, Chirag H 4; first 2026-11-05, last 2026-12-01
```

### A.9 Files read in full or substantially

`pulse/main.py`, `config.py`, `contracts.py`, `topics.py`, `stream/{bus,kafka_client,kafka_io,normalizer}.py`, `stream/flink/jobs/normalizer_job.sql`, `replay/{controller,processor}.py`, `agents/{base,event_control,vehicle_response,tyre_strategy,fusion}.py`, `integrity/{bridge,agent (key sections),contracts (part)}.py`, `intelligence/groq_client.py`, `api/security.py`, `api/router.py` (routes and SSE), `state/store.py` (listeners and findings), `sessions/registry.py` (provenance), `analytics/pace_and_tyre.py` (constants), `analytics/baseline_comparison.py` (eval harness), `sia_core/{model,algebra,calibration,ledger}.py`, `sia_core/verdict.py` and `engine.py` (chain parts), `calibre_core/kafka_io.py`, the import graph of `calibre_core/*`, `frontend/src/{api.ts, data.ts (part), components/EvidenceDrawer.tsx, components/trackside/TacticalDrawer.tsx}`, `docker-compose.kafka.yml`, manifests, `docs/01-project-overview.md`, README (parts), `reports/benchmarks/{phase_j_kafka_sustained,baseline_comparison,ablation_study}.json`, `reports/{f1_scientific_eval,pipeline_latency_report}.json`.

### A.10 UNVERIFIED items

- Flink job behaviour at runtime (JAR not in git; not run).
- Live SignalR ingestion against a real session; current F1 ToS and authentication status of streams.
- The 2023 British GP's exact real lap times (only that ~110 s is implausible was used).
- Contents and dates of your IEEE Access paper and portfolio.
- When the GitHub repo became public.
- Full claims of the cited patents (I read titles/abstracts only).
- The impact of the `lap_time` time-class mismatch (S-5).
- The secret scan of full git history.
- Frontend accessibility beyond static attribute counts.

*Scratch harnesses used for A.4–A.6 live outside your repo and were not added to it.*
