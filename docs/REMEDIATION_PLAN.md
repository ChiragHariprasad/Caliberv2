# Remediation plan (from `docs/AUDIT_OPUS.md`)

Branch: `fix/audit-remediation` (local only, never pushed). One phase at a time; after each phase the full suites run and a report is posted, then work waits for "continue".

IDs refer to `docs/AUDIT_OPUS.md`. Every change gets an entry in `docs/REMEDIATION_LOG.md`.

## Ground rules applied throughout
- Bug fix = regression test shown failing before and passing after.
- No test is weakened, deleted or skipped to get green.
- `main/sia_core_v3` stays stdlib-only and deterministic.
- Free sources and tools only (Jolpica, FastF1, OpenF1 historical, GitHub Actions free tier, local Docker). Nothing paid.
- No secrets in output, logs or git. `GROQ_API_KEY` read at runtime with python-dotenv; `.env.example` stays names-only.
- Out of scope: CH-29, CH-31, all patent/IP material, frontend redesign.

## Environment prerequisites (found in Phase 0)
- The cloud sandbox where I build and test cannot reach `api.jolpi.ca`, `livetiming.formula1.com` (FastF1 source), `api.openf1.org` or `api.groq.com` (blocked by its network policy). PyPI and Maven Central are reachable.
- Already available offline: `data/fastf1_cache` (6 races, 2021–22) and `data/openf1_cache` (11 races, 2023–24, with laps, stints, pit, weather, race_control).
- The Groq key exists only in `E:\Caliberv2\.env` on Jatin's machine. Phase 4's one live run must happen either on that machine or after the key is made available to this sandbox without being printed.

## Phase 0: Baseline (done)
| Task | Files |
|---|---|
| Create branch, add audit report | `docs/AUDIT_OPUS.md` |
| Pin FastAPI below 0.137 and add a uv lockfile (CH-23 part 1) | `main/backend/pyproject.toml`, `main/backend/requirements.txt`, `main/backend/requirements.lock` |
| Plan and log | `docs/REMEDIATION_PLAN.md`, `docs/REMEDIATION_LOG.md` |

## Phase 1: Simulation-enriched replay of real races (CH-01 revised, D1)
1. Add `SIMULATED` to `Interpretation`, plus providers `JOLPICA`, `FASTF1`, `OPENF1`, `CALIBRE_SIM`. Files: `pulse/contracts.py`, `pulse/sessions/registry.py`.
2. Loader validator: reject any capture whose regime is simulated/lab while an envelope claims `OBSERVED` from an official provider, and reject `FIA_OFFICIAL_TIMING` from non-official regimes. Regression test against the current captures. Files: `pulse/replay/controller.py`, `tests/test_capture_provenance.py` (new).
3. One re-runnable builder `main/scripts/build_captures.py`:
   - fetch once (rate-limited, cached under `data/cache/`, gitignored) from FastF1/Jolpica/OpenF1 historical;
   - real laps, positions, pits, compounds, stints, race-control (SC/VSC/flags), weather, true race length and season;
   - seeded simulator `pulse/simulator/channels.py` for throttle/brake/speed/gear/rpm/tyre temps, coherent with each driver's real lap time, tyre age/compound, fuel and traffic. The manifest records `simulation_model`, `seed`, params.
   - Reuse existing loaders in `pulse/analytics/baseline_comparison.py` (`load_fastf1_causal_laps`, `load_openf1_causal_laps`) and `scripts/acquire_historical_race.py`.
4. Pick at least 3 races with a real SC and a real VSC (candidates from the caches: 2021 Saudi Arabia, 2021 Abu Dhabi, 2022 Japan, 2023 Australia, 2023 Silverstone, 2024 Monaco/Brazil; to be confirmed by the data).
5. SIA mapping: new origin `S:CALIBRE_SIM` with grade below observed, so simulated values never become HEALTHY official evidence. Document the choice. Files: `pulse/integrity/bridge.py`, `pulse/integrity/contracts.py`, `docs/11-data-captures-and-circuits.md`.
6. Captures leave git: `captures/*/envelopes.jsonl` gitignored and rebuilt by the script. Manifests stay.
7. Report: before/after counts of `interpretation` values per capture.

## Phase 2: Core logic
| ID | Change | Files |
|---|---|---|
| CH-02/03, P-1, P-2 | Per-(driver, chain) versioning `existing+1`; frozen `Assessment`; revisions instead of mutation; full-race golden test (VSC ⇒ PIT_WINDOW assessment per affected driver) | `pulse/agents/fusion.py`, `pulse/contracts.py`, `tests/test_fusion_versioning.py`, `tests/test_golden_race.py` |
| CH-05, P-3 | Integrity findings carry the scope of their own decision; two-driver test | `pulse/integrity/agent.py`, `pulse/integrity/bridge.py`, `tests/test_integrity_attribution.py` |
| CH-08 | Exposure table for every running driver at SC/VSC (gaps, tyre, stint, pit loss, projected rejoin) | `pulse/agents/tyre_strategy.py`, `pulse/agents/event_control.py`, `pulse/analytics/pace_and_tyre.py` |
| CH-09 | Per-circuit pit-loss tables (green / VSC / SC) built from free history; pit-in/out from PIT events; working in-race calibration | `main/scripts/build_pit_loss_tables.py` (new), `pulse/circuits/`, `pulse/analytics/pace_and_tyre.py` |
| CH-10 | One `PaceTyreModel`; fusion counts corroboration by model lineage (origin-closure idea) | `pulse/analytics/pace_and_tyre.py`, `pulse/agents/{vehicle_response,tyre_strategy,fusion}.py` |
| CH-17 | Runtime estimator uses the evaluated interval method, or the real coverage is reported | `pulse/analytics/pace_and_tyre.py` |
| CH-19, P-4..P-6 | Signed deltas; `None`/UNKNOWN instead of silent defaults; computed `data_coverage` | `fusion.py`, `event_control.py`, `vehicle_response.py`, `tyre_strategy.py` |
| CH-20 | Typed Pydantic model per finding type | `pulse/contracts.py` (or `pulse/findings.py`), all agents |
| P-10, P-12 | Bounded `_seen_events` and `evidence_refs`; replay compression reported in status | `pulse/stream/normalizer.py`, `fusion.py`, `pulse/replay/controller.py` |
| CH-30, S-3..S-5 | Position cadence vs deadlines; lap_time time class; at least one capture can reach HEALTHY (second origin with declared shared upstream where legitimate) | `pulse/integrity/contracts.py`, `pulse/integrity/bridge.py` |

