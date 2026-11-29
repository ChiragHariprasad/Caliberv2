# 05 — Classification Overview

> [!info] Post-`d418732` Inventory Growth
> Baseline `07283f7` classified `487` files in `MAIN` (`696` total tracked files across `MAIN`/`REDUNDANT`/`LEGACY`). Commit `d418732` added **9 new active files** (live SignalR timing ingestion, Lusail circuit map, standalone launchers, live tests, `LiveTimingView.tsx`, and `data/pulse_verdicts.sqlite`), bringing the current tracked inventory to **`496` `MAIN`** (`705` total across `MAIN`/`REDUNDANT`/`LEGACY`, plus generated artifacts).

| Classification | Count | Location | Page |
|---|---|---|---|
| `MAIN` | 487 (baseline `07283f7`) + 9 (`d418732`) = **496** | `main/` + preserved root `captures/`, `data/`, `docs/`, `reports/` | [[Classification/Main Needed]] |
| `REDUNDANT` | 63 | `redundant/` (all 63 verified SHA-256 identical to `MAIN` twins) | [[Classification/Redundant]] |
| `LEGACY` | 146 | `legacy/` (historical docs/runs/snapshots, probes, orphaned UI) | [[Classification/Legacy]] |
| `GENERATED` | 15 groups (2,837 files) | `.coverage` + `node_modules`, `dist`, offline telemetry/tool caches | [[03 - Complete File Index]] |
| `UNRESOLVED` | 0 | None remaining | [[Classification/Unresolved]] |
