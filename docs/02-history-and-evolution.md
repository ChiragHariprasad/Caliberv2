# 02 — History and Evolution

> **Method.** This history is reconstructed from what the commits *changed* (file additions, renames, deletions, size changes), not from commit messages, which the owner considers unreliable. Commands used were read-only (`git log --reverse --name-status`, `--stat`, `git show`, `--diff-filter=A`, `git log -S`). Short hashes refer to commits on `main` or its merged branches. Earlier documents' version of the history is compared at the end (§5).

---

## 1. Facts about the repository history

| Item | Value | Evidence |
|---|---|---|
| Commits on `main` | 40 (including 3 merge commits) | [History: `git rev-list --count`] |
| Date range | 2026-11-05 00:23 → 2026-11-30 15:47 (IST, UTC+05:30) | [History] |
| Full history? | Yes (`git rev-parse --is-shallow-repository` → `false`) | [History] |
| Branches | `kafka-v2` (tip `1297a09`), `pulse-reconstruction` (`f5fbc6a`), `pulse-phase-j-rc` (`a7b7692`), `complete_rewamp` (`240fe45`) — all fully merged into `main` | [History: `merge-base --is-ancestor`] |
| Tags | None | [History] |
| Pull-request merges | PR #1 `2239fa6` (2026-11-27), PR #2 `2a3f2ee` (2026-11-29), PR #3 `22acdd6` (2026-11-30) | [History] |
| First-parent `main` | `8404aee` → `7840c8a` → `2239fa6` → `2a3f2ee` → `22acdd6` | [History] — `main` stayed at the second commit while all development happened on side branches |

**Important caveat.** The first commit (`8404aee`, "Scaffolding") adds 96 files and 15,702 lines in one step, including a complete FastAPI backend, Kafka client, Flink SQL job, five agents, simulator, React frontend and twelve design documents. The project therefore **pre-dates its git history**; nothing before 2026-11-05 can be verified [History: `git show --stat 8404aee`]. An older document claims an earlier project at `E:\CALIBER` (2024–2025) with a "SIA v2.2" evaluator and Flink on WSL2 [Doc: `PROJECT_HISTORY_AND_ENGINEERING_DECISIONS.md` at a6f8e85]; this is plausible given the SIA code's comments about fixing "the old engine" [Code: `main/sia_core_v3/sia_core/contract.py` docstring], but it is **[Unknown]** from the repository.

---

## 2. Timeline

```mermaid
timeline
    title Caliberv2 history (all dates 2026)
    Nov 05 : E1 Scaffolding dump of PULSE v0.1
           : E2 Replay, circuits, cockpit V1, benchmark runs
    Nov 12-13 : E3 Kafka hardening, SIA v3 import, integrity agent, CALIBRE v4 library
    Nov 14 : E4 CALIBRE agents and contracts, F1 corpus, 10 captures, UI redesign
    Nov 22-23 : E5 Documentation and screenshots
    Nov 25-26 : E6 Audit baseline and Phase H-I reconstruction
    Nov 27-28 : E7 Phase J release candidate and Phase K audit
    Nov 29 : E8 Repository reorganisation and Obsidian map
           : E9 Live F1 timing ingestion
    Nov 30 : E10 Documentation update and PR 3
```

*Figure 1 — Eras of development.* **How to read it:** each column is a date range; each line under it is an era (E1–E10) defined in §3. Eras are grouped by what the diffs changed, not by branch names. Several eras happen on the same day because the project moved very quickly (the whole history spans 26 days).

---

## 3. Era table

