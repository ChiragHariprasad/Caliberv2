---
title: Runtime and Configuration
tags: [caliber, configuration, docker, operations]
status: current
related: ["[[02 System Architecture]]", "[[06 Streaming Kafka and Flink]]", "[[05 PULSE Backend]]"]
---

# Runtime and Configuration

**TL;DR** — Backend reads `PULSE_*` / `CALIBRE_*` environment variables (names below; never values) via `pulse/config.py`; Kafka and Flink run from `docker-compose.kafka.yml`; the Flink Kafka connector JAR is git-ignored. Canvas: `Canvas/04 Runtime and Replay Flow.canvas`. Narrative and commands: [13-setup-configuration-operations](../13-setup-configuration-operations.md).

## Configuration files

| Path | Role |
|---|---|
| `main/backend/pulse/config.py` | `Settings` (pydantic-settings, prefix `PULSE_`, env files `.env`, `../.env`, `../../.env`) |
| `.env.example` (root) | current template |
| `main/backend/.env.example` | stale template |
| `main/backend/pyproject.toml`, `requirements.txt` | Python deps |
| `main/backend/Dockerfile` | image without `sia_core_v3` (not used by compose) |
| `main/frontend/package.json`, `vite.config.ts`, `tsconfig*.json` | UI build |
| `pytest.ini`, `main/sia_core_v3/pytest.ini`, `pyrightconfig.json`, `main/backend/pyrightconfig.json` | tests, typing |
| `docker-compose.kafka.yml` | 3 brokers, Kafka UI, Flink JM/TM |

## Environment variable names

| Name (aliases) | Used for |
|---|---|
| `PULSE_ENV` | posture (dev vs external) |
| `PULSE_HOST` (`HOST`), `PULSE_PORT` (`PORT`) | bind |
| `PULSE_TRANSPORT_MODE` (`TRANSPORT_MODE`) | KAFKA / MEMORY / SIMULATOR |
| `CALIBRE_KAFKA_BOOTSTRAP` (`PULSE_KAFKA_BOOTSTRAP_SERVERS`, `KAFKA_BOOTSTRAP_SERVERS`) | brokers |
| `CALIBRE_DRIVER_PARTITIONS` (`DRIVER_PARTITIONS`) | driver partitions |
| `CALIBRE_INSTANCE_ID` (`INSTANCE_ID`) | producer client id |
| `PULSE_FLINK_REST_URL` (`FLINK_REST_URL`), `PULSE_FLINK_REQUIRED` (`FLINK_REQUIRED`) | Flink |
| `PULSE_SIA_WAL_PATH` (`SIA_WAL_PATH`) | SIA SQLite path |
| `PULSE_CORS_ORIGINS` | CORS |
| `PULSE_API_KEY` (`PULSE_CONTROL_API_KEY`), `PULSE_REQUIRE_CONTROL_AUTH` (`PULSE_REQUIRE_AUTH`) | control auth |
| `PULSE_MAX_SSE_LISTENERS` | SSE cap |
| `PULSE_GROQ_ENABLED`, `PULSE_GROQ_API_KEY` (`GROQ_API_KEY`), `PULSE_GROQ_MODEL` | unused LLM |
| Declared but unused: `PULSE_LOG_LEVEL`, `PULSE_KAFKA_GROUP_ID`, `PULSE_KAFKA_REQUIRED`, `PULSE_KAFKA_AUTO_CREATE_TOPICS`, `CALIBRE_KAFKA_EOS`, `PULSE_DEFAULT_REPLAY_SPEED` | — |

## Containers and ports

```mermaid
flowchart LR
    BE["backend host :8000"] --> K1["kafka-1 :19092"]
    BE --> K2["kafka-2 :19093"]
    BE --> K3["kafka-3 :19094"]
    BE --> JM["flink-jobmanager :8081"]
    JM --> TM["flink-taskmanager 4 slots"]
    TM --> K1
    UI["kafka-ui :8080"] --> K1
    VITE["vite :5173"] --> BE
```

*How to read:* arrows are network calls; brokers talk to each other on `kafka-N:29092` and controllers on `:9093` inside Docker [Code: compose].

## Hazards checklist

- [ ] Download `flink-sql-connector-kafka-3.1.0-1.18.jar` into `main/docker/flink/lib/` (git-ignored by `lib/`).
- [ ] Run backend from a known working directory (SQLite and `reports/` paths are relative).
- [ ] Do not expose beyond localhost without `PULSE_API_KEY`; UI cannot send it.
- [ ] `f1_ui.py` defaults to port 8000 — use `--port`.
- [ ] Tests write to tracked files — use a copy.
- [ ] `main/scripts/check_docs.py` expects the old docs layout.

Related: [[02 System Architecture]] · [[16 Gaps and Open Questions]]
