# 17 — Limitations, Gaps, Discrepancies and Open Questions

This is the honest ledger: what the system does not do, where older documents disagree with the code, what could not be determined, and what only the owner can answer.

---

## 1. Technical limitations (current code)

> **Update 2026-12-10.** The agent-wiring gap (row 1) and the "Groq client never called" items are resolved by the merge ([20](20-merge-reconciliation.md)). The agentic layers' own limits are in [19](19-agentic-ai-layer.md) §5: live LLM accuracy and human ratings are not measured.

| Area | Limitation | Evidence |
|---|---|---|
| Agent wiring | `LAP_COMPLETED` never reaches Agent 04; race-control events never reach Agent 03 in `main.py`. Degradation learning, pit-loss learning and `DEGRADATION_ANALYSIS` do not run in the live service; pit-window assessments stay on priors and cannot be confirmed | [Code: `main.py` 125–171; Inferred effect] |
| Tests | No test exercises `main.py` topic→agent routing; tests and the E2E verifier call agents directly | [Code] |
| Fusion | Integrity alerts collapsed to one per driver (last wins across contracts); only scalar state used (DEF-03) | [Code: `fusion.py`] |
| Forecasts | Position "forecasts" are fixed rules; horizon fixed at 2 laps | [Code] |
| Live analytics model | Calibrated interval wrapper only in evaluation harness (DEF-07) | [Code; Doc] |
| Flink | Dedup + routing only; driver ordering lost by `event_id` keys; 5-minute dedup state; feature topics never produced | [Code: SQL] |
| Kafka | Not end-to-end exactly-once; integrity topic outside catalogue (DEF-02); paused buffer drops beyond 5,000 | [Code] |
| Throughput | Full pipeline 9.67 events/s; SIA + WAL ≈ 89 % of seek time; `sync_engine` rewrites full snapshots | [Code: benchmarks, `wal.py`] |
| SIA | Guard band does not downgrade state (DEF-04); fact quarantine ignores scope (DEF-01 residual); `auto_open` arrival-order sensitivity; F1-specific scope names; witness registry unused | [Code] |
| Durability | Two uncoordinated SQLite files; display state and checkpoints in memory | [Code] |
| Data | No verbatim recorded telemetry; LAB captures are generator output with an anachronistic fixed grid; capture files still contain false provenance claims (relabelled at load) | [Code: captures] |
| Evaluation bugs | DEF-05 wet compound; DEF-06 red flag vs chequered flag | [Code] |
| Security | GET/SSE unauthenticated; single shared key; UI cannot send key; plaintext Kafka; unencrypted SQLite | [Code] |
| UI honesty | "Live CAN-Bus" / "never synthetic" copy on synthetic sessions; LAB sessions labelled "[Historical]"; offline fallback grid looks live (DEF-09) | [Code] |
| Deployment | Flink connector JAR git-ignored; Dockerfile omits `sia_core_v3`; stale `main/backend/.env.example`; some scripts use pre-reorganisation paths; undeclared dependencies (`fastf1`, `numpy`, `psutil`, `playwright`, `pyyaml`, `groq`) | [Code] |
| Dead / unused code | Groq client; `TransactionalProcessor`, `CalibreConsumer`, `UnifiedKafkaBroker`; `finding_to_atom`; `witnesses.py`; feature/ops/intelligence topics other than driver impact; `capture_jsonl_path`; several settings (`kafka_eos`, `kafka_required`, `kafka_group_id`, `default_replay_speed`, `log_level`) | [Code: grep] |
| Health | `/api/health` always reports `HEALTHY` and a hard-coded agent list | [Code: `store.get_health`] |
| Tooling | `main/scripts/check_docs.py` expects the previous documentation layout and will fail on the new one | [Code] |

---

## 2. Phase K defect register — status today