| Era | Dates | Commits | What existed / was added / removed | Likely motivation | What it cost or fixed |
|---|---|---|---|---|---|
| **E0 Pre-git** | before 2026-11-05 | — | Unknown. Older doc describes `E:\CALIBER` with an SIA v2.2 evaluator [Doc]. | — | [Unknown] |
| **E1 PULSE v0.1 scaffold** | 11-05 00:23 | `8404aee` | FastAPI app; `PulseEventBus` "backed compulsorily by Kafka" via `aiokafka`, with `MEMORY` and `SIMULATOR` modes; Flink SQL normaliser (265 lines) and REST client; four specialist agents + `ConsequenceFusionEngine`; Groq LLM client; VSC simulator; `StateStore`; projections; 785-line test orchestrator; React UI (leaderboard, banner, track map); docs 00–11 incl. charter and ADR-001…020. **No Docker Compose file.** | Charter's "simulator-first" plan (ADR-014) [Doc] | Established the architecture that still exists; the LLM client was never wired [History: `git log -S`]. |
| **E2 Historical replay + cockpit V1** | 11-05 02:28–14:44 | `7840c8a`, `19e10d3`, `bd6c354`, `43d98a0` | + `circuits/` (Monaco, Silverstone, Suzuka geometry), `replay/controller.py`, `sessions/registry.py`; `scripts/acquire_historical_race.py` and Jolpica/FastF1 probe scripts; first capture `captures/f1-2023-silverstone-race`; UI views Race Control, Agent Operations, Pipeline Lab, Driver Telemetry modal; browser verification scripts; Phase 3/4 tests; `bd6c354` adds 444k lines of generated telemetry and three more captures (`pulse-sim-v1`, `monaco-sim`, `suzuka`); `43d98a0` benchmark runs 1–3. | Move from scripted simulation to replay of (composed) historical races [Inferred: new acquisition scripts + replay controller] | Large generated files enter git; later deduplicated (E8). |
| **E3 Kafka hardening + SIA + CALIBRE v4** | 11-12 13:12 → 11-13 03:29 | `badc07f`, `ce6659e`, `1d96aa0`, `b928445`, `a6f8e85`, `ee08714` | `badc07f`: **`docker-compose.kafka.yml` appears** (3-broker KRaft), `stream/kafka_io.py` (896 lines), Kafka T1–T10 integration tests, partition benchmarks, `badc07f:docs/kafka/DECISIONS.md`; **`sia_core_v3/` imported whole** (algebra, canon, contract, engine, evaluator, ledger, model, timeclass, verdict + tests); `pulse/integrity/{agent,bridge,contracts,router}`. `1d96aa0`: `calibre_core` archive/batch/durable/references/source_pack/standalone verifier; `replay/processor.py`; design notes for a "replay–Kafka boundary". `ee08714`: deletes original docs 00–12 and archives, adds new architecture/history docs. | Kafka decisions recorded: need transactional producer (move `aiokafka`→`confluent-kafka`), multi-broker fault tolerance, 11 driver partitions, centralised I/O [Doc: `badc07f:docs/kafka/DECISIONS.md`]. SIA: re-integrate an existing integrity kernel as "Agent 06" [Doc: a6f8e85]. | Hybrid client (confluent producer + aiokafka consumer) remains to this day; SIA becomes the project's research core. |
| **E4 CALIBRE agents/contracts, corpus, multi-circuit UI** | 11-14 | `24d63cf`, `e50ac39`, `3c1c6ed`, `f3c63d4` | `24d63cf`: `calibre_core/admission.py`, A1–A5 agents, C01–C13 contract catalogue, JSON Schemas (`specs/`), circuit geometry; `data/f1_corpus` (10 races) and `data/fastf1_cache`. `3c1c6ed`: 9 circuit geometries from OSM data + `geometry_audit.json`; **7 more captures** (2021 Abu Dhabi/Belgium/Saudi, 2023 Australia/Austria/Las Vegas, 2024 USA); new UI information architecture (`integrity/`, `logic_lab/`, `agents/`, `replay/`, `shell/`, `trackside/`). `f3c63d4`: major restyle (+3.3k CSS lines), scratch CSS generators. | Build a "controversy corpus" of landmark races and a richer integrity UI [Inferred: corpus manifest names "primary_controversy"] | The seven new captures are generator output with a fixed synthetic grid ([11](11-data-captures-and-circuits.md)). |
| **E5 Docs and screenshots** | 11-22 → 11-23 | `9925090`, `1297a09` | Documentation rewrite; 22 screenshots. `kafka-v2` branch ends. | Reporting [Inferred] | — |
| **E6 Audit + Phase H/I reconstruction** | 11-25 → 11-26 | `9f1af40`, `0017377`, `a130ef7`, `e9dadbb`, `5afd7b9`, `b836b8b`, `a24ff6c`, `f5fbc6a` | `9f1af40`: comprehensive audit document + regression tests. `0017377` (215 files): **`analytics/pace_and_tyre.py` new**, agents 03/04 rewritten, fusion reworked, **`sia_core/wal.py` new** (SQLite durability), engine +271 lines, Phase H verification docs, benchmark runs 4–10, `data/sia_ledger.sqlite` tracked. `a130ef7`: strict confirmation policy, tri-state clean air. `e9dadbb`: formal-invariant tests. `5afd7b9`: `analytics/baseline_comparison.py` + baseline/ablation JSON. `b836b8b`: replay/SIA performance (indexed ledger, JCS key cache, shallow clones, checkpoint fallback). `a24ff6c`: **`api/security.py` new** (CORS allowlist, control API key). `f5fbc6a`: docs consolidated into `docs/{architecture,decisions,research,validation}`, `CHANGELOG.md`. | The audit found hard-coded constants (76.0 s baseline, invented tyre slopes), missing-interval-as-clean-air, silent promotion to CONFIRMED, slow cold seek, wildcard CORS [Doc: `legacy/historical_documents/COMPREHENSIVE_SYSTEM_AUDIT_2026.md`; History: diffs of `a130ef7`, `b836b8b`, `a24ff6c`]. | Scientific honesty and durability retrofitted; this is the era that made the system defensible. |
| **E7 Phase J release candidate + Phase K audit** | 11-27 → 11-28 | `148a6b5`, `31a323b`, `c28c88f`, `232f9a3`, `fbc05d3`, PR#1, `bc80bb0`, `e4ad031`, `e8d8063`, `a7b7692`, PR#2 | Fail-closed security posture + SSE capacity tests; **`generalization_phase_j.py` + `data/openf1_cache` (11 races)**; replay boundary decomposition and 120 s seek timeout; sustained broker-vs-end-to-end benchmark; `bc80bb0` adds the 82-file **Phase K independent audit** under `reports/`; `e4ad031` SIA/fusion fixes; `e8d8063` mostly removes `type: ignore` comments and regenerates reports. | Release validation, external generalisation, independent reproduction [Doc: Phase K summary]. | OpenF1 use reverses the charter's ADR-011 ("exclude OpenF1") [History 8404aee vs 31a323b]. Phase K defects DEF-01…10 are only partly fixed afterwards ([17](17-limitations-gaps-and-open-questions.md)). |
| **E8 Repository reorganisation + Obsidian vault** | 11-29 21:34 | `07283f7` | 1,216 files: active code **renamed unchanged (R100)** into `main/{backend,frontend,calibre_core,sia_core_v3,scripts}`; history into `legacy/`; byte-identical duplicates into `redundant/`; 714-file Obsidian vault added. | Separate active from historical material [Doc: PULSE-ADR-018] | Paths in some scripts became stale (e.g. `WORKSPACE_ROOT / "backend"`) [Code: `main/scripts/generate_all_sessions_telemetry.py`]. |
| **E9 Live F1 timing ingestion** | 11-29 23:26 | `d418732` | `stream/live_timing.py` (1,128 lines), `stream/live_service.py`, `LiveTimingView.tsx`, root `f1_live.py` + `f1_ui.py`, `scripts/f1_live_cli.py`, `lusail.json` circuit, `data/pulse_verdicts.sqlite`; SIA ledger file grows 0.47 MB → 13 MB. | Support the current real season via the public SignalR feed [Doc: PULSE-ADR-019] | Contradicts the charter's "LIVE only after an authorised provider is approved" — licensing question open ([17](17-limitations-gaps-and-open-questions.md)). |
| **E10 Docs update** | 11-30 | `240fe45`, PR#3 `22acdd6` | Documentation and vault edits only (+1 backend file). | — | — |

