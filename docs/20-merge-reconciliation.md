# 20 — Merge Reconciliation (local agentic work + audit remediation)

> **Status.** Written on 2026-12-10. Records how two lines of history were joined and every decision taken while resolving conflicts. Evidence tags as in [00-README.md](00-README.md).

---

## 1. What was merged

| Line | Head | Commits not in the other line | Content |
|---|---|---|---|
| Local `main` | `517c525` | 20 | Agentic transformation phases 1–14: Race Analyst ("Ask PULSE"), Pydantic AI engine, agentic benchmark v1.1, memory bounds, generational dedup, checkpoint sync, online pace intervals |
| `origin/main` | `51e779f` (PR #5, `fix/audit-remediation`) | 24 | Audit remediation: shared `PaceTyreModel`, Agents v2 (LangGraph), real-race captures, typed findings, computed coverage, event-time race state in Flink, routing module, Kafka resilience profile |

The result is a normal merge commit with both parents. Nothing published was rewritten or force-pushed, so a push of local `main` is a fast-forward of `origin/main` [History].

---

## 2. Decisions, file by file

### 2.1 Configuration and deployment

| File | Decision | Why |
|---|---|---|
| `.env.example`, `main/backend/.env.example` | Union: remote "names only" header, then local Race Analyst block, then Agents v2 Groq keys | Both layers read different variables |
| `docker-compose.kafka.yml` | Remote version | It is a superset: 1-broker default plus a `resilience` profile with 3 brokers |
| `main/backend/Dockerfile` | Remote repo-root layout plus local `ARG WITH_LLM=0` and optional `pip install ".[llm]"` | The image stays small unless the Analyst LLM engine is wanted |
| `pulse/config.py` | Local LLM/analyst settings kept alongside remote settings | Required by `pulse/analyst/` |

### 2.2 Streaming and topics

| File | Decision |
|---|---|
| `pulse/topics.py` | Remote version: delegates to `pulse/routing.py::raw_topic_for_event`, which already routes local `PIT_SPEED` and `SPEED_TRAP` |
| `pulse/stream/normalizer.py` | **Union.** Remote race-state timeline (`race_state_at`, used for event-time stamping) plus local per-session generational dedup (`MAX_LIVE_SESSIONS=4`, `N_CLOSED_SESSIONS=2`, `MAX_EVENTS_PER_SESSION=250 000`, blake2b digests, `close_session`). Reset clears both |
| `pulse/replay/controller.py` | Both constants: `MAX_CHECKPOINT_SESSIONS=4` (local) and `MAX_GAP_MS=2500` (remote) |
| `pulse/stream/flink/client.py` | Remote (`settings.container_prefix`) |
| `pulse/main.py` | Remote `PaceTyreModel` wiring; reset hook closes the session in the normalizer **and** resets Agents v2; session-close hooks for normalizer and fusion |

### 2.3 Models and agents

| File | Decision |
|---|---|
| `pulse/analytics/pace_and_tyre.py` | Union of constructor parameters (local online calibration window; remote conformal intervals and stint/session error lists) and of `PitWindowStrategySimulator` (local LRU session order; remote circuit priors and `record_stop_loss`) |
| `pulse/analytics/pace_tyre_model.py` (remote, new) | Four local fixes ported in: leader (position 1) clears the remembered interval; an unparseable interval clears it; `tyre_age` passed to `predict_baseline`; pit laps not fed to the pace model |
| `pulse/agents/vehicle_response.py`, `tyre_strategy.py` | Remote structure (shared model) plus local disposition reasons (`SESSION_METADATA`, `NEUTRALISATION_STATE_UPDATE`, `PIT_STATE_UPDATE`, …), `SAFETY_CAR_ENDED` handling, interval-status tracking and `evidence_lap_range` |
| `pulse/agents/fusion.py` | Local single-file design (scope-indexed alert index, re-evaluation after alerts, `close_session`) plus every remote fix: typed results (CH-20), computed data coverage (P-6), bounded evidence refs (`MAX_EVIDENCE_REFS=64`, P-10), signed pace gain (P-4), no silent defaults, lineage-aware corroboration, immutable revisions via `mark_superseded` |
| `pulse/state/store.py` | Superseded assessments are replaced by a frozen copy instead of being mutated |

**Per-chain versioning.** Local fusion kept one version counter per driver; remote fusion published a provisional strategy v1. Merged rule: a driver has two independent chains, `PACE` (pace deviation, vehicle anomaly) and `STRATEGY` (everything else). Each chain has its own head and version (`impact-{session}-{driver}-{chain}-v{n}`); a new revision supersedes only its own chain's head. No provisional v1 is published. `tests/test_fusion.py` was updated to versions 1 and 2 [Code].

### 2.4 Integrity and sessions

| File | Decision |
|---|---|
| `pulse/integrity/contracts.py` | Remote comments; **all freshness maps empty, weather included**. Local evidence showed freshness windows produced false `DEGRADED` states on replay because envelope ingest time is not event time. `tests/test_contract_fit.py` asserts this |
| `pulse/sessions/registry.py` | Remote manifest-driven provenance plus local `declared_source_origins`: Monaco sim → `PULSE_SIMULATOR`; built captures → `F1_FOM_TIMING`; no-data session → none |
| Tests of integrity semantics | Rewritten for remote semantics: `SIMULATED` interpretation is graded `SUSPECT`; end-of-lap position is judged per driver-lap from `LAP_COMPLETED`, not `POSITION_UPDATE` |

### 2.5 LLM layer

Both LLM clients were kept (see [19](19-agentic-ai-layer.md) §4). The two router classes had the same module name, so the remote `GroqRouter` moved to `pulse/llm/groq_router.py`; the local `LLMRouter` stays in `pulse/llm/router.py`. Imports in `pulse/llm/client.py` and `tests/test_llm_router.py` follow.

### 2.6 Frontend

`App.tsx` uses the remote `applyAssessment`; `EvidenceDrawer.tsx` shows local confidence basis, coverage and integrity reasons plus the remote conflicts line; `snapshot.ts` maps the extra uncertainty fields; CSS is the union.

### 2.7 Pre-existing defect fixed

`pulse/analyst/verify/grounding.py` began with a stray "x\`" committed in `517c525`. It made every analyst import fail. Removed.

### 2.8 Captures

The remote line replaced synthetic captures with captures rebuilt from public race data (OpenF1, FastF1, Jolpica) plus labelled `CALIBRE_SIM` channels. `envelopes.jsonl` files are no longer committed; `main/scripts/build_captures.py` rebuilds them into each capture folder (and caches downloads under `data/cache`). **Run it once after cloning**, or tests that replay a capture fail with missing files.

### 2.9 Fixes found by running the merged suite

| Defect | Cause | Fix |
|---|---|---|
| 36 analyst and Phase 13 benchmark tests failed (`NO_DATA`) | They were written against the first 9 000 events of the old LAB (synthetic) Las Vegas capture. The rebuilt capture is the real race, where Norris crashes on lap 2, so "compare Verstappen and Norris" correctly abstains | That 9 000-event prefix is kept as a labelled-synthetic test fixture, `main/backend/tests/fixtures/lv2023_lab_prefix9000.jsonl.gz` (240 KB), loaded by `tests/analyst_fixtures.py` and `test_analyst_api.py`. Frozen benchmark fixtures and their SHA-256 pins are unchanged |
| `PACE_DEVIATION` results lacked `interval_status` | Lost when `vehicle_response.py` took the remote structure | Restored in the result dict (the analyst's `pace_rows` reads it) |
| `test_vehicle_response_p1_parity_and_calibrated_emission_transition` | Pre-existing on local `main`: 22 laps cannot supply the 19 calibration samples needed; its access stub was out of date | Run to lap 29; stub brought up to the `AnalystDataAccess` interface |

`tests/test_kafka_integration_t1_t10.py` was deleted by the remote line (replaced by `test_kafka_integration.py`, which stops and starts Docker containers and should be run only on purpose).

---

## 3. Verification

See the merge commit message for the final counts. Run on Windows 11, Python 3.12, isolated venv with `.[llm,dev]`, captures rebuilt, Kafka integration file excluded:

```powershell
cd main\backend; python -m pytest -q --ignore=tests/test_kafka_integration.py
```

Known failures that exist on both parents (not merge-induced) are Kafka/Flink tests that need a running cluster.

---

## 4. Older statements this merge supersedes

| Where | Old statement | Now |
|---|---|---|
| [01](01-project-overview.md) §5.3, [17](17-limitations-gaps-and-open-questions.md) | Groq/LLM configured but never called | Two LLM layers call Groq when enabled ([19](19-agentic-ai-layer.md)); neither can change trusted state |
| [01](01-project-overview.md), [11](11-data-captures-and-circuits.md) | All captures synthetic or lab-composed | Captures are rebuilt from real races plus labelled simulator channels |
| [05](05-streaming-pipeline.md) | Flink only routes | Flink also stamps event-time race state (K5) |
| [06](06-pulse-agents-and-fusion.md) §7, §10 | A3 and A4 each keep their own pace model; the routing gap | One shared `PaceTyreModel` observes each lap once; fusion counts corroboration by model lineage |
| [12](12-testing-validation-benchmarks.md) | 288 test functions | 68 backend test files, 8 SIA, 4 CALIBRE; counts in the merge commit |
