# 04 — Decision Log

> **How to read an entry.** *Context* is the situation; *Decision* is what the code does today; *Alternatives* are realistic options (some named by the project, some added by this documentation and marked **[Inferred]**); *Why* gives the recorded rationale where one exists (**[Doc]** with source) and otherwise the most plausible reasoning (**[Inferred]**, with basis); *Consequences* are effects visible in code, tests or benchmarks. "ADR-0xx" refers to the original decision table in the first commit (`git show 8404aee:docs/09-decision-log.md`); "PULSE-ADR-0xx" refers to the later table that was in `22acdd6:docs/decisions/DECISION_LOG.md` (retrievable from git history).

## Index

| ID | Decision | Area |
|---|---|---|
| D01 | Event backbone on Apache Kafka | Transport |
| D02 | Three-broker KRaft cluster, replication 3, min ISR 2 | Transport |
| D03 | Hybrid client: confluent-kafka producer, aiokafka consumers, central `kafka_io` | Transport |
| D04 | Driver-affine partitioning, 11 driver partitions | Transport |
| D05 | Flink SQL job as normaliser, Python fallback | Stream processing |
| D06 | Three transport modes (KAFKA / MEMORY / SIMULATOR) | Transport |
| D07 | One canonical `EventEnvelope`, JSON, separate time fields | Contracts |
| D08 | Simulator-first and replayable capture files | Data |
| D09 | Four specialist agents + deterministic fusion agent | Agents |
| D10 | Strict epistemic status policy for confirmation | Agents |
| D11 | Tri-state clean-air classification | Analytics |
| D12 | Causal statistical baselines instead of ML models | Analytics |
| D13 | Four-state scalar integrity lattice (product lattice rejected) | SIA |
| D14 | Decision Evidence Contracts with origin-lineage independence | SIA |
| D15 | Two hashes: verdict content hash and chained record hash | SIA |
| D16 | Bitemporal (valid time × knowledge time) verdict index | SIA |
| D17 | Pre-admission finality quarantine | SIA |
| D18 | SQLite WAL durability, manual commits, offset deduplication | Durability |
| D19 | Seek by checkpoints + local-only rebuild; run-ID isolation | Replay |
| D20 | Server-Sent Events for browser updates | Serving |
| D21 | OSM-derived circuit centrelines; progress-based positions | Visualisation |
| D22 | Explicit data regimes and load-time provenance relabelling | Provenance |
| D23 | Fail-closed security posture with one shared API key | Security |
| D24 | LLM (Groq) kept optional and unused | Agents |
| D25 | Ingest the public F1 live-timing feed | Data |
| D26 | Use OpenF1 data for offline generalisation | Science |
| D27 | CALIBRE v4 as a separate archive library | Durability |
| D28 | Reorganise into `main/`, `legacy/`, `redundant/` | Repository |
| D29 | Do not file patents; publish academically | Research |
| D30 | Template explanations, no generated prose, for verdicts | SIA |

---

### D01 — Event backbone on Apache Kafka
- **Context.** Events arrive from several sources at different rates and must reach several independent analysts, be replayable, and survive restarts.
- **Decision.** All agent communication is modelled as publish/subscribe on versioned Kafka topics (`pulse.raw.*`, `pulse.norm.*`, `pulse.agent.*`, `pulse.intelligence.*`); in `KAFKA` mode the backend fails fast if Kafka is unreachable [Code: `main/backend/pulse/main.py`, `topics.py`].
- **Alternatives.** Direct function calls between agents; in-process asyncio queues (exists as `MEMORY` mode); Redis Streams; RabbitMQ; NATS JetStream; Apache Pulsar [Inferred].
- **Why.** "Agents need independent scaling, replayability, fault isolation, and no direct dependency chain" [Doc: ADR-003, 8404aee]. Kafka additionally offers a durable, re-readable log, consumer groups, idempotent/transactional producers and a mature Flink connector [Inferred: features used in `kafka_io.py`, `normalizer_job.sql`].
- **Consequences.** Docker/JVM operational burden; every agent still runs inside one Python process, so "independent scaling" is not realised [Code: `main.py` instantiates all agents]; end-to-end throughput with integrity checking is low (9.67 events/s) because SIA and SQLite dominate, not Kafka [Code: `reports/benchmarks/phase_j_kafka_sustained.json`].
- **Evidence.** [Code], [Doc], benchmarks.

