# PULSE — Canonical Architecture Decision Log (`ADR-01` – `PULSE-ADR-019`)

**Status:** Canonical Living Registry (Migrated & Updated through Commit `d418732`)  
**Policy:** Historical CALIBRE decisions (`ADR-01`–`ADR-12`) are preserved with their original rationale while supersession tags link directly to reconstructed Phase H/I/J decisions (`PULSE-ADR-009`–`PULSE-ADR-017`) and Post-Phase-K additions (`PULSE-ADR-018`–`PULSE-ADR-019`). Rejected alternatives are explicitly recorded so abandoned refactors are not repeated.

---

## Part 1 — Historical CALIBRE Foundation Decisions (`ADR-01`–`ADR-12`)

| ID | Title | Original Status | Current PULSE Status & Traceability |
|---|---|---|---|
| **`ADR-01`** | Zero Kernel Dependencies Preservation (`sia_core_v3` pure Python stdlib) | Enforced | **Preserved & Enforced** (`PULSE-ADR-011`; verified by `sia_core_v3/tests`) |
| **`ADR-02`** | RFC 8785 Canonical JSON & `sha256:` Algorithm-Tagged Digests (`CR-L2`) | Enforced | **Preserved & Enforced** (`canon.py` regex+key-cache micro-optimized in Phase I; zero hash drift) |
| **`ADR-03`** | Legitimate Absence Decision Voiding (`CR-1`) via `void_decision()` | Enforced | **Preserved & Enforced** (emits full `calibre.sia.assessment/3.0` structure) |
| **`ADR-04`** | `LATE_REFERENCE_FACT` Witness for Late Reference Facts (`CR-2`) | Enforced | **Preserved & Enforced** |
| **`ADR-05`** | Formal Witness Code Registry (`INFO` / `WARNING` / `DEFECT`) (`CR-6`) | Enforced | **Preserved & Enforced** (`sia_core_v3/sia_core/witnesses.py`) |
| **`ADR-06`** | `ScopeClass.ZONE` Sub-Scope Support (`CR-10`) | Enforced | **Preserved** (with documented `SCOPE_FIELDS` key dependency in `SCIENTIFIC_FOUNDATIONS.md`) |
| **`ADR-07`** | Pattern P3 Guard-Banded Threshold Uncertainty (`CR-L6`) | Enforced | **Preserved & Enforced** (steward neutrality invariant: reports indeterminacy, never penalties) |
| **`ADR-08`** | Five Specialist Archetypes (`A1–A5`) & Agent Rules `AR-1..AR-10` | Enforced (target) | **Superseded for Runtime Execution** by `PULSE-ADR-001..008` (`EventControl`, `TrackState`, `VehicleResponse`, `TyreStrategy`, `Fusion`, `Integrity` in `backend/pulse/`) |
| **`ADR-09`** | Complete F1 Contract Catalogue (`C01–C13`) | Enforced | **Preserved** (13 catalogue specs + 5 runtime contracts mapped cleanly via `LIB_TO_RUNTIME_CONTRACT`) |
| **`ADR-10`** | Multi-Race Acquisition Pipeline & Jolpica-F1 Ergast Fallback | Enforced | **Preserved** (offline cache & honest `LAB` provenance segregation) |
| **`ADR-11`** | Content-Addressed Admission Log Engine (`LOG v1.0`) | Enforced | **Preserved** (`calibre_core/admission.py` + `SIAWALStore`) |
| **`ADR-12`** | Radical Provenance Honesty Across Four Data Regimes | Enforced | **Preserved & Hardened** (extended across `SYNTHETIC`, `LAB`, `PREVIEW`, `PUBLIC`, `LICENSED`, `INSTITUTIONAL`) |

---

## Part 2 — PULSE Reconstruction & Phase H/I Architecture Decisions

