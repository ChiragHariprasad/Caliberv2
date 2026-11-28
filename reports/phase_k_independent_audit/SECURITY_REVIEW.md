# Phase K Independent Security Review (Workstream E)

**Audit Target:** `E:\Caliberv2` · Branch `pulse-phase-j-rc` · Commit `fbc05d3`  
**Audit Posture:** Audit-only inspection, existing security pytest suite, live local Uvicorn HTTP/SSE/startup-fail-closed probing (`PULSE_TRANSPORT_MODE=MEMORY`, ephemeral free port, isolated temp SQLite WAL), and infrastructure/storage posture verification. Zero `.env` secrets were read, logged, or copied.  
**Supporting Artifacts:**
- [`logs/security_tests.log`](logs/security_tests.log) — `pytest backend\tests\test_phase_j_security.py -v --tb=short` (`3 passed, 0 failed, 0 skipped` in `5.62s`)
- [`logs/security_live_probe.log`](logs/security_live_probe.log) — Independent live Uvicorn (`127.0.0.1:49802`) + 7 startup fail-closed subprocesses + runtime `503` probe
- [`logs/security_infra_checks.log`](logs/security_infra_checks.log) — `data/sia_ledger.sqlite` Windows ACLs, `.gitignore` `.env` rules, `docker-compose.kafka.yml` listener map, and unimplemented auth/TLS grep

---

## 1. Executive Summary & Claim Verdict Register (`SEC-001`..`SEC-007`)

PULSE's Phase J security hardening implements **fail-closed single-key perimeter controls** suitable for local single-user research (`127.0.0.1` default) and controlled shared demonstrations behind an external TLS-terminating reverse proxy (`PULSE_ENV=shared-demo` or `PULSE_REQUIRE_CONTROL_AUTH=true` with a `>=16`-char key). All seven claims `SEC-001..SEC-007` are **REPRODUCED** (High confidence), with important implementation nuances and non-production boundaries documented below:

1. **401 vs 403:** All `10` distinct `POST` control mutators reject missing and invalid keys exclusively with **HTTP `401 Unauthorized`** (`backend/pulse/api/security.py:34-35`), never `403 Forbidden` (contrary to the looser `(401/403)` phrasing in `docs/validation/VALIDATION_AND_BENCHMARKS.md:101`).
2. **Test Suite Route Coverage Gap:** `backend/tests/test_phase_j_security.py:107-118` duplicates `POST /api/replay/pause` (lines 110 & 115) and omits `POST /api/replay/{action}` (`backend/pulse/api/router.py:482`). Our independent live Uvicorn probe tested all **10 distinct** `POST` endpoints (including `POST /api/replay/restart`) and verified `401` rejection and `200` acceptance with both `X-PULSE-API-Key` and `Authorization: Bearer`.
3. **Unauthenticated Reads, SSE & Frontend Header Gap:** All `GET` endpoints and `GET /api/stream` remain unauthenticated in `shared-demo` mode, and `frontend/src/api.ts:33-52` + `frontend/src/api/integrity.ts:145-157` do not attach `X-PULSE-API-Key` or `Authorization` headers on `POST` calls.
4. **Unencrypted Storage & Plaintext Cluster:** Both SQLite WAL stores (`data/sia_ledger.sqlite`, `data/pulse_verdicts.sqlite`) are unencrypted (`'SQLite format 3\x00'`), `data/sia_ledger.sqlite` inherits permissive Windows ACLs (`NT AUTHORITY\Authenticated Users:(I)(M)`), and `docker-compose.kafka.yml` runs Kafka (`19092-19094`), `kafka-ui` (`8080`), and Flink REST (`8081`) strictly over unauthenticated `PLAINTEXT` / `http://`.