### D02 — Three-broker KRaft cluster, replication factor 3, min in-sync replicas 2
- **Context.** Single-broker setups lose data when the broker fails.
- **Decision.** Three combined broker/controller nodes in KRaft mode (no ZooKeeper), `replication.factor=3`, `min.insync.replicas=2`, unclean leader election disabled, topic auto-creation disabled [Code: `docker-compose.kafka.yml`, `kafka_io.py::TopicSpec`].
- **Alternatives.** Single broker; ZooKeeper-based cluster; managed Kafka (Confluent Cloud, MSK) [Inferred].
- **Why.** Recorded as a migration "from a single Confluent broker with ZooKeeper" to tolerate one broker failure without data loss [Doc: `badc07f:docs/kafka/DECISIONS.md`].
- **Consequences.** Verified by tests T2 (one broker down, no data loss) and T3 (two brokers down → producer refuses writes) [Code: `tests/test_kafka_integration_t1_t10.py`]. Requires ~6 containers locally. The integrity findings topic is missing from the catalogue and was observed at replication factor 1 during the Phase K audit (DEF-02) [Code + Doc].

### D03 — Hybrid Kafka client and a central I/O module
- **Context.** The first version used `aiokafka` only.
- **Decision.** Producer uses `confluent-kafka` (idempotent, `acks=all`, gzip) wrapped by `KafkaBroker`; consumers still use `aiokafka`; topic catalogue, partitioning, DLQ and the idempotent sink live in `kafka_io.py` [Code: `stream/kafka_client.py`, `kafka_io.py`].
- **Alternatives.** Stay on `aiokafka`; move fully to `confluent-kafka` consumers (the unused `CalibreConsumer` class does this) [Code]; use Faust or a Kafka Streams sidecar [Inferred].
- **Why.** "aiokafka does not support Kafka transactional producers … required for EOS" [Doc: `badc07f:docs/kafka/DECISIONS.md`]. Keeping `aiokafka` consumers is [Inferred] for asyncio-native consumption inside FastAPI.
- **Consequences.** The runtime **does not use transactions**; `TransactionalProcessor` is defined but unused, and exactly-once is only tested directly against the broker (T5) [Code]. Two client libraries must be installed.

### D04 — Driver-affine partitioning with 11 driver partitions
- **Context.** Per-driver ordering matters (lap N before lap N+1) and the grid has ~20–22 cars.
- **Decision.** Driver-scoped topics have 11 partitions; a driver's dense "slot" number modulo the partition count selects the partition [Code: `kafka_io.py::DriverSlots`, `driver_partition`].
- **Alternatives.** Default key hashing; one partition per driver; per-team partitions [Inferred].
- **Why.** "22 drivers map to 11 partitions with exactly 2 drivers per partition … preventing skew while avoiding hash-partitioner collision hotspots" [Doc: `badc07f:docs/kafka/DECISIONS.md`].
- **Consequences.** Even distribution measured (skew 1.1) [Code: `phase_j_kafka_sustained.json`]. However, slots are never seeded from the entry list at runtime, and the Flink job re-keys normalised topics by `event_id`, so per-driver ordering is **not** preserved after Flink (Phase K DEF-08) [Code: `normalizer_job.sql`; Doc: Phase K].