### `PULSE-ADR-009` — Manual Kafka Offset Commits Gated by SIA WAL & Idempotent Verdict Sink
- **Status:** Accepted (Phase H, `PULSE-ADR-009`)
- **Context:** Running `enable_auto_commit=True` with in-memory `wal_path=None` lost unpersisted offsets and SIA state on consumer crash or Flink restart.
- **Decision:** Wire `settings.sia_wal_path` into live runtime, configure Kafka consumers with `enable_auto_commit=False` over `getmany` micro-batches, execute `_route_normalized()` -> `SIAWALStore.sync_engine()` -> `IdempotentVerdictSink`, and commit offsets only after durable persistence succeeds.
- **Consequence:** Crash/restart recovery verified in live `SIGKILL` and TaskManager restart tests; `T1–T10` confirms `0` duplicate verdict persistence.

### `PULSE-ADR-010` — Retain Scalar Four-State Lattice + Orthogonal Evidence Vectors (Reject Product-Lattice Rewrite)
- **Status:** Accepted (Phase I · **Alternative Rejected**)
- **Context:** Phase I formally analyzed whether `DEGRADED < UNKNOWN < SUSPECT < HEALTHY` (`sia_core_v3/sia_core/algebra.py`) should be replaced with a 4D product lattice to avoid scalar collapse (`and_state(UNKNOWN, SUSPECT) == UNKNOWN`, `or_state(DEGRADED, UNKNOWN) == UNKNOWN`).
- **Decision:** **Keep** the scalar lattice in `algebra.py` and reject a breaking kernel rewrite, documenting the collapse boundaries explicitly in [`SCIENTIFIC_FOUNDATIONS.md`](../research/SCIENTIFIC_FOUNDATIONS.md).
- **Rationale:** `IntegrityEngine.evaluate_decision()` already exposes availability (`roles`), reliability/indeterminacy (`witnesses`), possibility bounds (`envelope`), provenance (`OriginRegistry`), and finality (`finality_status`) orthogonally; rewriting `algebra.py` would risk kernel compatibility without adding missing runtime observables.

### `PULSE-ADR-011` — Pre-Admission Finality Quarantine & Unindexed Scan Elimination
- **Status:** Accepted (Phase H/I, Commit `b836b8b`)
- **Context:** Late arriving records could mutate sealed history unless gated before admission; additionally, `scope_in()` linear ledger scans (`7.69M` calls), repeated `json.dumps` calls (`3.26M`), and deepcopies (`4.28M`) made cold seek expensive (`~21.1s` standalone, `~84s` full-stack).
- **Decision:** Enforce `_check_finality()` strictly before `Ledger.admit_*`; maintain indexed `facts_for` lookups in `Ledger`/`Evaluator`, `scope_in` tuple fast path, RFC 8785 safe-key caching in `canon.py`, shallow `model_copy()` cloning during keyframe replay, and corrupted-checkpoint fallback while preserving `run_id` isolation.
- **Consequence:** Standalone cold `seek(36321)` fell `-30.3%` (`21.08s -> 14.69s`) with `0` hash mismatches across `637` SIA chains.

### `PULSE-ADR-012` — Strict Evidence-Status Promotion Policy & Tri-State Clean-Air Classification
- **Status:** Accepted (Phase I, Commit `a130ef7`)
- **Context:** `Agent 05` (`ConsequenceFusionEngine._publish_superseding_v2`) promoted uncalibrated `PROVISIONAL` findings (`PRIOR_UNMEASURED`) to `CONFIRMED` merely when no blocking SIA integrity alert occurred; simultaneously, `TyreStrategyAgent` treated missing `interval_val` telemetry as clean air.
- **Decision:** Introduce five distinct statuses (`OBSERVED`, `PROVISIONAL`, `CONFIRMED`, `REJECTED`, `SUPERSEDED`) where missing SIA alerts never constitute positive confirmation; introduce `CleanAirStatus` (`CLEAN_AIR_CONFIRMED`, `TRAFFIC_AFFECTED`, `CLEAN_AIR_UNKNOWN`) excluding `CLEAN_AIR_UNKNOWN` from clean baseline updates; enforce `>= 5` inliers / span `>= 3` laps on tyre models and explicit `strategy_scope="ADVISORY_LOCAL_PIT_WINDOW_ONLY"` / `is_globally_optimal=False` on pit advisories.