## Phase 3: Kafka and streaming
| ID | Change | Files |
|---|---|---|
| CH-04, K11 | `ensure_topics` fix; single-source topic catalogue; fail startup on missing topic; test on an empty cluster | `pulse/stream/kafka_client.py`, `pulse/stream/kafka_io.py`, `pulse/topics.py` |
| Topic diet | Remove unused `calibre.*`, `pulse.features.*`, `pulse.ops.*`, unused intelligence topics and `TransactionalProcessor`/`CalibreConsumer`/`UnifiedKafkaBroker`; documented minimal list | `kafka_io.py`, `calibre_core/kafka_io.py`, tests that only covered dead code are migrated, not deleted blindly |
| CH-11, K4 | Key `session:driver`, default partitioner, delete `DriverSlots`; partition count justified from measured throughput | `kafka_client.py`, `kafka_io.py`, `normalizer_job.sql` |
| K5, P-11 | Flink event-time join stamping each driver event with race-control state; same semantics in the Python normalizer; parity test | `normalizer_job.sql`, `pulse/stream/normalizer.py`, `tests/test_normalizer_parity.py` |
| CH-12, K3 | Async produce with bounded in-flight window; local dispatch never waits for acks; re-measure p50/p95 and real-time factor | `kafka_client.py`, `pulse/stream/bus.py`, `scripts/benchmark_*` |
| D7, K7, K8 | At-most-once consumption; per-driver sequence numbers; gap detection → MISSING_DATA atom + `gaps_total` | `pulse/main.py`, `pulse/stream/*`, `pulse/integrity/bridge.py` |
| CH-13 | Fresh groups `earliest`; rebuild agent state from offset 0 on startup; kill-and-restart test | `pulse/main.py`, `tests/test_restart_rebuild.py` |
| CH-14, P-7..P-9 | Explicit handler-error policy; drop `bench-`/`diag-` filters; pause via partition pause/resume | `pulse/main.py` |
| K9 | Committed JSON Schemas, validated in tests/CI | `schemas/`, `tests/test_schemas.py` |
| CH-27 | `/metrics` (Prometheus text); consumer-task death on `/api/health` | `pulse/api/router.py` |
| Ops | 1-broker default compose; 3-broker `resilience` profile; Flink JAR download script; fix "exactly-once" wording | `docker-compose.kafka.yml`, `main/scripts/fetch_flink_jar.sh` |

## Phase 4: Agents v2 (CH-07, D6, CH-28)
- LangGraph graph with Pydantic state; Groq through its OpenAI-compatible endpoint; model tiers chosen by testing current Groq docs, not assumed.
- New package `pulse/agents_v2/` (or `pulse/graph/`): tools over `PaceTyreModel`/SIA, Race-Control Interpreter (parser + LLM fallback), Consequence Agent, Skeptic, Supervisor with human-approval interrupt, grounded Explainer.
- `pulse/llm/`: client, adaptive budget from rate-limit headers and `retry-after`, circuit breaker, content-addressed record/replay store, grounding validator.
- Approve/reject/feedback API + storage.
- Replace the dead `GroqRaceAnalyst`.
- CH-28: decide whether to wire in or delete `calibre_core/agents`.
- Docs: `docs/AGENTS_DESIGN.md`.
- Tests use fake/recorded clients only.

## Phase 5: Evaluation (CH-16, CH-18)
- `main/scripts/eval_consequences.py` runs the runtime code over SC/VSC/red-flag windows from free data; precision/recall/Brier, interval coverage/width, affected-driver recall, baselines, bootstrap CIs.
- LLM ablation on a sampled subset within the free tier.
- `main/scripts/sia_fault_injection.py` with stale feed, duplicated origin, unit error, late-after-final, and gap scenarios.
- Outputs to `reports/` and a README section.

## Phase 6: Frontend honesty, hygiene, docs (CH-06, 21 light, 22–26)
- Frontend: remove mock fallback, explicit offline/demo states, bound coverage, provenance badges, "Why?" panel, API-key header, Vitest + one Playwright smoke.
- Ops: GitHub Actions; `make demo` / `make full`; remove committed SQLite/WAL/caches/duplicate PDFs; delete `legacy/` and `redundant/`; LICENSE (Jatin to choose); blind-except cleanup; ruff clean.
- Docs: README truthfulness pass; consolidated docs; regenerated scorecard.
