# 13 — Setup, Configuration and Operations

> Commands below were **not executed** for this documentation; they are derived from the code and configuration files and from the project's own reproduction notes. Where a step is inferred, it is marked. Run tests and benchmarks in a disposable copy: they write to tracked files.

---

## 1. Prerequisites

| Component | Version / note | Evidence |
|---|---|---|
| Python | ≥ 3.12 | [Code: `main/backend/pyproject.toml`] |
| Python packages | `fastapi`, `uvicorn[standard]`, `pydantic` 2, `pydantic-settings`, `aiokafka`, `confluent-kafka` ≥ 2.6, `httpx`, `websockets` ≥ 13; dev: `pytest`, `pytest-asyncio`, `ruff` | [Code: `pyproject.toml`, `requirements.txt`] |
| Undeclared but imported by some modules | `fastf1` (evaluation harness, corpus scripts, one test), `numpy` (corpus script), `psutil` (benchmarks), `playwright` (browser scripts), `pyyaml` (SIA YAML loader, one test), `groq` (unused client) | [Code: imports] |
| Node.js / npm | for the frontend; README states Node 20+ | [Code: `package.json`; Doc: README] |
| Docker + Docker Compose | only for `KAFKA` mode | [Code: `docker-compose.kafka.yml`] |
| Flink Kafka connector JAR | `main/docker/flink/lib/flink-sql-connector-kafka-3.1.0-1.18.jar` — **git-ignored** by the `lib/` rule in `.gitignore`; must be downloaded separately (Maven Central artefact `org.apache.flink:flink-sql-connector-kafka:3.1.0-1.18`) | [Code: compose volumes; `git check-ignore`] |

---

## 2. Configuration (environment variable names only)

Settings are read by `pydantic-settings` with prefix `PULSE_` from the environment and from `.env`, `../.env`, `../../.env` relative to the working directory [Code: `main/backend/pulse/config.py`]. Aliases are listed after the primary name.

| Variable | Default | Purpose |
|---|---|---|
| `PULSE_ENV` | `development` | Deployment environment; anything other than development/dev/local/test requires an API key |
| `PULSE_HOST` (`HOST`) | `127.0.0.1` | Bind address; non-loopback requires API key and explicit CORS |
| `PULSE_PORT` (`PORT`) | `8000` | HTTP port |
| `PULSE_LOG_LEVEL` | `INFO` | Declared; `main.py` configures logging at INFO directly |
| `PULSE_TRANSPORT_MODE` (`TRANSPORT_MODE`) | `KAFKA` | `KAFKA`, `MEMORY` or `SIMULATOR` |
| `CALIBRE_KAFKA_BOOTSTRAP` (`PULSE_KAFKA_BOOTSTRAP_SERVERS`, `KAFKA_BOOTSTRAP_SERVERS`) | `localhost:19092,localhost:19093,localhost:19094` | Broker list |
| `PULSE_KAFKA_GROUP_ID` | `pulse-api-v1` | Declared; the consumer loop uses the hard-coded group `pulse-backend-normalised-consumer-v2` |
| `PULSE_KAFKA_REQUIRED`, `PULSE_KAFKA_AUTO_CREATE_TOPICS` | `true`, `false` | Declared; not read by runtime code [Code: grep] |
| `CALIBRE_DRIVER_PARTITIONS` (`DRIVER_PARTITIONS`) | `11` | Partitions for driver-scoped topics |
| `CALIBRE_KAFKA_EOS` (`KAFKA_EOS`) | `1` | Declared; not used by runtime |
| `CALIBRE_INSTANCE_ID` (`INSTANCE_ID`) | `calibre-core-1` | Producer client ID prefix |
| `PULSE_FLINK_REST_URL` (`FLINK_REST_URL`) | `http://127.0.0.1:8081` | Flink JobManager REST |
| `PULSE_FLINK_REQUIRED` (`FLINK_REQUIRED`) | `false` | If true, start-up fails when Flink is offline |
| `PULSE_SIA_WAL_PATH` (`SIA_WAL_PATH`) | `data/sia_ledger.sqlite` (relative to working directory) | SIA durability; empty disables |
| `PULSE_CORS_ORIGINS` | localhost:5173, 127.0.0.1:5173, localhost:3000 | Allowed browser origins |
| `PULSE_API_KEY` (`PULSE_CONTROL_API_KEY`) | empty | Control-plane key (≥ 16 characters when required) |
| `PULSE_REQUIRE_CONTROL_AUTH` (`PULSE_REQUIRE_AUTH`) | `false` | Force authentication |
| `PULSE_MAX_SSE_LISTENERS` | `64` (1–500) | SSE capacity |
| `PULSE_DEFAULT_REPLAY_SPEED` | `1.0` | Declared |
| `PULSE_GROQ_ENABLED`, `PULSE_GROQ_API_KEY` (`GROQ_API_KEY`), `PULSE_GROQ_MODEL` | `true`, empty, `openai/gpt-oss-120b` | Unused LLM client |

Two example files exist: the root `.env.example` (current) and `main/backend/.env.example`, which is **stale** (bootstrap `localhost:9092`, a different Groq model name) [Code]. Secret values are never shown in this documentation.