---

## 4. Decisions visible in the history

These are cases where something was **tried and then replaced**, and the diff shows it.

| # | What changed | Commit evidence | Why (best available evidence) |
|---|---|---|---|
| H1 | Kafka client `aiokafka` → producer on `confluent-kafka` (consumers still `aiokafka`) | `8404aee` (`aiokafka` only) → `badc07f` (`kafka_io.py`) | Recorded: "aiokafka does not support Kafka transactional producers … required for EOS" [Doc: `badc07f:docs/kafka/DECISIONS.md`]. The runtime never uses transactions ([05](05-streaming-pipeline.md)). |
| H2 | Single broker + ZooKeeper → 3-broker KRaft cluster | `badc07f` (compose file first appears) | Recorded: replication 3, `min.insync.replicas=2`, no unclean leader election [Doc: same]. |
| H3 | Original design docs (00–12) deleted and replaced twice | `ee08714`, `f5fbc6a`, then moved to `legacy/` in `07283f7` | Consolidation [Inferred: delete+add pattern]. The original ADR table survives only in git history (`git show 8404aee:docs/09-decision-log.md`). |
| H4 | "No OpenF1" rule reversed for evaluation | ADR-011 in `8404aee`; `data/openf1_cache` added `31a323b` | Needed unseen 2023–2024 races for generalisation [Doc: `ARCHITECTURE_HISTORY.md`]. Rationale for overriding ADR-011 is **not recorded** → owner question. |
| H5 | Frontend v1 components replaced by new information architecture | `3c1c6ed`, `f3c63d4`; v1 files archived to `legacy/historical_code/` in `07283f7` | Integrity-centred UI [Inferred: new folders `integrity/`, `logic_lab/`]. |
| H6 | Jolpica/FastF1 probe scripts → FastF1 corpus pipeline | `7840c8a` probes; `24d63cf` corpus + cache; probes archived `07283f7` | Data feasibility exploration then a corpus [Inferred]. |
| H7 | SIA durability retrofitted | ledger `badc07f`; WAL `0017377` | In-memory engine lost state on crash; PULSE-ADR-009 [Doc]. |
| H8 | Security retrofitted | `api/security.py` `a24ff6c`, hardened `148a6b5` | Wildcard CORS and unauthenticated controls found in audit [Doc: PULSE-ADR-014]. |
| H9 | Hard-coded analytics constants → empirical models | `0017377`, `a130ef7`, `5afd7b9` | Audit found 76.0 s baseline, fake slopes, `stint_age=23`; tests now forbid them [Code: `tests/test_phase3_f1_scientific.py::test_no_hardcoded_76s_baseline_and_stint_reset`]. |
| H10 | Provenance relabelling of captures | registry override + loader relabel (E6/E7) | Earlier captures falsely claimed `FIA_OFFICIAL_TIMING`; now relabelled `LAB`/`SYNTHETIC` at load [Code: `replay/controller.py::_load_session_envelopes`, `sessions/registry.py`]. |
| H11 | Live data accepted into runtime | `d418732` | PULSE-ADR-019 [Doc]; reverses charter rule (see E9). |

