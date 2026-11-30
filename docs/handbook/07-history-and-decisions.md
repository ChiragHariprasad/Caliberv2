# Architectural Evolution and Decision Record

Commit subjects were treated as pointers, not authority. The milestones below were reconstructed from commit topology, changed-path statistics, and selected implementation diffs. Dates are Git author dates.

## Timeline of material changes

| Stage | Checkpoints | What changed in the files | Architectural consequence |
|---|---|---|---|
| Initial scaffold | `8404aee` (2026-11-05) | Added FastAPI PULSE, contracts, five agent classes, simulator, bus/Kafka/Flink files, frontend, tests, and planning docs in one base commit | Established the original all-in-one F1 streaming/agent/dashboard skeleton |
| First streaming/replay qualification | `19e10d3`, `bd6c354` (2026-11-05) | Replay/controller, session/projection, Flink config, larger capture assets, and browser verification artifacts changed | Moved from scaffold to a replayable/streaming demonstrator with extensive captured material |
| PULSE/SIA integration | `badc07f`, `ce6659e`, `1d96aa0` (2026-11-12–13) | API/contracts first; then SIA bridge and state store; then core agents, streaming/replay and CALIBRE archive files | Made the integrity kernel and state/SSE layer concrete, then connected them to the agent pipeline |
| Systemisation and corpus | `b928445`, `ee08714`, `24d63cf` (2026-11-13–14) | Replay/normaliser/UI, browser validation, integrity bridge, CALIBRE contracts/agents, historical corpus and circuit/geometry assets appeared or expanded | Broadened from a single simulation toward structured sessions, corpus evaluation, and the companion platform |
| Scientific/hardening cycle | `a130ef7`, `e9dadbb`, `5afd7b9`, `b836b8b`, `a24ff6c` (2026-11-26) | Analytics calibration/clean-air/fusion fixes, formal SIA tests, baseline/ablation evaluation, replay/SIA performance work, security/Kafka hardening | Replaced hard-coded/overconfident behaviour with calibration, formal verification and operational controls |
| Phase J verification | `148a6b5`, `31a323b`, `c28c88f`, `232f9a3`, `fbc05d3` (2026-11-27) | Security acceptance, generalisation, replay/WAL boundary work, sustained Kafka/Flink tests, and audit material | Stabilised replay, durability, fault, security and benchmark claims; reports are retained evidence of that phase |
| Repository relocation | `07283f7` (2026-11-29) | Large move into `main/`, `legacy/`, `redundant/`, plus an Obsidian mapping vault | Made active versus historical material more explicit; old paths must not be assumed current |
| Live ingestion | `d418732` (2026-11-29) | Added SignalR state/translation/service, live API/UI, `f1-live-*` tools, Lusail circuit, Kafka verdict SQLite ledger and associated tests | Added an actual live source mode distinct from historical replay |
| Documentation merge | `240fe45` / `22acdd6` (2026-11-30) | Expanded README, canonical docs, file notes, canvases and vault configuration | Improved documentation coverage, but some counts/phrasing were tied to then-current reports and need current evidence labels |

## Before-and-after reasoning

### From static scaffold to executable replay/streaming

Before the first qualification commits, the codebase was primarily the scaffold added in `8404aee`. `19e10d3` and `bd6c354` materially changed controller/session/projection/normalisation files and introduced large capture assets and browser evidence. This enabled real sequences and replay state rather than only interfaces. The trade-off was large repository-held capture data and replay state complexity.

### From analytical pipeline to evidence-aware system

The 2026-11-12/13 commits progressively add API/model, SIA bridge/state store, then agent/replay/CALIBRE files. The implementation supports the reading that the project separated tactical processing from evidence verification. It would be incorrect to state that CALIBRE became a live PULSE runtime dependency: the current import direction disproves that.

### From fixed heuristics to constrained analytics

The scientific/hardening changes introduce tests that explicitly reject hard-coded pace, default-clean-air, false confirmation, and weak provenance. The cause is partially explicit in code/docstrings and strongly implementation-supported by the changed analytics/tests. The original business/scientific motivation for each model choice is not fully recoverable from commit messages; treat the detailed rationale as inference.

### From replay-only to live-source capability

`d418732` adds distinct files `live_timing.py`, `live_service.py`, live routes/view/tests, and consumer-coordinate persistence. That is direct evidence of the capability shift. It does not establish that the live feed is official, independent, or production-SLA-backed; the current source classifies it as public SignalR-derived.

## Decision records

### ADR-H1: Preserve a two-level documentation system

**Selected approach:** a concise handbook of current behavior plus file-level Obsidian notes and historical reports.

**Evidence:** the current vault has generated file notes, audit CSVs and canvases; the old README contains a comprehensive narrative but combines current/historical values. **Reasoning:** a single narrative cannot serve both quick ownership recovery and artifact-level forensics. **Trade-off:** cross-links must be maintained and count claims dated. **Status:** active documentation architecture.

### ADR-H2: Keep legacy assets rather than erase them

**Selected approach:** retain `legacy/` and `redundant/` with classification/relocation material. **Evidence:** relocation commit `07283f7` and vault mapping. **Reasoning (inferred):** this preserves provenance and prevents historical code from contaminating the active tree. **Status:** active; legacy is not runtime code.

### ADR-H3: Make logical-time replay a correctness boundary

**Selected approach:** seek reconstruction is local-only and SIA knowledge time derives from events. **Evidence:** `ReplayEventProcessor`, `PulseEventBus.local_only()`, replay/SIA tests. **Alternative:** wall-clock reevaluation or re-publication. **Why rejected (implementation-supported inference):** either breaks reproducible historical state or duplicates transport side effects. **Status:** active.

## Historical-caution rule

No metric in `reports/`, old screenshots, archived `legacy/`, Git commit descriptions, or an earlier root path should be represented as a live property without checking current source/configuration. The prior documentation already preserves valuable experiments; this handbook makes their temporal boundary explicit.
