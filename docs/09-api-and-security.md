# 09 — API and Security

> **Terms.** *REST*: request/response HTTP endpoints. *SSE (Server-Sent Events)*: a long-lived HTTP response through which the server pushes text events to the browser; the browser's `EventSource` reconnects automatically and can resume with the `Last-Event-ID` header. *CORS*: browser rule deciding which web origins may call the API. *Fail-closed*: when configuration is unsafe, refuse to run rather than run insecurely.

---

## 1. What it is and why it exists

The FastAPI application exposes the in-memory state, agent transparency data, integrity verdicts, replay/live controls and a push stream to the React cockpit [Code: `main/backend/pulse/main.py::create_app`, `api/router.py`, `integrity/router.py`]. Security controls were added late (E6–E7) after an audit found wildcard CORS and unauthenticated control endpoints [History: `a24ff6c`, `148a6b5`; Doc: PULSE-ADR-014].

---

## 2. Endpoint inventory

### 2.1 Read endpoints (GET, unauthenticated)

| Group | Endpoints | Source |
|---|---|---|
| Root | `/` (name, version, docs URL) | `main.py` |
| State | `/api/health`, `/api/session`, `/api/drivers`, `/api/timeline`, `/api/assessments?driver_number=`, `/api/assessments/{id}`, `/api/findings?agent_id=&finding_type=`, `/api/findings/{id}`, `/api/strategy`, `/api/track`, `/api/race-control`, `/api/telemetry/{driver}`, `/api/snapshot`, `/api/operations` | `StateStore` |
| Agents | `/api/agents`, `/api/agents/metrics` | agent metrics |
| Sessions | `/api/sessions`, `/api/sessions/{id}`, `/api/sessions/{id}/metadata`, `/api/sessions/{id}/{drivers, drivers/{n}, timeline, track, strategy, assessments}` (409 if not the active session) | registry |
| Runs | `/api/runs`, `/api/runs/{id}` (simulator run record) | `ScenarioRunner` |
| Circuits | `/api/circuits`, `/api/circuit/{id}` | circuit catalogue |
| Pipeline | `/api/pipeline/status` (Kafka, Flink, agents), `/api/pipeline/verification-runs`, `/api/pipeline/verification-runs/{id}`, `/api/pipeline/lineage` (read JSON reports from `reports/` relative to the working directory) | router |
| Replay / live | `/api/replay/status`, `/api/live/status`, `/api/live/state` | controller, live service |
| Integrity | `/api/integrity/{summary, ledger, contracts, decisions, verdicts, verdicts/{id}, verdicts/{id}/history, verdicts/{id}/explain, verdicts/{id}/as-of, verify, quarantine}` | Agent 06 |
| Stream | `/api/stream` (SSE) | store |

### 2.2 Control endpoints (POST, protected by the API-key dependency)

`/api/sessions/select`, `/api/live/start`, `/api/live/stop`, `/api/replay/start`, `/api/replay/pause`, `/api/replay/resume`, `/api/replay/reset`, `/api/replay/seek`, `/api/replay/speed`, `/api/replay/{action}` (generic), `/api/runs/{run_id}/controls` (forwards to the replay action despite its name), `/api/integrity/lab-scenario` — **12 route patterns** [Code]. (Older documents say 13.) Inputs are validated: session IDs must match `^[a-zA-Z0-9._-]{1,80}$`; speeds 0.1–20; seek targets ≥ 0; live protocol `auto|core|legacy` [Code: router models].

Selecting the live session (`f1-live-current`) immediately starts an outbound connection to `livetiming.formula1.com` [Code: `select_session`].

---

## 3. The SSE stream

```mermaid
sequenceDiagram
    participant B as Browser EventSource
    participant R as GET /api/stream
    participant S as StateStore
    B->>R: connect, optional Last-Event-ID
    R->>S: try_add_listener max 64
    alt more than 64 listeners
        R-->>B: HTTP 429
    else accepted
        R-->>B: event snapshot with full state
        R-->>B: buffered events after Last-Event-ID, up to 500 kept
        loop until disconnect
            S-->>R: typed update from queue
            R-->>B: id, event type, JSON data
            R-->>B: heartbeat after 2 s idle
        end
    end
```

*Figure 1 — SSE session.* **How to read it:** each connection gets its own bounded queue (2,000 entries; when full the oldest entry is dropped). Every message has a monotonically increasing ID `sse-evt-N`, so a reconnecting client can ask for what it missed, as long as it is within the last 500 events [Code: `state/store.py`, `api/router.py::event_stream`].