### D05 — Flink SQL job as the normaliser, with a Python fallback
- **Context.** Charter ADR-004: "Use Flink for event-time normalisation, state reconstruction, and features."
- **Decision.** One Flink SQL statement set reads 9 raw topics, rejects records without `event_id`/`event_type`, keeps the first record per `event_id` (5-minute state TTL), and writes 5 normalised topics via `upsert-kafka`. If Flink is offline the identical routing runs in Python [Code: `normalizer_job.sql`, `stream/normalizer.py`, `main.py`].
- **Alternatives.** Python consumers only; Kafka Streams/ksqlDB; Bytewax/Faust; do the routing in the producer [Inferred].
- **Why.** The recorded reason (temporal correctness as a stream-processing concern) [Doc: ADR-004] is **not reflected in the job**, which orders by processing time and computes no features. Retaining Flink appears to serve demonstration of a production-style architecture with checkpointing (5 s) [Inferred: job content + benchmarks report Flink health]. The project's own rationale for keeping it after the simplification is **[Unknown]**.
- **Consequences.** A whole cluster for deduplication/routing; driver affinity lost; tombstone handling needed in the consumer. Benefit: checkpoints and an independently restartable stage verified in tests [Code: `test_phase4_reliability.py::test_07_flink_checkpoint_recovery`].

### D06 — Three transport modes
- **Decision.** `KAFKA` (default, fail-fast), `MEMORY` (unit tests), `SIMULATOR` (local deterministic bus) [Code: `config.py`, `main.py`].
- **Alternatives.** Kafka only (with embedded/test containers); in-memory only.
- **Why.** "Kafka and Flink introduce significant operational overhead … during local development and automated testing" [Doc: PROJECT_HISTORY ADR-002, a6f8e85]; tests set `MEMORY` [Code: `tests/conftest.py`].
- **Consequences.** Two code paths for routing (Python normaliser vs Flink) must stay equivalent; most tests exercise only the in-memory path.

### D07 — One canonical `EventEnvelope`, JSON, separate time fields
- **Decision.** Every event is an `EventEnvelope` (source, run, session, time, subject, payload, quality). Timestamps must be timezone-aware; event time, ingest time and replay clock are separate; `quality.interpretation` ∈ {OBSERVED, DERIVED, INFERRED, PREDICTED} [Code: `contracts.py`].
- **Alternatives.** Per-source schemas; Avro/Protobuf with a schema registry [Doc: ADR-015 names "JSON first, Avro/Protobuf later"].
- **Why.** ADR-007 (separate times), ADR-008 (provenance), ADR-009 (interpretation enum), ADR-015 (JSON speeds development and debugging) [Doc: 8404aee].
- **Consequences.** Human-readable captures and topics; no schema evolution tooling; payloads are free-form dictionaries checked by convention.

### D08 — Simulator-first and replayable captures
- **Decision.** A scripted 15-event VSC scenario and ten JSON-lines capture files replayed at event-time pace [Code: `simulator/scenarios.py`, `replay/controller.py`].
- **Alternatives.** Replay directly from FastF1 caches; replay from Kafka retention; live only.
- **Why.** ADR-014 "Simulator-first delivery: enables contracts, agents, fusion, UI, and fault tests before an approved real historical capture exists" [Doc]; capture files give deterministic, repeatable runs [Doc: PROJECT_HISTORY ADR-001].
- **Consequences.** Excellent determinism; but the captures are synthetic/lab composed, so runtime behaviour has not been demonstrated on genuine recorded timing ([11](11-data-captures-and-circuits.md)).

### D09 — Four specialist agents + deterministic fusion
- **Decision.** Event Control, Track State, Vehicle Response, Tyre Strategy, plus Consequence Fusion; Integrity added later as Agent 06. All are deterministic Python classes; fusion uses explicit rules, bounded buffers and revisions [Code: `agents/`].
- **Alternatives.** One monolithic predictive model; an LLM agent; a rules engine (e.g. Drools); a Bayesian network [Inferred].
- **Why.** ADR-005 "Each has a measurable domain"; ADR-006 "fusion must publish partial/revised explanations rather than wait forever or use unconstrained language-model decisions" [Doc]; ADR-020 "Five agents are justified only if they add measurable value" [Doc].
- **Consequences.** Explainable, testable components. The "agents" are not autonomous AI agents: they are event handlers. Ablation of agents as such was not performed; the ablation study ablates model components and the SIA gate [Code: `analytics/baseline_comparison.py::run_ablation_study`].