| Claim ID | Original Claim | Expected Result | Observed Result | Verdict | Confidence |
|---|---|---|---|---|---|
| **SEC-001** | Fail-closed configuration validation | Rejects missing/short/placeholder keys, `*` CORS, external default CORS | `3/3` pytest pass + `7/7` live `uvicorn` boots exited `1` with `ValueError: Security configuration error: ...` | **REPRODUCED** | High |
| **SEC-002** | Default loopback binding (`host=127.0.0.1`) | `Settings(_env_file=None).host == "127.0.0.1"` | Verified `host="127.0.0.1"`, `port=8000`, `requires_control_auth=False` | **REPRODUCED** | High |
| **SEC-003** | Mandatory API key for `shared-demo` / external | `>=16`-char non-placeholder key required; enforces on all 10 `POST` mutators | Startup fails without valid key; all `10` distinct `POST` routes return `401` (missing/bad) and `200` (valid header/Bearer) | **REPRODUCED** *(401 only, never 403)* | High |
| **SEC-004** | CORS allowlist (no wildcard `*`) | `*` raises startup error; untrusted origins get no ACAO header | `*` raises `ValueError`; live `OPTIONS`/`GET` allow `https://trusted.pulse.edu` and omit ACAO for `https://attacker.example` | **REPRODUCED** | High |
| **SEC-005** | Atomic 64-listener SSE limit (`HTTP 429`) | `try_add_listener(64)` returns `429` at cap, releases on disconnect | Live server accepted `64` concurrent `/api/stream` sockets, returned `429` on `65th`, and `200` after closing `1` | **REPRODUCED** *(single-worker asyncio scope)* | High |
| **SEC-006** | HTTP `503` fail-closed when runtime key blank | Returns `503` if `requires_control_auth=True` and key blank | Verified `503` (`"Control plane unavailable: authentication required but no control API key is configured"`) | **REPRODUCED** | High |
| **SEC-007** | Multi-tenant OIDC/RBAC/TLS/encrypted WAL unimplemented | Documented as not implemented (`CURRENT_ARCHITECTURE.md:175`) | Confirmed absent across codebase via `git grep`; Kafka `PLAINTEXT`, SQLite unencrypted | **REPRODUCED** | High |

---

## 2. Detailed Verification Findings