Event types: `snapshot`, `heartbeat`, `SESSION_STATE_UPDATED`, `DRIVER_STATE_UPDATED`, `TELEMETRY_UPDATED`, `TRACK_STATE_UPDATED`, `RACE_CONTROL_UPDATED`, `AGENT_FINDING_UPDATED`, `AGENT_STATUS_UPDATED`, `IMPACT_ASSESSMENT_UPDATED`, `REPLAY_STATUS_UPDATED`, `PIPELINE_METRICS_UPDATED`, `INTEGRITY_STATE_UPDATED`, `LIVE_TIMING_UPDATED`, plus legacy `event`, `finding`, `assessment`, `entry_list`. Driver/session updates are paced to at most every 0.5 s unless the event is a priority type (lap completed, VSC, SC, pit, retirement…) [Code].

---

## 4. Security model

### 4.1 Configuration rules (checked at start-up)

`Settings.validate_security_posture()` runs in `create_app()`, in the lifespan, and in `__main__` [Code: `config.py`, `main.py`]:

| Rule | Effect |
|---|---|
| CORS list contains `*` or is empty | start-up error |
| *Authentication required* = `PULSE_REQUIRE_CONTROL_AUTH=true` **or** `PULSE_ENV` not in {development, dev, local, test} **or** host not loopback | then an API key must be set, ≥ 16 characters, not a known placeholder (`changeme`, `secret`, `password`, `test`, `pulse`, `demo`, `dev-key`, `default`) |
| External env (`production`, `prod`, `staging`, `external`) or non-loopback host | CORS must not be the default localhost list |
| External env | localhost origins forbidden |

### 4.2 Request-time check

`require_control_api_key` accepts `X-PULSE-API-Key: <key>` or `Authorization: Bearer <key>`, compares in constant time, returns **401** on mismatch and **503** if authentication is required but no key is configured. With no key on a loopback development setup, requests pass [Code: `api/security.py`].

```mermaid
flowchart TB
    A["POST control request"] --> B{"API key configured?"}
    B -- no --> C{"Auth required by posture?"}
    C -- yes --> D["503 control plane unavailable"]
    C -- no --> E["allow - local development"]
    B -- yes --> F{"Header or Bearer matches?"}
    F -- no --> G["401 unauthorized"]
    F -- yes --> H["allow"]
```

*Figure 2 — Control-plane decision.* **How to read it:** follow the questions from the top; only two paths reach "allow".

### 4.3 What is not protected

- All GET endpoints and the SSE stream (including integrity verdicts and evidence) are open to any client that can reach the port [Code].
- There is one shared symmetric key, no users or roles, no rate limiting, no TLS termination in the app (expected from a reverse proxy) [Code; Doc: CURRENT_ARCHITECTURE security table].
- The React client's `postJson` sends **no API key**, so in any configuration that requires authentication the UI's controls fail [Code: `main/frontend/src/api.ts`].
- Kafka listeners are `PLAINTEXT`; SQLite files are unencrypted [Code: `docker-compose.kafka.yml`, `wal.py`].
- Replay checkpoints use Python `pickle`; they are created and consumed in-process only, which is safe, but must never be loaded from external input [Code: `state/store.py`; Inferred].
- Live mode makes outbound requests to a third-party endpoint on demand.

### 4.4 CORS and headers

Allowed methods GET, POST, OPTIONS; headers `Authorization`, `Content-Type`, `X-PULSE-API-Key`, `Last-Event-ID`; credentials allowed; origins from `PULSE_CORS_ORIGINS` (default `http://localhost:5173`, `http://127.0.0.1:5173`, `http://localhost:3000`) [Code: `main.py`, `config.py`].

---

## 5. Evidence

Tests: `test_api.py` (13), `test_phase_j_security.py` (fail-closed shared-demo and external postures, key enforcement on mutations, CORS allowlist, session isolation, SSE limits), `test_phase10_audit_regressions.py` (route de-duplication, validation), `test_phase4_2_streaming.py` (SSE sequence, resume buffer, typed events), `test_phase6_replay_and_api_isolation.py` [Code]. The Phase K security review notes that one test duplicates `/pause` and omits the generic `/replay/{action}` route (DEF-10) [Doc].

## 6. Limitations

Summarised above; see also [17](17-limitations-gaps-and-open-questions.md). The code's own positioning: suitable for local single-user research and controlled demonstrations, "explicitly not production multi-tenant ready" [Doc: CURRENT_ARCHITECTURE].
