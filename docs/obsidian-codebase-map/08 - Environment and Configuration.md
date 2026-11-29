# 08 — Environment & Configuration (Sanitized)

> Secret values in `.env` and `main/backend/.env` (`Sensitive = Yes`) are intentionally NEVER stored or reproduced in this vault.

| Variable | Binding | Spec / Safe Default | Referenced In | Purpose |
|---|---|---|---|---|
| `PULSE_TRANSPORT_MODE` | `Settings.transport_mode` | `MEMORY / KAFKA` | main/backend/pulse/config.py, .env.example | Switches between in-memory event bus and 3-broker Kafka KRaft + Flink |
| `PULSE_KAFKA_BOOTSTRAP_SERVERS` | `Settings.kafka_bootstrap_servers` | `127.0.0.1:9092` | main/backend/pulse/config.py, docker-compose.kafka.yml | Kafka bootstrap host:port list |
| `PULSE_FLINK_REST_URL` | `Settings.flink_rest_url` | `http://127.0.0.1:8081` | main/backend/pulse/config.py, main/backend/pulse/stream/flink/manager.py | Flink JobManager REST API base URL |
| `PULSE_SIA_WAL_PATH` | `Settings.sia_wal_path` | `data/sia_ledger.sqlite` | main/backend/pulse/config.py | Path to SIA SQLite WAL database |
| `PULSE_API_KEY` | `Settings.api_key` | `(unset; NEVER expose .env value)` | main/backend/pulse/config.py, main/backend/pulse/api/security.py | Control-plane auth key (X-PULSE-API-Key / Bearer) |
| `PULSE_REQUIRE_CONTROL_AUTH` | `Settings.require_control_auth` | `true` | main/backend/pulse/config.py, main/backend/pulse/api/security.py | Fail-closed guard on mutating replay/control endpoints |
| `PULSE_GROQ_API_KEY` | `Settings.groq_api_key` | `(unset; NEVER expose .env value)` | main/backend/pulse/intelligence/groq_client.py | Optional Groq LLM tactical narration API key |
| `PULSE_GROQ_MODEL` | `Settings.groq_model` | `llama-3.3-70b-versatile` | main/backend/pulse/intelligence/groq_client.py | Groq model identifier |
| `PULSE_CORS_ORIGINS` | `Settings.cors_origins` | `http://localhost:5173,http://127.0.0.1:5173` | main/backend/pulse/config.py, main/backend/pulse/main.py | Allowed CORS origins for React cockpit |
| `PULSE_HOST` | `Settings.host` | `127.0.0.1` | main/backend/pulse/config.py | Uvicorn bind host (localhost fail-safe) |
| `PULSE_PORT` | `Settings.port` | `8000` | main/backend/pulse/config.py | FastAPI server port |
| `PULSE_REPLAY_SPEED` | `Settings.replay_speed` | `1.0` | main/backend/pulse/config.py | Initial replay speed multiplier |
| `PULSE_MAX_SSE_LISTENERS` | `Settings.max_sse_listeners` | `32` | main/backend/pulse/config.py, main/backend/pulse/state/store.py | Atomic SSE fanout cap |
| `VITE_PULSE_API_KEY` | `Vite frontend env` | `(optional)` | main/frontend/src/api.ts | Optional frontend header injection for authenticated control API |
| `VITE_API_BASE_URL` | `Vite frontend env` | `(empty / proxy)` | main/frontend/src/api.ts | Optional explicit backend URL override |