| ID | Phase K description (abridged) | Status in current code |
|---|---|---|
| DEF-01 | Missing `ScopeClass` import; fact quarantine without scope checks | **Partly fixed**: import present; scope check still absent in `_has_open_target_for_fact` |
| DEF-02 | Integrity findings topic missing from catalogue, RF=1 | **Open** (`build_topic_catalogue` unchanged) |
| DEF-03 | Integrity findings strip multi-dimensional content; fusion keys alerts per driver | **Open** |
| DEF-04 | Guard band leaves state HEALTHY; float vs Decimal edges | **Open** (state remains HEALTHY) |
| DEF-05 | Wet compound check uses long names after normalisation | **Open** (`baseline_comparison.py`, `generalization_phase_j.py`) |
| DEF-06 | "RED FLAG" matches "CHEQUERED FLAG" | **Open** |
| DEF-07 | Conformal interval only in harness | **Open** |
| DEF-08 | `event_id` keying loses driver order; proc-time dedup; dual SQLite; paused buffer drop | **Open** |
| DEF-09 | UI overlap; "never synthetic" copy on LAB data | Copy **open**; layout not re-checked |
| DEF-10 | Test isolation and benchmark lag measurement issues | Not re-checked (tests not run) |

[Doc: `reports/phase_k_independent_audit/AUDIT_EXECUTIVE_SUMMARY.md`; Code as noted]

---

## 3. Discrepancies between older documents and the code

| # | Older claim | Source | Code finding |
|---|---|---|---|
| 1 | Groq LLM synthesises tactical briefings / narratives | README, earlier docs | Client never called [Code; History] |
| 2 | Flink does event-time normalisation, state, features | ADR-004 (8404aee) | Dedup + routing only [Code: SQL] |
| 3 | Exactly-once processing (EOS) | Kafka docs, DECISION_LOG | At-least-once + offset dedup; transactions unused at runtime [Code] |
| 4 | Simulator is a "17-event VSC drill" | CURRENT_ARCHITECTURE | 15 events [Code: `build_vsc_scenario`] |
| 5 | "13 protected POST route patterns" | CURRENT_ARCHITECTURE, DECISION_LOG | 12 [Code] |
| 6 | Five epistemic statuses | DECISION_LOG PULSE-ADR-012 | `FindingStatus` has seven values (adds UNRESOLVED, WITHDRAWN) [Code] |
| 7 | Conflicting evidence yields DEGRADED | SCIENTIFIC_FOUNDATIONS | Conflicts yield SUSPECT [Code: `evaluator.py`] |
| 8 | CALIBRE v4 archives are `.tar.zst` with BLAKE3/SHA-256 domain-tagged hashes (`CALIBRE-EVT-v4` …) | PROJECT_HISTORY (a6f8e85) | Plain directories, SHA-256 only, no domain tags [Code] |
| 9 | Continuous sigmoid uncertainty witness | PROJECT_HISTORY | Three-way threshold classification [Code: `durable.py`] |
| 10 | `LIB_TO_RUNTIME_CONTRACT` maps 13 library contracts to 5 runtime ones | DECISION_LOG ADR-09 | No such mapping exists [Code: grep] |
| 11 | Admission log engine linked with `SIAWALStore` | DECISION_LOG ADR-11 | Separate; admission log not used at runtime [Code] |
| 12 | SIA arrived in `b928445`/`ee08714`/`24d63cf` | ARCHITECTURE_HISTORY | SIA imported in `badc07f` [History] |
| 13 | 3-broker KRaft introduced in Phase H (`0017377`) | ARCHITECTURE_HISTORY | Compose file with 3 brokers from `badc07f` [History] |
| 14 | Original CALIBRE 2024–2025, PULSE mid–late 2025, SIA integration early 2026 | PROJECT_HISTORY | In-repo history is entirely 2026-11-05…30 [History] |
| 15 | React 18 cockpit | PROJECT_HISTORY | React ^19 from the first commit [History: `8404aee:frontend/package.json`] |
| 16 | Revised PULSE model is superior to baselines on MAE | VALIDATION_AND_BENCHMARKS | Not on identical laps; previous-lap MAE is lower [Code: JSON common support] |
| 17 | Historical captures are FIA official timing | earlier registry/manifests | Synthetic/lab; relabelled at load [Code] |
| 18 | `python -m pulse.stream.kafka_io --bootstrap … --verify` | README | Module accepts `--verify`, `--ensure`, `--driver-partitions` only [Code] |
| 19 | Live mode only after licensed provider approval; no OpenF1 | Charter / ADR-011 (8404aee) | Public live feed and OpenF1 caches used [Code] |
| 20 | "Independent scaling" of agents via Kafka | ADR-003 | All agents in one process [Code: `main.py`] |
| 21 | CALIBRE "not imported by live runtime" | CURRENT_ARCHITECTURE | Confirmed [Code] — consistent |
| 22 | `SCIENTIFIC_FOUNDATIONS` lists P3 guard band "yields SUSPECT" in places and HEALTHY in others | Phase K note | Code: HEALTHY [Code] |