### 2.1 Startup Fail-Closed Validation & Default Binding (`SEC-001`, `SEC-002`, `SEC-004`)
- **Code Inspection:** `Settings` in [`backend/pulse/config.py`](../../backend/pulse/config.py#L15-L152) defaults to `env="development"`, `host="127.0.0.1"`, `port=8000`, `transport_mode="KAFKA"`, `require_control_auth=False`, `cors_origins=DEFAULT_LOCAL_CORS_ORIGINS` (`http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000`), and `max_sse_listeners=64`.
- `Settings.requires_control_auth` (`config.py:112-113`) evaluates `True` whenever `require_control_auth` is `True`, `env` is outside `_LOCAL_DEV_ENVS` (`{"development", "dev", "local", "test"}`), or `host` is outside `_LOOPBACK_HOSTS` (`{"127.0.0.1", "localhost", "::1"}`).
- `validate_security_posture()` is invoked at three entry points in [`backend/pulse/main.py`](../../backend/pulse/main.py): `lifespan()` (line 48), `create_app()` (line 385), and `__main__` (line 422).
- **Live Reproduction (`logs/security_live_probe.log`):**
  1. `Settings(_env_file=None)` confirmed code defaults (`host="127.0.0.1"`, `port=8000`, `max_sse_listeners=64`, `requires_control_auth=False`) without reading `.env`.
  2. Seven isolated `python -m uvicorn pulse.main:app` subprocess boots were tested with neutralized `.env` overrides (`PULSE_TRANSPORT_MODE=MEMORY`, temp SQLite WAL). All 7 exited with `returncode=1` and `ValueError: Security configuration error: ...` prior to serving traffic:
     - `shared_demo_empty_key` (`PULSE_ENV=shared-demo`, blank key)
     - `require_auth_placeholder_key` (`PULSE_REQUIRE_CONTROL_AUTH=true`, key=`"changeme"`)
     - `require_auth_short_key` (`PULSE_REQUIRE_CONTROL_AUTH=true`, key=`"short-key"`)
     - `non_loopback_empty_key` (`PULSE_HOST=0.0.0.0`, blank key)
     - `non_loopback_default_local_cors` (`PULSE_HOST=0.0.0.0`, default local CORS string)
     - `production_localhost_cors` (`PULSE_ENV=production`, `http://localhost:5173`)
     - `wildcard_cors` (`PULSE_ENV=shared-demo`, `PULSE_CORS_ORIGINS="*"`)
- **Source Nuances:**
  - `_WEAK_API_KEYS` (`config.py:12`: `{"changeme", "default", "secret", "password", "test", "pulse", "demo", "dev-key"}`) performs exact lowercase string equality (`config.py:131`). All 8 strings already fail the `len(key) < 16` check, whereas weak >=16-char strings such as `"changeme12345678"` or `"aaaaaaaaaaaaaaaa"` would satisfy `validate_security_posture()`.
  - `shared-demo` is not in `_EXTERNAL_ENVS` (`{"production", "prod", "staging", "external"}`), so `PULSE_ENV=shared-demo` on `host=127.0.0.1` permits localhost CORS origins (intended for reverse-proxied local demos), whereas `host=0.0.0.0` blocks `DEFAULT_LOCAL_CORS_ORIGINS` (`config.py:137-142`).
  - `Settings` sets `env_file=(".env", "../.env")` (`config.py:19`), while `.gitignore` (lines 29–33) excludes `.env`, `.env.*`, `.env.local`, and `*.env`, committing only `.env.example` with empty secret placeholders (`GROQ_API_KEY=`, `PULSE_API_KEY=`).

### 2.2 Control-Plane Authentication & HTTP `401` vs `503` (`SEC-003`, `SEC-006`)
- **Code Inspection:** [`require_control_api_key`](../../backend/pulse/api/security.py#L10-L35) checks `settings.control_api_key.strip()`:
  - If empty and `settings.requires_control_auth` is `True`: raises **`HTTP 503`** (`"Control plane unavailable: authentication required but no control API key is configured"`).
  - If empty and `requires_control_auth` is `False` (local loopback dev mode): permits request.
  - Otherwise extracts `X-PULSE-API-Key` or `Authorization: Bearer <token>` and validates via `secrets.compare_digest(provided, expected)`, raising **`HTTP 401`** on mismatch or omission.
- **All 10 Distinct `POST` Mutators Verified Live (`127.0.0.1:49802`, `PULSE_ENV=shared-demo`):**
  Every `POST` route across `api/router.py` and `integrity/router.py` carries `dependencies=[Depends(require_control_api_key)]`:
  1. `POST /api/sessions/select` (`router.py:414`)
  2. `POST /api/replay/start` (`router.py:441`)
  3. `POST /api/replay/pause` (`router.py:448`)
  4. `POST /api/replay/resume` (`router.py:454`)
  5. `POST /api/replay/reset` (`router.py:460`)
  6. `POST /api/replay/seek` (`router.py:466`)
  7. `POST /api/replay/speed` (`router.py:476`)
  8. `POST /api/replay/{action}` (`router.py:482`, tested live as `POST /api/replay/restart`)
  9. `POST /api/runs/{run_id}/controls` (`router.py:518`, tested live as `POST /api/runs/run-audit/controls`)
  10. `POST /api/integrity/lab-scenario` (`integrity/router.py:166`)
  - Across all 10 routes: missing key -> `401`, invalid `X-PULSE-API-Key` -> `401`, invalid `Authorization: Bearer` -> `401`, valid `X-PULSE-API-Key` -> `200`, valid `Authorization: Bearer` -> `200`. Read-only `GET /api/health`, `/api/integrity/summary`, `/api/sessions` returned `200` without authentication.
- **Runtime `503` Fail-Closed Verification:** After startup with a valid key in `shared-demo` mode, clearing `PULSE_API_KEY` and `get_settings.cache_clear()` caused `POST /api/replay/pause` to return **`503`** (`logs/security_live_probe.log:245-251`). In an unmodified live `uvicorn` process, `@lru_cache` (`config.py:150`) caches `Settings` at boot, so external HTTP clients cannot clear the runtime key; this branch acts as defense-in-depth against runtime reload/cache-clear misconfigurations.
- **Client Integration Gap:** [`frontend/src/api.ts`](../../frontend/src/api.ts#L33-L52) (`postJson`) and [`frontend/src/api/integrity.ts`](../../frontend/src/api/integrity.ts#L145-L157) (`runLabScenario`) send only `Content-Type` and `Accept` headers. In `shared-demo` / auth-required mode without an auth-injecting reverse proxy, browser mutations fail with `401`.

### 2.3 CORS Allowlist, Session Isolation (`404`/`409`/`422`), and SSE Cap (`SEC-004`, `SEC-005`)
- **CORS (`main.py:393-399`, `logs/security_live_probe.log:189-196`):** Configured with `allow_origins=settings.cors_origin_list`, `allow_credentials=True`, `allow_methods=["GET", "POST", "OPTIONS"]`, `allow_headers=["Authorization", "Content-Type", "X-PULSE-API-Key", "Last-Event-ID"]`. Live `OPTIONS` preflight for `https://trusted.pulse.edu` returned `200` with `access-control-allow-origin: https://trusted.pulse.edu`; `OPTIONS` for `https://attacker.example` returned `400` with no ACAO header; `GET /api/health` with `Origin: https://attacker.example` returned `200` with no ACAO header.
- **Session Isolation & Input Validation (`router.py:31-32, 135-207, 414-429`, `logs/security_live_probe.log:197-230`):**
  - Scoped routes (`/api/sessions/{session_id}/{drivers,timeline,track,strategy,assessments}`) returned `200` for active `f1-2026-monaco-sim`, **`409`** for inactive registered `f1-2023-silverstone-race`, and **`404`** for `nonexistent_session_xyz`.
  - `POST /api/sessions/select` validates `SessionSelectPayload.session_id` against `r"^[a-zA-Z0-9._-]{1,80}$"` (`router.py:32`), returning **`422`** for `"../../etc/passwd"` and **`404`** for `"nonexistent_session_xyz"`. `POST /api/replay/speed` returned **`422`** for `99.0` (`ge=0.1, le=20.0`).
  - *Minor scoping notes:* `POST /api/runs/{run_id}/controls` (`router.py:518-521`) accepts any `run_id` string without matching `ReplayController.run_id`, and `GET /api/runs/{run_id}` / `GET /api/pipeline/verification-runs/{run_id}` (`router.py:129-132, 368-382`) fall back to the active/first report on unrecognized IDs.
- **SSE 64-Listener Cap (`store.py:56, 407-419`, `router.py:524-580`, `logs/security_live_probe.log:231-236`):**
  - Opening **64 concurrent TCP streaming requests** to `GET /api/stream` succeeded; the **65th** immediately received **`HTTP 429`** (`{"detail":"Maximum concurrent SSE stream connections reached"}`); closing 1 client freed capacity (`finally: store.remove_listener(queue)`), after which the next `GET /api/stream?limit=1` returned `200`.
  - Atomicity relies on single-process `asyncio` cooperative scheduling (no `await` between length check and `append` in `try_add_listener`). Scaling `uvicorn` to `--workers N > 1` would grant `64 * N` listeners per host because `_listeners` is process-local.
  - Note that `GET /api/stream` is unauthenticated in `shared-demo` mode.

### 2.4 Data-at-Rest, File Permissions, Kafka/Flink `PLAINTEXT` & Unimplemented Enterprise Controls (`SEC-007`)
- **SQLite WAL Storage & File Permissions (`sia_core_v3/sia_core/wal.py:37-45`, `backend/pulse/stream/kafka_io.py:735-758`, `logs/security_live_probe.log:237-243`, `logs/security_infra_checks.log`):**
  - Both `SIAWALStore` (`data/sia_ledger.sqlite`) and `IdempotentVerdictSink` (`data/pulse_verdicts.sqlite`) use standard `sqlite3.connect` with `PRAGMA journal_mode=WAL` and `PRAGMA synchronous=NORMAL`.
  - Live probe confirmed `live_probe_sia.sqlite` starts with `'SQLite format 3\x00'` (unencrypted plaintext SQLite; no SQLCipher or column encryption).
  - Neither store applies restrictive permissions (`os.chmod(0o600)` or Windows ACL stripping). On Windows host `E:\Caliberv2`, tracked `data/sia_ledger.sqlite` (`471,040` bytes) carries inherited ACLs `NT AUTHORITY\Authenticated Users:(I)(M)` (modify) and `BUILTIN\Users:(I)(RX)` (read/execute), exposing ledger records to any authenticated local OS user. Moreover, `data/sia_ledger.sqlite` is git-tracked (`git ls-files data/`).
- **Docker Compose Kafka & Flink Exposure (`docker-compose.kafka.yml`, `backend/pulse/stream/flink/client.py`, `logs/security_infra_checks.log`):**
  - `docker-compose.kafka.yml:7` configures `KAFKA_LISTENER_SECURITY_PROTOCOL_MAP: "CONTROLLER:PLAINTEXT,INTERNAL:PLAINTEXT,EXTERNAL:PLAINTEXT"`, exposing `19092..19094` (`kafka-1..3`), `8080` (`kafka-ui`), and `8081` (`flink-jobmanager` REST) without SASL, SSL/TLS, mTLS, or HTTP authentication. `KafkaBroker` (`kafka_client.py`) and `CalibreProducer`/`CalibreConsumer` (`kafka_io.py`) pass no `security.protocol`/`ssl.*`/`sasl.*` options. `FlinkClient` (`flink/client.py:33-155`) uses unauthenticated `http://` REST calls and `docker cp`/`docker exec` subprocess invocations.
- **External LLM & Internal Pickle Boundaries:**
  - `GroqRaceAnalyst` (`backend/pulse/intelligence/groq_client.py:19-30, 114-120`) reads optional `PULSE_GROQ_API_KEY`/`GROQ_API_KEY`, sets `_auth_failed=True` on `401` without logging keys, and falls back deterministically (`PULSE_GROQ_ENABLED=false` disables it cleanly).
  - `StateStore.export_checkpoint()` / `restore_checkpoint()` (`store.py:565-629`) and `IntegrityEngine.export_state()` / `restore_state()` (`engine.py:60-102`) serialize in-memory `bytes` blobs via `pickle`. No network/HTTP endpoint accepts pickled bytes from clients, keeping this strictly inside process memory.
- **Unimplemented Production Controls (`SEC-007`):** Codebase search confirmed zero OIDC/OAuth2/JWT/SAML authentication, zero RBAC/multi-tenant isolation, zero Kafka SASL/TLS/mTLS, and zero encrypted SQLite WAL (`logs/security_infra_checks.log`), matching the explicit non-production disclosures in `CURRENT_ARCHITECTURE.md:175` and `VALIDATION_AND_BENCHMARKS.md:152`.