---

## 5. Reconciliation with older history documents

| Older statement | Source | Reconciliation |
|---|---|---|
| "Phase 0: Legacy CALIBRE Prototype — pre-2026-11" | `22acdd6:docs/architecture/ARCHITECTURE_HISTORY.md` | Not verifiable; first commit is already PULSE v0.1. **[Unknown]** |
| "Core Kernel & SIA Reconstruction — `b928445`, `ee08714`, `24d63cf`" | same | SIA actually arrives in `badc07f`; `b928445` only renames 17 files into a docs/archive folder that was deleted one commit later. **Disagreement.** |
| "Built React 19 UI" in UI sprint (11-14…23) | same | React 19 is declared in `package.json`; the first commit already had React and TypeScript. Consistent. |
| "Phase H: 3-broker KRaft … `0017377`" | same | The 3-broker compose file dates from `badc07f` (11-12); `0017377` only adds 4 lines to it. **Disagreement on dating.** |
| "2024 – Early 2025: Original CALIBRE … Mid 2025 – Late 2025: Evolution into PULSE … Early 2026: SIA integration on `kafka-v2`" | `PROJECT_HISTORY_AND_ENGINEERING_DECISIONS.md` (a6f8e85) | Git shows everything from 2026-11-05 to 2026-11-30; SIA arrives on 11-12. Dates in this document are **[Doc]** and contradict the git timestamps for the in-repo work. |
| "CALIBRE v4: BLAKE3/SHA-256 domain-tagged hashes, `.tar.zst` bundles, continuous sigmoid witness" | same | Not in code: SHA-256 only, directory bundles, threshold witness is a three-way classification (above/below/indeterminate) [Code: `main/calibre_core/durable.py`, `archive.py`]. **Contradicted.** |
| "PULSE-ADR-018 … preserves 100% git history and 0 deleted evidence" | `22acdd6:docs/decisions/DECISION_LOG.md` | Consistent with `R100` renames in `07283f7` [History]. |
| "Phase K: 35 REPRODUCED, 12 PARTIALLY, 0 CONTRADICTED" | `reports/phase_k_independent_audit/AUDIT_EXECUTIVE_SUMMARY.md` | Present as a committed report (`bc80bb0`); the audit's own defect list remains partly open in today's code. |

---

## 6. What the history tells a reader

1. **The architecture came first, the science later.** Kafka, Flink, five agents and the UI exist from day one; empirical models, integrity gating, durability and security are retrofitted in the last week (E6–E7).
2. **Honesty about data was a late correction.** Captures originally claimed official provenance; the correction is implemented as an overlay at load time rather than by regenerating the files ([11](11-data-captures-and-circuits.md)).
3. **Several original intentions were never fully realised:** Flink feature computation, LLM narratives, end-to-end exactly-once processing, and CALIBRE runtime integration.
4. **Testing intensity grew sharply in E6–E7**, which is where most of the 288 test functions and all benchmark JSON files originate.

See [04-decision-log.md](04-decision-log.md) for the rationale behind each decision.
