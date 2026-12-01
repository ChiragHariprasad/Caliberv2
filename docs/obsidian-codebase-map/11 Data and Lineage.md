---
title: Data and Lineage
tags: [caliber, data, captures, lineage, sqlite]
status: current
related: ["[[06 Streaming Kafka and Flink]]", "[[12 Circuits]]", "[[13 Tests and Validation]]", "[[09 CALIBRE Core]]"]
---

# Data and Lineage

**TL;DR** — Runtime data = 10 replay captures (2 synthetic, 8 "LAB" generator output with an identical synthetic grid) + the public live feed. Evaluation data = FastF1 cache (6 races) + OpenF1 cache (11 races), used only by the analytics harness. Two SQLite stores are written at runtime. Canvas: `Canvas/03 Data Lifecycle.canvas`. Narrative: [11-data-captures-and-circuits](../11-data-captures-and-circuits.md).

## Datasets

| Path | Format | Produced by | Consumed by |
|---|---|---|---|
| `captures/<session>/envelopes.jsonl` | JSON lines of `EventEnvelope` | generator / acquisition scripts | `ReplayController._load_session_envelopes` |
| `captures/<session>/entry_list.json` | 20-driver list | same | `StateStore.switch_session` |
| `captures/<session>/capture_manifest.json` | regime, provider, licence, note | same (later edited) | `test_acquisition_provenance.py`, `archive_legacy_capture` |
| `captures/f1-2023-silverstone-race/{laps,pit_stops,race_control_log,weather,telemetry_status}.json` | JSON | `acquire_historical_race.py` | reference |
| `data/f1_corpus/<race>/*`, `corpus_manifest.json` | JSON + sha256 manifests | `acquire_f1_corpus.py` | `generate_all_sessions_telemetry.py` |
| `data/fastf1_cache/` | FastF1 cache (sqlite + ff1pkl) | FastF1 | `baseline_comparison.load_fastf1_causal_laps` |
| `data/openf1_cache/*.json` | OpenF1 bundles | OpenF1 API (fetch script not in repo [Unknown]) | `generalization_phase_j.load_openf1_causal_laps` |
| `data/sia_ledger.sqlite` (+wal, shm) | SQLite, `sia_*` tables | `SIAWALStore` (runtime) | `IntegrityAgent.restore_from_wal` |
| `data/pulse_verdicts.sqlite` (+wal, shm) | SQLite, table `verdicts(topic, partition, offset, key, value, created_at_utc)` | `IdempotentVerdictSink` (KAFKA mode) | consumer loop |
| `main/backend/data/sia_ledger.sqlite` | same as above | backend run with CWD `main/backend` [Inferred] | — |
| `reports/benchmarks/*.json` | benchmark results | `main/scripts/*` | docs, UI pipeline lab (some) |
| `reports/full_race/*`, `reports/*.json|csv` | E2E verifier outputs | `pulse/testing/orchestrator.py` | `/api/pipeline/*` |

## Sessions and regimes

| Session ID | Regime | Provider label (after overlay) |
|---|---|---|
| `f1-2026-monaco-sim`, `f1-2026-suzuka-race` | SYNTHETIC | `PULSE_SYNTHETIC_SIMULATOR` |
| `f1-2023-silverstone-race` | LAB | `JOLPICA_OPEN_AND_SYNTHETIC_TELEMETRY` |
| `f1-2021-abu-dhabi`, `f1-2021-belgium`, `f1-2021-saudi-arabia`, `f1-2023-austria`, `f1-2023-australia`, `f1-2023-las-vegas`, `f1-2024-united-states` | LAB | `PULSE_LAB_REPLAY_CAPTURE` |
| `f1-2026-suzuka-preview`, `f1-unloaded-preview` | PREVIEW | `PREVIEW_GEOMETRY_CATALOGUE` |
| `f1-live-current` | PUBLIC | `F1_LIVETIMING_SIGNALR_PUBLIC` |

[Code: `main/backend/pulse/sessions/registry.py`]

## Provenance trail inside the pipeline

```mermaid
flowchart LR
    F["capture file provider claim"] --> L["loader relabel - LAB or SYNTHETIC"]
    L --> E["EventEnvelope.source.provider"]
    E --> O["bridge provider to origin - LAB_ARCHIVE or SYNTHETIC_SIM"]
    O --> R["OriginRegistry lineage"]
    R --> V["SIA corroboration depth and common cause"]
    E --> U["UI regime pill and source labels"]
```

*How to read:* a capture's claimed provider is rewritten at load, travels in every envelope, becomes the SIA source origin, and is visible in the UI [Code: `replay/controller.py`, `integrity/bridge.py`].

## Red flags in the data

- Same driver order in all captures (Piastri in 2021 races); Silverstone header says season 2024 [Code].
- Files still contain `FIA_OFFICIAL_TIMING` claims (corrected only at load) [Code].
- Which LAB fields are real is undocumented [Unknown].

Related: [[16 Gaps and Open Questions]]
