# PULSE — Canonical Documentation Index

**Repository:** `E:\Caliberv2` · **Current Branch:** `complete_rewamp` *(post-Phase-J/K restructuring `07283f7` & live SignalR commit `d418732`)* · **Total Canonical Markdown Documents:** `12` (`README.md`, `CHANGELOG.md`, and `10` documents inside `docs/`)

---

## Canonical Documentation Hierarchy

| # | Document | Audience | Authoritative Scope |
|---:|---|---|---|
| 1 | [`README.md`](../README.md) | All Engineers & Researchers | Self-contained authoritative system guide: mission, full architecture diagrams, live SignalR & replay/simulator modes, Kafka/Flink, SIA Core v3, `calibre_core`, API/security, config, local setup, tests & limitations |
| 2 | [`CHANGELOG.md`](../CHANGELOG.md) | Reviewers & Release Maintainers | Chronological commits across Pre-Reconstruction (`9f1af40`), Phase H (`0017377`), Phase I (`f5fbc6a`), Phase J (`148a6b5`–`fbc05d3`), Phase K Audit, Restructuring (`07283f7`), and Live SignalR (`d418732`) |
| 3 | [`docs/DOCUMENTATION_INDEX.md`](DOCUMENTATION_INDEX.md) | All Readers | Master navigation map enforcing clean single-source-of-truth documentation |
| 4 | [`docs/architecture/CURRENT_ARCHITECTURE.md`](architecture/CURRENT_ARCHITECTURE.md) | Systems & Backend Engineers | Live runtime architecture (`main/` layout), `KAFKA`/`MEMORY` transport + `REPLAY`/`LIVE`/`SIMULATED` modes, SignalR bridge, dual SQLite WALs (`sia_ledger.sqlite` + `pulse_verdicts.sqlite`), 6 UI views & fail-closed security |
| 5 | [`docs/architecture/ARCHITECTURE_HISTORY.md`](architecture/ARCHITECTURE_HISTORY.md) | Architects & Auditors | Reconstruction evolution from legacy CALIBRE prototypes (`calibre_core`) through Phase J, Phase K Audit, `07283f7` migration & `d418732` live SignalR ingestion |
| 6 | [`docs/architecture/KAFKA_ARCHITECTURE.md`](architecture/KAFKA_ARCHITECTURE.md) | Streaming & Infra Engineers | 3-broker KRaft cluster, `70` catalogued vs `29` runtime topics (`pulse.agent.integrity.findings.v1` gap), `upsert-kafka` scatter, `IdempotentVerdictSink` & Tier 1 vs Tier 2 E2E |
| 7 | [`docs/architecture/AGENT_ARCHITECTURE.md`](architecture/AGENT_ARCHITECTURE.md) | Multi-Agent & ML Engineers | Agents `01–05`, SIA Core v3 `IntegrityAgent` (`5` Python contract dicts + live throttling), `FindingStatus` & clean-air states, plus `calibre_core` & unused `GroqRaceAnalyst` notes |
| 8 | [`docs/METHODOLOGY.md`](METHODOLOGY.md) | Scientists & Evaluators | 17-race FastF1/OpenF1 causal evaluation, live `f1-live-current` regime separation, walk-forward/LORO, stint cluster bootstrap, and Phase K methodology caveats |
| 9 | [`docs/research/SCIENTIFIC_FOUNDATIONS.md`](research/SCIENTIFIC_FOUNDATIONS.md) | Researchers & Formal Reviewers | SIA contribution statement, 4-state lattice vs multidimensional fidelity, verified invariants (with Phase K runtime boundaries), controversy corpus (`2021–2024`), and evidence matrix |
| 10 | [`docs/research/RESEARCH_AND_PRIOR_ART.md`](research/RESEARCH_AND_PRIOR_ART.md) | Legal / IP & Academic Reviewers | Literature survey, updated F1 data governance (live public SignalR vs offline cache vs paywall boundaries), verified claim-level US patent audit, Sec 3(k) / 2025 CRI posture |
| 11 | [`docs/validation/VALIDATION_AND_BENCHMARKS.md`](validation/VALIDATION_AND_BENCHMARKS.md) | QA, Perf & Scientific Reviewers | Preserved Phase J/K benchmarks & 13-step walkthrough reconciled to `main/` paths, current `464`+`10` collected tests, and disclosed limitations |
| 12 | [`docs/decisions/DECISION_LOG.md`](decisions/DECISION_LOG.md) | Maintainers | Legacy `ADR-01..ADR-12` + `PULSE-ADR-009..PULSE-ADR-019` (Phase H/I/J + Restructuring `07283f7` + Live SignalR `d418732`) |

---

## Visual Assets, Knowledge Pack & Historical Archives

- **Obsidian Codebase Knowledge Pack:** [`docs/obsidian-codebase-map/`](obsidian-codebase-map/) *(entrypoint `00 - Start Here.md`, subsystem maps, CSV ledgers & `.canvas` architecture diagrams)*
- **Phase K Independent Reproduction Audit:** [`reports/phase_k_independent_audit/AUDIT_EXECUTIVE_SUMMARY.md`](../reports/phase_k_independent_audit/AUDIT_EXECUTIVE_SUMMARY.md)
- **UI Screenshot Catalogs:** [`docs/screenshots/`](screenshots/) · [`reports/browser-validation/screenshots/`](../reports/browser-validation/screenshots/)
- **Historical Audit & Pre-Phase-I Archives:** [`legacy/historical_documents/INDEX.md`](../legacy/historical_documents/INDEX.md) *(preserved Phase 0 audits, Phase H reports, early `COMPREHENSIVE_SYSTEM_AUDIT_2026.md`, `F1_CONTROVERSY_CORPUS.md`, and `benchmark_run_1..10`)*
- **Machine-Readable Baselines & Benchmarks:** [`reports/benchmarks/`](../reports/benchmarks/) · [`reports/validation/baselines/`](../reports/validation/baselines/)
