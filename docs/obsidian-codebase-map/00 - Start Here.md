---
title: PULSE Repository Knowledge Graph
status: COMPLETE_POST_MIGRATION
repository: E:/Caliberv2
---

# PULSE Repository Knowledge Graph (`E:\Caliberv2`)

> **Complete Post-Migration Archaeology, Dependency Graph, Architectural Classification & Verification Vault.**

## Live Metrics Snapshot

- **Project-Owned Non-Vault Files Inventoried:** 696 (`UNRESOLVED = 0`)
- **Classification Split:** `MAIN = 487`, `REDUNDANT = 63`, `LEGACY = 146`, `GENERATED = 1 (.coverage) + 14 grouped dirs`, `UNRESOLVED = 0`
- **Grouped Cache / Vendor Files:** 2,837 files (283.7 MB across `node_modules`, `dist`, `fastf1_cache`, `openf1_cache`, Python caches)
- **Verified Dependency Edges:** 828 edges in [[Audit/Dependency Edges.csv]]
- **Verified Tests (Post-Migration):** 458 passed, 0 failed, 0 skipped (non-T2: main/sia_core_v3/tests, main/calibre_core/tests, main/backend/tests --ignore=main/backend/tests/test_kafka_integration_t1_t10.py)

## Core Navigation Map

1. [[01 - Repository Overview]] — Physical post-migration tree (`main/`, `legacy/`, `redundant/`, root data/docs/reports)
2. [[02 - System Architecture]] — `backend/pulse` + `sia_core_v3` + `calibre_core` + Kafka/Flink + React cockpit
3. [[03 - Complete File Index]] — Complete file index linking all 696 file notes & grouped caches
4. [[04 - File Dependency Map]] — Bidirectional AST/runtime/config/dataset/test dependency index
5. [[05 - Classification Overview]] — Classification matrix (`MAIN` / `REDUNDANT` / `LEGACY` / `GENERATED`)
6. [[06 - Database Architecture]] — Forensic audit of all 4 SQLite databases (WAL, schemas, row counts)
7. [[07 - Dataset Lineage]] — 10 canonical capture sessions, F1 corpus, FastF1 & OpenF1 lineage
8. [[08 - Environment and Configuration]] — Env keys, pytest/pyright/Docker configs (zero secret exposure)
9. [[09 - Execution and Runtime Flow]] — End-to-end runtime paths (FastAPI, Kafka+Flink, Memory replay, UI)
10. [[10 - Tests and Validation]] — Complete test suite & benchmark verification map
11. [[11 - Historical Development]] — Evolution from CALIBRE prototype to PULSE + archived legacy artifacts
12. [[12 - Relocation Mapping]] — Complete pre-move -> post-move SHA-256 verification ledger
13. [[13 - Unresolved Dependencies]] — Forensic resolution of all three core packages & zero unresolved leftovers

## Visual Canvases (13)

- [[Canvas/Master Architecture.canvas]] · [[Canvas/Runtime Pipeline Flow.canvas]] · [[Canvas/SIA Verification Architecture.canvas]]
- [[Canvas/PULSE Backend Dependency Graph.canvas]] · [[Canvas/CALIBRE Core Relationship Graph.canvas]] · [[Canvas/SIA Core v3 Dependency Graph.canvas]]
- [[Canvas/Kafka and Flink Streaming Graph.canvas]] · [[Canvas/Frontend Component Graph.canvas]] · [[Canvas/Database and WAL Topology.canvas]]
- [[Canvas/Dataset Lineage Graph.canvas]] · [[Canvas/Test Coverage Graph.canvas]] · [[Canvas/Legacy vs Active Code Map.canvas]] · [[Canvas/Relocation Plan.canvas]]

## Subsystems (14)

[[Subsystems/PULSE Backend]] · [[Subsystems/Multi Agent System]] · [[Subsystems/SIA Core]] · [[Subsystems/CALIBRE Core]] · [[Subsystems/Integrity Bridge]] · [[Subsystems/Kafka Pipeline]] · [[Subsystems/Flink Processing]] · [[Subsystems/Frontend]] · [[Subsystems/Replay Architecture]] · [[Subsystems/Analytics & Evaluation]] · [[Subsystems/Circuits & Track Geometry]] · [[Subsystems/Data Acquisition & Captures]] · [[Subsystems/Verification & Testing]] · [[Subsystems/Configuration & Infra]]

## Audit Tables

[[Audit/Audit Summary.md]] · [[Audit/File Inventory.csv]] · [[Audit/Dependency Edges.csv]] · [[Audit/Database Inventory.csv]] · [[Audit/Dataset Inventory.csv]] · [[Audit/Dataset Lineage.csv]] · [[Audit/Environment Variable Map.csv]] · [[Audit/Script Inventory.csv]] · [[Audit/Test Coverage Map.csv]] · [[Audit/Classification Ledger.csv]] · [[Audit/Relocation Manifest.csv]]
