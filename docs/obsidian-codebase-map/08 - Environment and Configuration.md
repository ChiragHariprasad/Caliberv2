# 08 — Environment & Configuration (Sanitized)

> Secret values in `.env` and `main/backend/.env` (`Sensitive = Yes`) are intentionally NEVER stored or reproduced in this vault.

| Variable | Binding | Verified `config.py` Default | Referenced In | Purpose |
|---|---|---|---|---|
| `PULSE_TRANSPORT_MODE` | `Settings.transport_mode` | `"KAFKA"` *(or `"MEMORY"`)* | `main/backend/pulse/config.py`, `.env.example` | Switches between 3-broker Kafka KRaft + Flink and in-memory `PulseEventBus` |
| `PULSE_KAFKA_BOOTSTRAP_SERVERS` | `Settings.kafka_bootstrap_servers` | `"localhost:19092,localhost:19093,localhost:19094"` | `main/backend/pulse/config.py`, `docker-compose.kafka.yml` | Host-side Kafka bootstrap brokers (`main/backend/.env.example` lags with `:9092`) |
| `PULSE_KAFKA_GROUP_ID` | `Settings.kafka_group_id` | `"pulse-api-v1"` | `main/backend/pulse/config.py` | Default group string *(consumer in `main.py` hardcodes `"pulse-backend-normalised-consumer-v2"`)* |
| `PULSE_FLINK_REST_URL` | `Settings.flink_rest_url` | `"http://127.0.0.1:8081"` | `main/backend/pulse/config.py`, `flink/manager.py` | Flink JobManager REST API base URL |
| `PULSE_FLINK_REQUIRED` | `Settings.flink_required` | `False` | `main/backend/pulse/config.py`, `main.py` | Enforces active Flink normalizer presence when `True` |
| `PULSE_SIA_WAL_PATH` | `Settings.sia_wal_path` | `"data/sia_ledger.sqlite"` | `main/backend/pulse/config.py` | Path to SIA SQLite WAL database (`""` disables WAL; set to temp file during tests!) |
| `PULSE_API_KEY` | `Settings.api_key` | `""` *(NEVER expose `.env` value)* | `main/backend/pulse/config.py`, `api/security.py` | Control-plane auth key (`X-PULSE-API-Key` / `Bearer`) |
| `PULSE_REQUIRE_CONTROL_AUTH` | `Settings.require_control_auth` | `True` | `main/backend/pulse/config.py`, `api/security.py` | Fail-closed guard on the `13` POST mutators (HTTP `503` if key blank) |
| `PULSE_GROQ_ENABLED` | `Settings.groq_enabled` | `True` | `main/backend/pulse/config.py`, `groq_client.py` | Feature flag for `GroqRaceAnalyst` *(present in config; `groq_client.py` currently unused at runtime)* |
| `PULSE_GROQ_API_KEY` | `Settings.groq_api_key` | `""` *(NEVER expose `.env` value)* | `main/backend/pulse/config.py`, `groq_client.py` | Optional Groq API key |
| `PULSE_GROQ_MODEL` | `Settings.groq_model` | `"openai/gpt-oss-120b"` | `main/backend/pulse/config.py`, `groq_client.py` | Groq model ID (`main/backend/.env.example` shows older placeholder) |
| `PULSE_CORS_ORIGINS` | `Settings.cors_origins` | `"http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000,http://127.0.0.1:3000"` | `main/backend/pulse/config.py`, `main.py` | Comma-separated CORS allowlist for React cockpit |
| `PULSE_HOST` | `Settings.host` | `"127.0.0.1"` | `main/backend/pulse/config.py` | Uvicorn bind host (localhost fail-safe) |
| `PULSE_PORT` | `Settings.port` | `8000` | `main/backend/pulse/config.py` | FastAPI server port *(conflicts with standalone `f1_ui.py` default `:8000` if run simultaneously)* |
| `PULSE_REPLAY_SPEED` | `Settings.replay_speed` | `1.0` | `main/backend/pulse/config.py` | Initial replay speed multiplier |
| `PULSE_MAX_SSE_LISTENERS` | `Settings.max_sse_listeners` | `64` | `main/backend/pulse/config.py`, `state/store.py` | Atomic SSE listener cap (`HTTP 429` when full) |
| `VITE_API_BASE_URL` | Frontend `api.ts` | `""` (empty -> Vite `/api` proxy) | `main/frontend/src/api.ts`, `vite.config.ts` | Optional explicit backend URL override |
| `VITE_PULSE_API_KEY` | Frontend env *(unwired)* | *(not sent in `postJson()`)* | Declared in env guides; UI `postJson()` currently omits header | Optional future frontend auth header |
