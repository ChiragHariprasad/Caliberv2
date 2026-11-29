# Phase K Independent Audit — Release Identity, Environment Baseline & Reproduction Classification

**Audit Mode:** Strictly Read-Only / Audit-Only (zero modifications to source code, tests, docs, `reports/benchmarks/*.json`)  
**Repository Root:** `E:\Caliberv2`  
**Audit Date:** `2026-11-28`

---

## 1. Repository & Release Candidate Identity

| Attribute | Verified Observed Value | Source / Evidence |
|---|---|---|
| **Current Branch** | `pulse-phase-j-rc` | `git branch --show-current` |
| **HEAD Commit SHA** | `fbc05d3492215a3ede0c09e421b8032f1b720388` (`fbc05d3`) | `git rev-parse HEAD`, [git_log.txt](logs/git_log.txt#L1) |
| **Release Candidate Message** | `docs,verify(phase-j): complete doc reconciliation, live 13-step demo & final 467/467 suite` | [git_log.txt](logs/git_log.txt#L1) |
| **Previous Stable Checkpoint** | `f5fbc6a` (`docs: consolidate canonical docs, claim-level prior art, and Phase I validation`) | [git_log.txt](logs/git_log.txt#L6) |
| **Git Tags (`git tag -l`)** | *(none — empty)* | Direct shell check |
| **Submodules (`git submodule status`)** | *(none — empty)* | Direct shell check |
| **Baseline Working Tree (Phase 0)** | Clean prior to test execution | [PHASE_K_MASTER_PLAN.md](file:///C:/Users/chira/.gemini/antigravity/brain/51d31fb0-ccb5-46ea-b9c7-0068702f6065/PHASE_K_MASTER_PLAN.md#L28) |
| **Post-Audit Tracked Mutations** | `14` tracked data/report artifacts mutated solely by automated pytest runs (zero source/test/doc/benchmark edits) | [pytest_side_effects.log](logs/pytest_side_effects.log) |

### 1.1 Automated Test Suite Side-Effect Finding (`git diff` Cleanliness Caveat)

Running the unmodified repository test suite mutates **`14` git-tracked files** ([pytest_side_effects.log](logs/pytest_side_effects.log#L1-L52)):

1. **`12` Phase 4 Report Artifacts (`mtime 10:45:26` during `logs/non_t2_tests.log`):** `agent_metrics.csv`, `phase4_report.json`, `phase4_report.md`, `pipeline_trace.json`, `prediction_evaluation.csv`, `stage_reconciliation.csv`, and their `6` copies under `reports/full_race/` were overwritten in-place by `backend/tests/test_phase4_reliability.py -> orchestrator.py`.
2. **`data/sia_ledger.sqlite` (`466,944 -> 471,040` bytes, `mtime 10:47:34` during `logs/replay_tests.log`):** `backend/tests/test_replay_processing.py` (`L187` `IntegrityAgent()`, `L205` `create_app()`) falls back to `config.py:71` (`data/sia_ledger.sqlite`) whenever `PULSE_SIA_WAL_PATH` is unset. Notice `git` tracks `data/sia_ledger.sqlite` directly.
3. **`data/fastf1_cache/fastf1_http_cache.sqlite` (`44,003,328 -> 44,019,712` bytes, `mtime 10:48:11` during `logs/science_tests.log`):** FastF1 `3.9.0` updates SQLite cache/journal metadata on cache reads.

> [!IMPORTANT]
> **Immutability Confirmed:** Zero tracked Python, TypeScript, CSS, SQL, Markdown documentation, test source files, or `reports/benchmarks/*.json` files (`phase_j_generalization.json`, `phase_j_replay_benchmarks.json`, `phase_j_kafka_sustained.json`, `baseline_comparison.json`, `ablation_study.json`) were modified during Phase K. All audit outputs reside exclusively under untracked `reports/phase_k_independent_audit/`.

---

## 2. Host, Container & Runtime Baseline

### 2.1 Host Hardware & OS

| Component | Verified Value |
|---|---|
| **OS** | `Microsoft Windows 11 Home Single Language`, Version `10.0.26300`, Build `26300` |
| **Processor** | `Intel(R) Core(TM) Ultra 9 285H` (`16` cores / `16` logical processors) |
| **Physical Memory** | `33,027,448 KB` (`~31.50 GiB` total; `7,120,724 KB` free at Phase K snapshot) |
| **Disk Free (`E:`)** | `71.9 GB` |
| **Python** | `Python 3.13.12` |
| **Node.js / npm** | `v22.22.2` / `10.9.7` |
| **Docker** | `Docker version 29.9.3, build 5457199` |
| **Host Java Runtime** | Not installed on Windows host (`Java not installed on host`) |

### 2.2 Containerized Streaming Stack (`docker-compose.kafka.yml`)

| Container | Image / Runtime | Exposed Ports / Config |
|---|---|---|
| `kafka-1`, `kafka-2`, `kafka-3` | `confluentinc/cp-kafka:7.7.0` (KRaft combined broker+controller, `CLUSTER_ID=MkU3OEVBNTcwNTJENDM2Qk`) | `19092..19094 -> 9092` (`PLAINTEXT` external), `29092` internal, `9093` controller; `default.replication.factor=3`, `min.insync.replicas=2`, `unclean.leader.election.enable=false`, `auto.create.topics.enable=false` |
| `kafka-ui` | `provectuslabs/kafka-ui:v0.7.2` | `8080 -> 8080` (`http://localhost:8080`) |
| `calibre-flink-jobmanager` | `flink:1.18.1-scala_2.12-java11` (`OpenJDK Temurin-11.0.26+4`) | `8081 -> 8081` (`http://localhost:8081`), `parallelism.default=2` |
| `calibre-flink-taskmanager` | `flink:1.18.1-scala_2.12-java11` (`OpenJDK Temurin-11.0.26+4`) | `taskmanager.numberOfTaskSlots=4`, `parallelism.default=2`, `/opt/flink/lib/flink-sql-connector-kafka-3.1.0-1.18.jar` (`5,596,853` bytes, baked into container filesystem) |

*(Note: `docker inspect calibre-flink-jobmanager --format '{{json .Mounts}}'` returned `[]` in Workstream A — the Kafka connector JAR declared as a bind mount in `docker-compose.kafka.yml` is present directly inside `/opt/flink/lib/`.)*

---

## 3. Environment Variables, Lockfiles & Installed Dependencies

### 3.1 Environment Variables (Secrets Redacted)

- **Required Module Path:** `PYTHONPATH=E:\Caliberv2;E:\Caliberv2\backend;E:\Caliberv2\sia_core_v3`
- **Tracked Example Configuration:** [.env.example](file:///E:/Caliberv2/.env.example) defines `GROQ_API_KEY`, `PULSE_GROQ_API_KEY`, `PULSE_ENV=development`, `PULSE_HOST=127.0.0.1`, `PULSE_PORT=8000`, `PULSE_TRANSPORT_MODE=KAFKA`, `PULSE_REQUIRE_CONTROL_AUTH=false`, `PULSE_API_KEY=`, `PULSE_CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000`, `PULSE_MAX_SSE_LISTENERS=64`.
- **Untracked Host `.env` (`293` bytes at repo root & `backend/.env`):** Inspected for variable names only; values strictly redacted and never logged or copied:
  - `GROQ_API_KEY=[REDACTED]`
  - `PULSE_GROQ_API_KEY=[REDACTED]`
  - `PULSE_TRANSPORT_MODE=[CONFIGURED_DEFAULT]`
- **Audit Isolation Overrides Used:**
  - `PULSE_SIA_WAL_PATH=""` or `<temp/demo isolated sqlite path>` (prevents mutating `data/sia_ledger.sqlite`)
  - `PULSE_TRANSPORT_MODE="MEMORY"` (Workstreams B, D, E isolated unit/replay/security probes)
  - `PULSE_TRANSPORT_MODE="KAFKA"`, `PULSE_FLINK_REQUIRED="true"`, `PULSE_ENV="development"`, `PULSE_REQUIRE_CONTROL_AUTH="false"` (Workstreams A & F)

### 3.2 Package Manifests, Lockfiles & Key Versions

- **Backend Python ([pyproject.toml](file:///E:/Caliberv2/backend/pyproject.toml), [requirements.txt](file:///E:/Caliberv2/backend/requirements.txt)):**
  No Python lockfile (`poetry.lock`, `uv.lock`, or pinned hash file) exists; `requires-python = ">=3.12"`. Complete frozen environment snapshot captured in [logs/pip_list.txt](logs/pip_list.txt):

| Package | Installed Version | Declared Lower Bound (`pyproject.toml` / usage) |
|---|---|---|
| `fastapi` | `0.115.0` | `>=0.115,<1.0` |
| `uvicorn` | `0.51.0` | `>=0.30,<1.0` |
| `starlette` | `0.38.6` | transitive (`PendingDeprecationWarning` on `multipart`) |
| `pydantic` / `pydantic_core` | `2.9.1` / `2.23.3` | `>=2.9,<3.0` |
| `pydantic-settings` | `2.12.0` | `>=2.5,<3.0` |
| `aiokafka` | `0.14.0` | `>=0.11,<1.0` |
| `confluent-kafka` | `2.16.1` | `>=2.6.0,<3.0` |
| `httpx` | `0.28.1` | `>=0.27,<1.0` |
| `numpy` / `pandas` / `scipy` | `2.1.3` / `2.3.3` / `1.16.1` | Scientific evaluation (`pace_and_tyre.py`, `generalization_phase_j.py`) |
| `fastf1` | `3.9.0` | Offline FastF1 cache reader (`FutureWarning` on `.enable_cache`) |
| `pytest` / `pytest-asyncio` | `9.1.1` / `1.3.0` | Newer than `pyproject.toml` `dev` spec (`>=8.3,<9.0`) |
| `playwright` | `1.62.0` | Workstream F Chromium walkthrough |
| `PyYAML` / `groq` | `6.0.2` / `0.30.0` | Optional YAML contract loader / LLM narrative enrichment |

- **`sia_core_v3` ([sia_core_v3/](file:///E:/Caliberv2/sia_core_v3)):** Pure Python stdlib kernel with no standalone `pyproject.toml` (only lazy `import yaml` inside `contract.py:280` `load_contract_yaml()`).
- **Frontend Node/TypeScript ([package.json](file:///E:/Caliberv2/frontend/package.json), `package-lock.json` `61,254` bytes):** `react ^19.0.0`, `react-dom ^19.0.0`, `typescript ^5.7.3`, `vite ^6.2.0` (`vite v6.4.5` observed during production build).

---

## 4. Per-Workstream Execution Classification

Per Phase K methodology rules, every audit execution is explicitly classified by runtime state hygiene:

| Workstream | Classification | Rationale & Runtime State Used |
|---|---|---|
| **H — Baseline Tests, Docs & Frontend Build** | **Clean Reproduction** *(with test side-effect finding)* | Fresh `pytest`, `scripts/check_docs.py`, and `npm run build` (`dist/` rebuilt); recorded test-induced mutations to 14 tracked files without resetting tree. |
| **B — SIA Core v3 (`SIA_REPRODUCTION.md`)** | **Clean Reproduction** | Fresh `pytest sia_core_v3/tests/` (`276/276`) + isolated `tempfile.TemporaryDirectory()` SQLite WAL databases and `PULSE_SIA_WAL_PATH=""`. |
| **E — Security (`SECURITY_REVIEW.md`)** | **Clean Reproduction** | Fresh pytest (`3/3`) + ephemeral Uvicorn (`127.0.0.1:49802`) in `MEMORY` mode with isolated temp SQLite WAL and subprocess env isolation. |
| **D — Replay & Performance (`REPLAY_AND_PERFORMANCE.md`)** | **Existing-Environment / Clean Isolated DB** | Ran against uncontended CPU with fresh temp SQLite WAL paths (`MEMORY` mode); Docker Kafka/Flink containers were running idle in the background (`+39.5%` wall-clock variance vs Phase J). |
| **C — Scientific Evaluation (`SCIENTIFIC_REPRODUCTION.md`)** | **Cached-State Reproduction** | Executed deterministically over repository-bundled offline historical caches (`data/fastf1_cache/`, `data/openf1_cache/`) with zero external live timing/API calls; zero live official F1 feeds exist. |
| **A — Kafka & Flink (`KAFKA_FLINK_REPRODUCTION.md`)** | **Existing-Environment Reproduction** | Executed against the pre-provisioned Docker Compose 3-broker KRaft + Flink `1.18.1` cluster (`pulse-canonical-normalizer-v3` already running with pre-existing checkpoints & `calibre.*`/`pulse.bench.*` topics) plus fresh temp SQLite sinks. |
| **F — E2E Demonstration (`END_TO_END_DEMONSTRATION.md`)** | **Existing-Environment + Partial Reproduction** | Fresh Uvicorn (`KAFKA`+Flink mode, clean `demo_sia_ledger.sqlite`), fresh `vite preview`, and fresh Playwright Chromium against pre-running Docker KRaft+Flink; required automated DOM-click workaround for UI header overlap (`#circuit-select`) and manual seek index polling after earlier script runs hit Step 12/13b script defects. |
| **G — Research & Prior Art (`RESEARCH_CONTRIBUTION_REVIEW.md`)** | **Clean Independent Assessment** | Static source inspection + isolated micro-probes + primary-source web verification of patent records and statutory criteria. |