### D10 — Strict epistemic status policy
- **Decision.** A fused pit-window assessment becomes `CONFIRMED` only if there are no conflicts, the calibration is empirical, and either SIA is `HEALTHY` *and* final, or independent corroboration exists. **A missing integrity alert never counts as confirmation** [Code: `fusion.py::_classify_v2_status`].
- **Alternatives.** Confirm when no alert is present (previous behaviour); confidence scores only.
- **Why.** Audit found uncalibrated findings promoted to `CONFIRMED` when no alert existed [Doc: PULSE-ADR-012; History: a130ef7].
- **Consequences.** False confirmations 7/10 → 0/10 on the synthetic gating benchmark (10 scenarios) [Code: `ablation_study.json`]. In the running service most v2 assessments stay `PROVISIONAL` because pit-loss calibration remains a prior (see D12 consequences).

### D11 — Tri-state clean-air classification
- **Decision.** `CLEAN_AIR_CONFIRMED` (interval ≥ 1.8 s or leader), `TRAFFIC_AFFECTED`, `CLEAN_AIR_UNKNOWN` (no interval); unknown laps never train the baseline [Code: `analytics/pace_and_tyre.py::resolve_clean_air_status`].
- **Alternatives.** Boolean with "missing = clean" (previous); probabilistic traffic model.
- **Why.** Missing intervals were treated as clean air, corrupting baselines [Doc: PULSE-ADR-012; History: a130ef7].
- **Consequences.** Removing the filter raises MAE 0.509 → 0.545 s in the ablation [Code: `ablation_study.json`].

### D12 — Causal statistical baselines instead of ML models
- **Decision.** Rolling clean-air median with fuel and track-evolution adjustment and empirical intervals; OLS stint regression with inverse-variance shrinkage toward session and prior slopes; empirical pit-loss learning [Code: `analytics/pace_and_tyre.py`].
- **Alternatives.** Gradient-boosted or neural lap-time models; Monte-Carlo race simulation (Heilmeier et al. 2020); MDP strategy planning [Doc: `RESEARCH_AND_PRIOR_ART.md`].
- **Why.** Replace hard-coded constants (76.0 s baseline, fake slopes); keep models inspectable with explicit uncertainty and limitations [Doc: PULSE-ADR-012/013; Code docstrings]. Avoiding training data/leakage is [Inferred] from the "strictly causal" design.
- **Consequences.** Calibrated 94 % intervals in evaluation. On identical laps a naive previous-lap predictor has lower point error ([12](12-testing-validation-benchmarks.md)). The well-calibrated interval wrapper exists only in the evaluation harness (DEF-07). Pit-loss learning is unreachable in the live service because of routing ([06](06-pulse-agents-and-fusion.md)).

### D13 — Four-state scalar integrity lattice
- **Decision.** `DEGRADED < UNKNOWN < SUSPECT < HEALTHY`; AND = minimum, OR = maximum, k-of-n = k-th best [Code: `sia_core/algebra.py`].
- **Alternatives.** Product lattice of separate dimensions (availability × consistency × corroboration × finality); Belnap four-valued logic; Dempster–Shafer belief; probabilistic trust scores [Inferred; product lattice named in Doc: PULSE-ADR-010].
- **Why.** "Keep the scalar lattice and reject a breaking kernel rewrite … the structured content already exposes the orthogonal dimensions" [Doc: PULSE-ADR-010]. A total order makes composition trivially deterministic [Inferred].
- **Consequences.** Known masking: `AND(UNKNOWN, SUSPECT) = UNKNOWN`, `OR(DEGRADED, UNKNOWN) = UNKNOWN`, tested explicitly [Code: `tests/test_formal_invariants.py`]. Fusion reads only the scalar state (DEF-03).