### `PULSE-ADR-013` — Fast-Restart Recovery in Causal Clean-Air Pace Estimation
- **Status:** Accepted (Phase I, Commit `5afd7b9`)
- **Context:** 6-baseline LORO evaluation revealed why Phase H Japan `PI95` fell to `83.28%` and standing-restart laps spiked rolling averages: `RollingCleanAirPaceEstimator` averaged `len==1` standing-restart laps (e.g., Silverstone Lap 4 `160.13s`) with flying pace (`92.805s`), while `_advance_track_evo` drifted on `>5s` restart gaps.
- **Decision:** Guard fast restart transitions cleanly without future leakage (`fast_restart_recovery=True`), lifting LORO 5-race `PI95` to `93.91%` (`MAE 0.5094s`) and held-out 2022 Japan `PI95` to `95.18%` (`MAE 0.5730s`).

### `PULSE-ADR-014` — Fail-Closed Control-Plane Auth, Restricted CORS & Atomic Bounded SSE Listeners
- **Status:** Accepted & Hardened (Phase I `a24ff6c` -> Phase J `148a6b5`)
- **Context:** FastAPI originally exposed `allow_origins=["*"]`, unauthenticated control routes (`start`, `pause`, `seek`, `reset`, `lab-scenario`), unvalidated `session_id` path strings, and unbounded SSE subscriber queues; Phase J additionally identified risks of non-dev or non-loopback deployments running with empty keys, wildcard CORS, or race conditions on concurrent SSE connects.
- **Decision:** Add [`backend/pulse/api/security.py`](../../main/backend/pulse/api/security.py) (`require_control_api_key` via `X-PULSE-API-Key` or `Authorization: Bearer <token>`, failing closed with HTTP `503` if auth is required with empty key), enforce `validate_security_posture()` at startup/lifespan (`PULSE_HOST` defaults to `127.0.0.1`; non-dev `PULSE_ENV` including `shared-demo`, `PULSE_REQUIRE_CONTROL_AUTH=true`, or non-loopback bind requires non-placeholder `>=16`-char `PULSE_API_KEY` and forbids wildcard `*` or unmodified localhost CORS defaults), enforce `[a-zA-Z0-9._-]+` `session_id` validation, and enforce atomic `StateStore.try_add_listener(64)` (`HTTP 429`).

### `PULSE-ADR-015` — Unified Three-Broker KRaft + Flink `v3` Pipeline Across All 9 Raw Topics
- **Status:** Accepted (Phase H/I)
- **Context:** Legacy Flink `v2` dropped `71,960` car-telemetry position events and Stage 3 in `orchestrator.py` stubbed normalization instead of consuming `pulse.norm.*`; `zstd` encoding crashed Flink container deserializers.
- **Decision:** Standardize on `pulse-canonical-normalizer-v3` (`18` RUNNING vertices / `36` subtasks on `4` TaskManager slots covering all `9` `RAW_TOPICS`), default `CalibreProducer` and `KafkaBroker` compression to `gzip`, run real Flink Stage 3 consumption/watermarks, and keep host clients exclusively on external listeners (`localhost:19092..19094`) while Docker internal traffic uses `kafka-1..3:29092`.

### `PULSE-ADR-016` — Defer Patent Filing & Reject Uncorroborated Commercial Data Claims
- **Status:** Accepted & Re-Affirmed (Phase I `f5fbc6a` -> Phase J)
- **Context:** Claim-level review of verified Google Patents (`US6020851A`, `US8713073B2`, `US10614239B2`, `US11567823B2`, `US11747360B2`, `US20180089328A1`, `US10445698B2`, `US11943123B1`) and Indian Patents Act Section 3(k) + 2025 CRI Guidelines.
- **Decision:** **Do not file** broad PULSE (`1.5/10`) or standalone SIA software (`2.5/10`) claims; Phase J external validation and distributed tests support **academic research dissemination**, not patent filing. Continue strict `SYNTHETIC`/`LAB`/`PREVIEW` separation without F1TV scraping.