---

## 4. Items that cannot be determined from the repository ([Unknown])

1. What existed before the first commit (the 15.7k-line "Scaffolding" dump) and whether an earlier `E:\CALIBER` project existed and contributed SIA v2.
2. Why Flink was retained after its role was reduced to deduplication/routing.
3. Why the Groq LLM client was added but never wired.
4. Why SSE was chosen over WebSockets.
5. Which fields of the LAB captures (if any) are copied from real race data versus generated, and in what order the generator scripts were run.
6. Who performed the Phase K "independent" audit (people or automated agents) and the patent review; whether legal counsel was involved.
7. The licensing/terms basis for using the live-timing feed and for committing FastF1/OpenF1/Jolpica-derived caches to the repository.
8. Whether the `main.py` routing gap (§1) is intended.
9. The intended path for integrating CALIBRE core (bundles, admission log, A1–A5, C01–C13) with PULSE.
10. Hardware on which benchmarks were run (only the Phase K environment report describes one environment).
11. Whether the 41 `calibre.*` catalogue topics are planned work or abandoned design.

---

## 5. Questions only the owner can answer

1. **Origin.** Was there pre-git work (e.g. `E:\CALIBER`, SIA v2.2)? What, if anything, was reused in the first commit?
2. **Routing gap.** Should Agent 04 receive `LAP_COMPLETED` and Agent 03 receive race-control events in the live service? (If yes, this is a two-line fix in `main.py` — not done here because code changes are out of scope.)
3. **Data rights.** On what basis are the public live feed, OpenF1 and Jolpica data used and redistributed (the charter excluded OpenF1 and required approval for live data)? Should caches stay in a public repository?
4. **Captures.** Should the LAB captures be regenerated with correct grids and honest provenance in the files themselves, or kept as legacy artefacts with the load-time overlay?
5. **Flink.** Keep Flink as a demonstration stage, give it the originally intended event-time/feature role, or remove it in favour of the Python normaliser?
6. **CALIBRE.** Is `calibre_core` meant to become the archival back end of PULSE (bundles per session, admission log replay) or remain a separate research artefact?
7. **LLM.** Should the Groq client be deleted, or is LLM narrative a planned feature (with what guardrails)?
8. **Phase K.** Who/what performed the audit, and which DEF items are planned to be fixed?
9. **Claims for reports.** Which headline numbers should reports use — own-subset or common-support metrics (see [12](12-testing-validation-benchmarks.md) §5.2)?
10. **Security target.** Is the intended deployment strictly local research, or a shared demo that needs UI support for the API key and authenticated reads?
11. **Documentation tooling.** Should `main/scripts/check_docs.py` be updated to this documentation layout or retired?
12. **README.** The working tree contained an uncommitted README edit linking docs/handbook/README.md (a folder from an earlier, uncommitted documentation pass); the handbook folder has been folded into this documentation set — update or discard that README edit.

---

## 6. Limits of this documentation

- Tests, benchmarks, Docker and the frontend build were **not run**; behaviour statements come from reading code, tests and committed reports.
- SQLite databases were not opened; schemas come from the code that creates them.
- `main/frontend/src/styles.css` (7,077 lines) was not read in detail; frontend components were read for structure, data sources and copy, not line by line.
- Scripts in `main/scripts/` were read at the level of purpose, inputs and outputs (docstrings and key constants), except the data generators and acquisition scripts, whose relevant parts were read.
- Large data files (`envelopes.jsonl`, caches) were sampled (first record, manifests, entry lists), not loaded.
- The effect of the routing gap is inferred from code, not observed at runtime.