### D14 — Decision Evidence Contracts with origin-lineage independence
- **Decision.** Each decision type is a contract: a formula over roles (evidence or reference facts), per-role scope, time class, agreement tolerance, freshness, slot deadline, corroboration requirement, cross-role constraints and a fault model. Independence is computed from an `OriginRegistry` lineage graph, not provider names [Code: `sia_core/contract.py`, `model.py`].
- **Alternatives.** Ad-hoc checks in agents; schema validation only; trust scores per provider.
- **Why.** Code docstring lists fixes vs the old engine: cross-role constraints, "every declared knob is honoured", independence from lineage instead of hard-coded prefixes [Code: `contract.py` docstring].
- **Consequences.** In practice every runtime event carries a single origin, so corroboration depth is normally 0 and the `pit_speed` contract (mandatory corroboration) can only be `SUSPECT` on public/lab data [Code: `integrity/bridge.py::envelope_to_atom`; Inferred].

### D15 — Two hashes per verdict revision
- **Decision.** `content_hash` identifies *what* was concluded (no evaluation time inside); `record_hash` chains revision number, previous record hash, knowledge time and reason [Code: `sia_core/verdict.py::make_record`].
- **Alternatives.** Single hash; Merkle tree; digital signatures; external ledger (e.g. Amazon QLDB) [Inferred; QLDB named in Doc: prior-art table].
- **Why.** Docstring: re-evaluating the same knowledge must not mint new verdicts ("fixes the old 'every tick is a new revision' churn"), while tampering with any past revision must break all later links [Code].
- **Consequences.** 0 hash mismatches across replay and Kafka benchmarks [Code: benchmark JSON]. No signatures, so the chain proves *consistency*, not *authorship*.

### D16 — Bitemporal verdict index
- **Decision.** `as_of(decision, K)` returns the latest revision with knowledge time ≤ K; each revision carries a valid-time timeline [Code: `verdict.py::BitemporalIndex`].
- **Alternatives.** Overwrite latest verdict; event sourcing without as-of queries; SQL:2011 temporal tables [Inferred].
- **Why.** Docstring: answer "what did we conclude, as known at K?" [Code].
- **Consequences.** Exposed as `GET /api/integrity/verdicts/{id}/as-of` and in the Replay & Audit view [Code].

### D17 — Pre-admission finality quarantine
- **Decision.** Evidence that targets a sealed (final) decision is quarantined *before* touching the ledger and logged with code `POST_FINALITY_QUARANTINED` [Code: `sia_core/engine.py::admit_atom`, `admit_fact`].
- **Alternatives.** Admit and re-evaluate (rewrite history); silently drop.
- **Why.** "Late arriving records could mutate sealed history unless gated before admission" [Doc: PULSE-ADR-011].
- **Consequences.** Tested invariants [Code: `test_formal_invariants.py`, `test_sia_durability_and_hardening.py`]. Fact quarantine ignores scope (`_has_open_target_for_fact`), a residual of Phase K DEF-01 [Code].

### D18 — SQLite WAL durability, manual commits, offset deduplication
- **Decision.** SIA state persists to SQLite (journal mode WAL); Kafka offsets are committed only after processing; processed `(topic, partition, offset)` are recorded in a second SQLite table [Code: `sia_core/wal.py`, `main.py`, `kafka_io.py::IdempotentVerdictSink`].
- **Alternatives.** PostgreSQL/TimescaleDB; RocksDB; Kafka compacted topics as state store; Kafka transactions end-to-end [Inferred; Postgres named in Doc: ROADMAP].
- **Why.** "Running `enable_auto_commit=True` with in-memory `wal_path=None` lost unpersisted offsets and SIA state on crash" [Doc: PULSE-ADR-009]. SQLite is stdlib and single-file [Inferred].
- **Consequences.** Restart recovery 0.75 s with exact hash match [Code: `phase_j_replay_benchmarks.json`]; `sync_engine` rewrites the whole session snapshot and synchronous writes dominate throughput; the two SQLite files are not updated atomically together (DEF-08).