### `PULSE-ADR-017` — Explicit Bottleneck Attribution, Cluster-Bootstrap CIs & Client Seek Timeout (`120s`)
- **Status:** Accepted (Phase J `31a323b`, `c28c88f`, `232f9a3`)
- **Context:** Phase I benchmarks left three ambiguities: (1) `14.69s` standalone cold seek vs `70.88s` 5-trial subprocess mean and `45s` frontend timeout risk; (2) raw Kafka throughput (`12k+ msg/s`) vs full Flink+6-Agent+SIA WAL E2E throughput; and (3) i.i.d. variance assumptions on positively autocorrelated within-stint laps (`lag-1 ACF = +0.38..+0.40`) plus wet-weather under-coverage.
- **Decision:** Record `7`-boundary replay timing (`89.04%` SIA+WAL attribution) and raise `main/frontend/src/api.ts` `seekReplay` timeout from `45,000ms` to `120,000ms`; distinguish Tier 1 broker capacity from Tier 2 `9.67 ev/s` (`11.04 ev/s` Phase K reproduction) unbatched SIA WAL E2E throughput rather than hiding synchronous WAL fsync costs; report `2,000`-replicate stint/session block bootstrap CIs and surface wet `PI95 = 91.28%` under-coverage explicitly instead of post-hoc tuning on `2023–2024` test races.

---

### `PULSE-ADR-018` — Repository Consolidation (`main/`, `legacy/`, `redundant/`) & Obsidian Knowledge Graph
- **Status:** Accepted (Commit `07283f7`, `2026-11-29`)
- **Context:** Active backend/frontend/SIA/CALIBRE/scripts packages sat at repo root intermixed with `25` superseded phase reports, `83` `benchmark_run_1..10` artifacts, `7` orphaned v1 React components, and `63` SHA-256 duplicate assets (`redundant` PNGs, alias captures, and root report duplicates).
- **Decision:** Relocate all active code, tests, Docker connectors, and scripts cleanly under `main/`, preserve canonical `captures/`, `data/`, `docs/`, `reports/`, `docker-compose.kafka.yml`, `pytest.ini`, and `.env*` at repo root, archive `146` historical items into `legacy/` and `63` verified byte-identical duplicates into `redundant/`, and maintain an interactive Obsidian Knowledge Graph vault (`docs/obsidian-codebase-map/`) alongside the 12 canonical docs (`main/scripts/check_docs.py`).
- **Consequence:** Preserves 100% git history and `0` deleted evidence while eliminating ambiguous legacy files (`UNRESOLVED = 0`).

### `PULSE-ADR-019` — Live Public Formula 1 SignalR Timing Ingestion & Lusail Track Support
- **Status:** Accepted (Commit `d418732`, `2026-11-29`)
- **Context:** Previously, runtime ingestion accepted offline/captured JSONL replay and synthetic simulations only, while documentation stated SignalR live feeds were never accessed.
- **Decision:** Integrate an explicit live SignalR client (`main/backend/pulse/stream/live_timing.py`, `live_service.py`) connecting unauthenticated (`User-Agent: BestHTTP`) to `livetiming.formula1.com` SignalR Core / Legacy 1.5 across `12` public streams (`PUBLIC_STREAMS`, opt-in `.z` `TELEMETRY_STREAMS` gated by F1 TV Pro), translate frames into `RunMode.LIVE` `EventEnvelope`s (`f1-live-current`, `F1_LIVE_TIMING -> F1_FOM_TIMING`), surface `/api/live/{status,state,start,stop}` and `LiveTimingView.tsx` (6th view), persist consumer verdict coordinates in `data/pulse_verdicts.sqlite`, add `lusail.json` (`11`th circuit), and ship standalone CLI/viewer scripts (`f1_live.py`, `f1_ui.py`, `main/scripts/f1_live_cli.py`).
- **Caveats:** Offline scientific evaluations (`data/fastf1_cache/`, `data/openf1_cache/`) remain strictly separated from live SignalR; `f1_ui.py` defaults to port `8000` (colliding with FastAPI unless overridden with `--port`); and `RESEARCH_AND_PRIOR_ART.md` / `CURRENT_ARCHITECTURE.md` explicitly distinguish public SignalR streaming from paywall bypass.