Hard-coded paths worth knowing: the offset-deduplication database is always `data/pulse_verdicts.sqlite` relative to the working directory; pipeline report endpoints read `reports/...` relative to the working directory; captures are found relative to the repository root regardless of working directory [Code: `main.py`, `api/router.py`, `replay/controller.py`].

---

## 3. Running the system

### 3.1 Quick start without Docker (`MEMORY` mode)

```powershell
cd E:\Caliberv2\main\backend; $env:PULSE_TRANSPORT_MODE = "MEMORY"; python -m pulse.main
```

`python -m pulse.main` starts Uvicorn with the configured host/port (reload in local development) and `pulse/__init__.py` puts `main/sia_core_v3` on the import path [Code]. Running from `main/backend` writes SQLite files under `main/backend/data/` (this is how `main/backend/data/sia_ledger.sqlite` came to exist [Inferred]). Running from the repository root instead requires `main/backend` on `PYTHONPATH`.

```powershell
cd E:\Caliberv2\main\frontend; npm install; npm run dev
```

Open `http://localhost:5173`. The UI proxies `/api` to port 8000 [Code: `vite.config.ts`].

### 3.2 Full stack (`KAFKA` mode)

```powershell
docker compose -f E:\Caliberv2\docker-compose.kafka.yml up -d
```

Then start the backend with `PULSE_TRANSPORT_MODE=KAFKA` (the default). On start-up the backend creates missing topics, checks Flink, and deploys the SQL job by `docker exec` into `calibre-flink-jobmanager` [Code: `kafka_client.py`, `flink/client.py`]. Kafka UI: `http://localhost:8080`; Flink UI: `http://localhost:8081`.

Topic drift check (the module's own CLI; it accepts `--verify`, `--ensure`, `--driver-partitions` — not `--bootstrap` as one README line suggests):

```powershell
cd E:\Caliberv2\main\backend; python -m pulse.stream.kafka_io --verify
```

### 3.3 Live timing

Select **Live F1 Timing** in the UI, or `POST /api/live/start` (with the API key if required). Standalone viewers: `python f1_live.py` (JSON lines) and `python f1_ui.py --port 8001` (default port 8000 collides with the backend) [Code; Doc: PULSE-ADR-019].

---

## 4. Ports

| Port | Service |
|---|---|
| 8000 | Backend (FastAPI/Uvicorn); also `f1_ui.py` default |
| 5173 | Vite dev/preview |
| 19092–19094 | Kafka brokers (host) |
| 29092 | Kafka internal listeners (Docker network) |
| 9093 | KRaft controllers (Docker network) |
| 8080 | Kafka UI |
| 8081 | Flink JobManager REST/UI |

---

## 5. Tests and benchmarks

```powershell
cd E:\Caliberv2; python -m pytest main/sia_core_v3/tests main/calibre_core/tests main/backend/tests --ignore=main/backend/tests/test_kafka_integration_t1_t10.py
```

Kafka cluster tests: `python -m pytest main/backend/tests/test_kafka_integration_t1_t10.py` (cluster must be running). Frontend type check / build: `npm run typecheck`, `npm run build` in `main/frontend`. Benchmarks: scripts in `main/scripts/` (`run_baseline_comparison.py`, `run_phase_j_generalization.py`, `benchmark_phase_j_replay.py`, `benchmark_phase_j_kafka_sustained.py`) write JSON under `reports/benchmarks/` [Code]. The Phase K audit found that running pytest unisolated modifies 14 tracked files [Doc: DEF-10].

---

## 6. Operations notes and known hazards

| Hazard | Detail | Evidence |
|---|---|---|
| Missing Flink connector | Fresh clones lack the JAR; Flink jobs fail to read Kafka; the backend then falls back to the Python normaliser only if `PULSE_FLINK_REQUIRED=false` | [Code] |
| Docker image incomplete | `main/backend/Dockerfile` copies only `pyproject.toml` and `pulse/`; `sia_core_v3` is not copied, so the integrity agent cannot import `sia_core` inside the image | [Code; Inferred — not built] |
| Integrity topic replication | `pulse.agent.integrity.findings.v1` is not in the catalogue and is auto-added with one partition; with `min.insync.replicas=2` writes may be refused | [Code; Doc: DEF-02] |
| Relative data paths | WAL and offset databases follow the working directory | [Code] |
| Live endpoint | Third-party, unofficial; availability and terms not guaranteed | [Code comments] |
| Resetting state | `POST /api/replay/reset` clears the session's WAL rows (`clear_session`) unless restored; deleting `data/*.sqlite` while stopped resets everything [Code: `integrity/agent.py::reset`; Inferred] |
| `check_docs.py` | `main/scripts/check_docs.py` hard-codes the *previous* documentation inventory and will report this new documentation set as "stray" until it is updated | [Code] |

---

## 7. Health and observability

`GET /api/health` (always reports `HEALTHY`; transport and counters), `/api/pipeline/status` (Kafka connection, topic count, Flink job state and checkpoints, agent metrics), `/api/agents/metrics`, `/api/integrity/summary` (overall state, chain verification), Kafka UI and Flink UI [Code]. There is no metrics exporter (Prometheus etc.) and logs go to standard output.