### D19 — Seek by checkpoints and local-only rebuild; run-ID isolation
- **Decision.** Every 2,000 events during a seek a pickled checkpoint is saved (max 35 per session); seeks restore the nearest one and replay locally without publishing; each seek/reset mints a new `run_id` and retires the old one; event IDs get a `-run_id` suffix [Code: `replay/controller.py`, `state/store.py`].
- **Alternatives.** Re-read from Kafka offsets; full recomputation each time; snapshot to disk.
- **Why.** Avoid "polluting live Kafka topics or triggering duplicate downstream alerts" and cross-contamination between abandoned runs [Doc: PROJECT_HISTORY ADR-007/008].
- **Consequences.** Cold seek 14.98 s to event 36,321 vs 70.9 s (Phase I) and 84–88 s (legacy); warm seeks 0.3–1.2 s [Code: replay benchmarks]. Pickled checkpoints must never be loaded from untrusted sources [Inferred].

### D20 — Server-Sent Events for browser updates
- **Decision.** `GET /api/stream` pushes typed events with sequence IDs, a 500-event resume buffer and at most 64 listeners [Code: `api/router.py`, `state/store.py`].
- **Alternatives.** WebSockets; polling only; GraphQL subscriptions.
- **Why.** **Not recorded [Unknown].** Plausible reasons: one-way server→browser traffic, native `EventSource` reconnection with `Last-Event-ID`, works through ordinary HTTP proxies, no extra dependency [Inferred: implementation uses exactly these features].
- **Consequences.** The UI still polls every 2 s and 5 s as a safety net [Code: `App.tsx`].

### D21 — OSM-derived circuit centrelines; progress-based positions
- **Decision.** Eleven circuit centrelines from the MIT-licensed `bacinger/f1-circuits` GeoJSON (OpenStreetMap-derived), projected and scaled into a 1000×650 frame; cars are placed by interpolating lap progress along the centreline [Code: `circuits/data/README.md`, `catalogue.py`, `TrackMap.tsx`].
- **Alternatives.** FastF1 position telemetry; licensed official maps; hand-drawn SVG (used earlier by `scripts/generate_new_circuits.py`).
- **Why.** Recorded in the geometry README: accurate centreline from a permissive source; boundaries, pit lanes and DRS zones cleared because the source lacks them [Code].
- **Consequences.** Positions are labelled `TIMING_ESTIMATED`; corner markers are approximate.

### D22 — Explicit data regimes and load-time provenance relabelling
- **Decision.** Sessions are tagged `SYNTHETIC`, `LAB`, `PUBLIC` or `PREVIEW`; legacy capture claims of `FIA_OFFICIAL_TIMING` are rewritten at load to `LAB_COMPOSED_ARCHIVE`/`PULSE_SYNTHETIC_SIM` while preserving the original claim in the payload [Code: `sessions/registry.py`, `replay/controller.py`].
- **Alternatives.** Regenerate the capture files; drop the captures.
- **Why.** Captures previously claimed official provenance falsely [Doc: ROADMAP "Provenance & Regime Separation"]. Overlay rather than regenerate is [Inferred] to keep "legacy raw envelopes preserved verbatim" [Code: capture manifests].
- **Consequences.** Honest backend labels; files on disk still carry the old claims; some UI copy still says "never synthetic".

