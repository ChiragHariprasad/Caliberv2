---
title: PULSE Repository Knowledge Graph
status: COMPLETE_POST_MIGRATION
repository: E:/Caliberv2
---

# PULSE Repository Knowledge Graph (`E:\Caliberv2`)

> **Complete Post-Migration (`07283f7`) & Live SignalR (`d418732`) Architecture, Dependency Graph, Classification & Verification Vault.**

## Live Metrics Snapshot

- **Project-Owned Non-Vault Files Inventoried:** `696` pre-live (`07283f7`, `UNRESOLVED = 0`) + **`9` active live-ingestion & verdict-sink additions (`d418732`)** = `705` active indexed file notes (`720` `Files/**/*.md` notes total incl. `15` cache/report groups)
- **Classification Split (`07283f7` + `d418732`):** `MAIN = 496` (`487 + 9`), `REDUNDANT = 63`, `LEGACY = 146`, `GENERATED = 1 (.coverage) + 14 grouped dirs`, `UNRESOLVED = 0`
- **Databases Persisted:** `data/sia_ledger.sqlite` (+ `-wal`/`-shm`), `data/pulse_verdicts.sqlite` (+ `-wal`/`-shm`), `main/backend/data/sia_ledger.sqlite` (+ `-shm`), `data/fastf1_cache/fastf1_http_cache.sqlite`, plus Phase K evidence `reports/phase_k_independent_audit/logs/demo_sia_ledger.sqlite`
- **Circuits & Sessions:** **`11`** circuits (`lusail.json` added in `d418732`) · **`13`** sessions (`f1-live-current` added in `d418732`)
- **Current Pytest Static Collection:** **`464` non-T2 items** (`276` `sia_core_v3` + `23` `calibre_core` + `165` `backend` incl. `6` live timing tests) + **`10` Kafka `T1–T10`** = **`474` total collected items** *(preserved baseline runs: `458` post-`07283f7` non-T2; `457+10` Phase J/K pre-move)*

## Core Navigation Map

1. [[01 - Repository Overview]] — Physical post-migration + `d418732` layout (`main/`, `legacy/`, `redundant/`, root SignalR tools & data)
2. [[02 - System Architecture]] — `main/backend/pulse` + `main/sia_core_v3` + `main/calibre_core` + SignalR/Kafka/Flink + 6-view Cockpit
3. [[03 - Complete File Index]] — File index across `696` `07283f7` artifacts (see [[Audit/Audit Summary.md]] for `d418732` additions)
4. [[04 - File Dependency Map]] — Bidirectional AST/runtime/config/dataset/test dependency index
5. [[05 - Classification Overview]] — Classification matrix (`MAIN` / `REDUNDANT` / `LEGACY` / `GENERATED`)
6. [[06 - Database Architecture]] — Forensic audit of SQLite WAL databases (`sia_ledger.sqlite`, `pulse_verdicts.sqlite`, sidecars)
7. [[07 - Dataset Lineage]] — 10 canonical capture sessions, `f1-live-current` SignalR stream, F1 corpus, FastF1 & OpenF1 caches
8. [[08 - Environment and Configuration]] — Verified `PULSE_*` / `VITE_*` bindings & defaults from `config.py` (zero secret exposure)
9. [[09 - Execution and Runtime Flow]] — End-to-end runtime paths (Live SignalR, Kafka+Flink, Memory replay, Replay seek, UI)
10. [[10 - Tests and Validation]] — Complete `36`-file (`464` non-T2 + `10` T1-T10) test inventory & Phase J/K benchmark map
11. [[11 - Historical Development]] — Evolution from CALIBRE prototype through Phase J, Phase K, `07283f7`, and `d418732`
12. [[12 - Relocation Mapping]] — Complete pre-move -> post-move SHA-256 verification ledger
13. [[13 - Unresolved Dependencies]] — Forensic resolution of all core packages & zero unresolved leftovers

## Visual Canvases (18)

- [[Canvas/Master Architecture.canvas]] · [[Canvas/Complete Data Lifecycle.canvas]] · [[Canvas/Runtime Pipeline Flow.canvas]]
- [[Canvas/Multi-Agent Architecture.canvas]] · [[Canvas/Replay Architecture.canvas]] · [[Canvas/Infrastructure and Execution.canvas]]
- [[Canvas/SIA Verification Architecture.canvas]] · [[Canvas/SIA Core v3 Dependency Graph.canvas]] · [[Canvas/CALIBRE Core Relationship Graph.canvas]]
- [[Canvas/PULSE Backend Dependency Graph.canvas]] · [[Canvas/Kafka and Flink Streaming Graph.canvas]] · [[Canvas/Frontend Component Graph.canvas]]
- [[Canvas/Database and WAL Topology.canvas]] · [[Canvas/Dataset Lineage Graph.canvas]] · [[Canvas/Verification and Research Evidence.canvas]]
- [[Canvas/Test Coverage Graph.canvas]] · [[Canvas/Legacy vs Active Code Map.canvas]] · [[Canvas/Relocation Plan.canvas]]

## Subsystems (14)

[[Subsystems/PULSE Backend]] · [[Subsystems/Multi Agent System]] · [[Subsystems/SIA Core]] · [[Subsystems/CALIBRE Core]] · [[Subsystems/Integrity Bridge]] · [[Subsystems/Kafka Pipeline]] · [[Subsystems/Flink Processing]] · [[Subsystems/Frontend]] · [[Subsystems/Replay Architecture]] · [[Subsystems/Analytics & Evaluation]] · [[Subsystems/Circuits & Track Geometry]] · [[Subsystems/Data Acquisition & Captures]] · [[Subsystems/Verification & Testing]] · [[Subsystems/Configuration & Infra]]

## Audit Tables

[[Audit/Audit Summary.md]] · [[Audit/File Inventory.csv]] · [[Audit/Dependency Edges.csv]] · [[Audit/Database Inventory.csv]] · [[Audit/Dataset Inventory.csv]] · [[Audit/Dataset Lineage.csv]] · [[Audit/Environment Variable Map.csv]] · [[Audit/Script Inventory.csv]] · [[Audit/Test Coverage Map.csv]] · [[Audit/Classification Ledger.csv]] · [[Audit/Relocation Manifest.csv]]
