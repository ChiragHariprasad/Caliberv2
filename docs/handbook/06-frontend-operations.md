# Frontend, API, Configuration, and Infrastructure

## Frontend architecture

`main/frontend` is a React 19 + TypeScript + Vite application. `src/main.tsx` mounts `App.tsx`; `App.tsx` selects the cockpit views and composes shared shell/controls. `src/api.ts` contains HTTP/SSE data access; `src/api/integrity.ts` handles the integrity endpoints. Component groups mirror operating concerns: `trackside`, `integrity`, `logic_lab`, `agents`, `replay`, `live`, `shell`, and `shared`.

The browser receives REST snapshots and a bounded SSE stream from `/api/stream`. UI state is not a second source of truth and the frontend does not directly access Kafka, Flink, SQLite, captures, or SIA internals. `test_browser_cockpit.py` checks retained screenshot artifacts; UI source has no frontend unit-test suite in this checkout.

## API and control boundary

`pulse.api.router` supplies read models, replay/session/live controls, circuit data and the SSE endpoint. `pulse.integrity.router` supplies integrity inspection. `pulse.api.security.require_control_api_key` protects mutations. The relevant operational fact is that `src/api.ts`/`api/integrity.ts` do not attach API-key/Bearer authorization, so enabling control authentication requires an integration decision before browser controls can work in that posture.

## Configuration reference

Only `.env.example` should be copied/read for configuration guidance. It exposes no real secret values. Notable settings read by `Settings` are `PULSE_ENV`, host/port, transport mode, Kafka bootstrap list, Flink URL/requirement, SIA WAL path, CORS origins, control auth/key, max SSE listeners, and optional Groq configuration. `GROQ_API_KEY` is optional; the code can run deterministically without it, and no active caller invokes `GroqRaceAnalyst`.

## Infrastructure reality

`docker-compose.kafka.yml` provisions three KRaft Kafka brokers, Kafka UI, a Flink job manager, and a Flink task manager. `FlinkStreamManager` submits/checks the SQL normalizer. The compose file does **not** define a backend or frontend service, so those are launched outside that compose topology. The backend `Dockerfile` is present but must be evaluated in the chosen build context because SIA is a sibling package.

| Decision | Implemented position | Alternative under different requirements |
|---|---|---|
| Kafka rather than direct process calls | Brokered raw/normalised transport with partitioning, DLQ and manual commit paths | A synchronous queue/HTTP pipeline is simpler for single-process demos without recovery goals |
| Flink rather than only Python normalisation | External SQL normalisation/dedup path for Kafka mode; Python fallback keeps local operation viable | A single Python stream processor is suitable when cluster operation is unjustified |
| SQLite WAL ledgers | Local durable SIA and consumer-idempotency state | Postgres/object storage becomes appropriate for multi-host/write scaling and operational backup requirements |
| React client separate from FastAPI | Independent development/build and operational cockpit | Server-rendered UI suits a smaller surface with no continuous interactive visualisation |

These are inferred architectural justifications unless a contemporaneous document explicitly says otherwise. The source and test evidence establish the selected mechanism, not a complete recorded alternatives study.