### D23 — Fail-closed security posture with one shared API key
- **Decision.** Start-up refuses wildcard CORS; if not local loopback development, a ≥16-character non-placeholder API key is required; POST routes require `X-PULSE-API-Key` or `Bearer` and return 503 if auth is required but no key is configured [Code: `config.py`, `api/security.py`].
- **Alternatives.** OAuth2/OIDC with roles; mTLS; reverse-proxy auth.
- **Why.** Wildcard CORS and unauthenticated control routes found in audit [Doc: PULSE-ADR-014].
- **Consequences.** Adequate for a lab demo; GET/SSE unauthenticated; frontend cannot send the key, so a secured deployment disables UI controls.

### D24 — LLM kept optional and unused
- **Decision.** A Groq client with a deterministic fallback exists and is configured, but nothing calls it [Code: `intelligence/groq_client.py`; History].
- **Alternatives.** LLM-generated narratives; LLM decision agent (rejected by ADR-006).
- **Why.** `.env.example` comment: "Optional LLM narrative enrichment (PULSE runs fully deterministic without a key)" [Code]. Why it was never wired is **[Unknown]** — owner question.
- **Consequences.** No non-determinism from LLMs; dead code and a dependency (`groq`) not declared in `pyproject.toml`.

### D25 — Ingest the public F1 live-timing feed
- **Decision.** A SignalR client subscribes to 12 public streams and translates them into `EventEnvelope`s in `LIVE` mode under session `f1-live-current` [Code: `stream/live_timing.py`, `live_service.py`].
- **Alternatives.** Licensed data provider; no live mode (charter position).
- **Why.** Support live sessions of the current season [Doc: PULSE-ADR-019].
- **Consequences.** Contradicts the charter rule "LIVE … only after source access is approved and documented" [Doc: 8404aee]; the code itself calls the endpoint "unofficial". **Licensing/terms position is an open owner question.**

### D26 — Use OpenF1 data for offline generalisation
- **Decision.** Eleven 2023–2024 races cached from the OpenF1 API are used only in the evaluation harness [Code: `analytics/generalization_phase_j.py`, `data/openf1_cache/`].
- **Alternatives.** FastF1 only; licensed data.
- **Why.** Need unseen races for external validity [Doc: ARCHITECTURE_HISTORY]. It reverses ADR-011 ("Exclude OpenF1 as primary/fallback/required input"), with no recorded justification **[Unknown]**.
- **Consequences.** 17-race evaluation; runtime never reads OpenF1.

### D27 — CALIBRE v4 as a separate archive library
- **Decision.** Immutable directory bundles with a SHA-256 manifest and a copied standard-library verifier; admission log, reference registry, source packs and A1–A5/C01–C13 references live in `calibre_core` [Code].
- **Alternatives.** Archive SIA WAL files directly; use Kafka retention as the record.
- **Why.** Module docstring: "object storage is the record, not Kafka"; verifiers must work "without project dependencies" [Code: `archive.py`, tests]. An implementation plan existed [Doc: `1d96aa0:docs/12-calibre-v4-implementation-plan.md`].
- **Consequences.** Not integrated into PULSE; two parallel agent/contract families exist (runtime vs reference).

### D28 — Reorganise into `main/`, `legacy/`, `redundant/`
- **Decision.** Pure renames of active code under `main/`, history under `legacy/`, byte-identical duplicates under `redundant/` [History: 07283f7].
- **Why.** Separate active from historical material [Doc: PULSE-ADR-018].
- **Consequences.** History preserved; some script paths became stale.

### D29 — Do not file patents; publish academically
- **Decision.** Recorded as a research decision with claim-level prior-art analysis [Doc: PULSE-ADR-016, `RESEARCH_AND_PRIOR_ART.md`]. Summarised in [14](14-research-and-prior-art.md).

### D30 — Template explanations for verdicts
- **Decision.** `sia_core.verdict.explain()` produces deterministic text from the verdict; no generated prose [Code].
- **Why.** Determinism and auditability [Inferred: "no LLM" comment in code].
