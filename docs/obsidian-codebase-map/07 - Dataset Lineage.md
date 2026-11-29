# 07 — Dataset Lineage, Captures & Live Streams

See [[Canvas/Dataset Lineage Graph.canvas]], [[Canvas/Complete Data Lifecycle.canvas]], [[Audit/Dataset Inventory.csv]], and [[Audit/Dataset Lineage.csv]].

| Dataset / Stream | Type | Files | Size | Regime | Producer | Consumer |
|---|---|---|---|---|---|---|
| `f1-live-current` (`livetiming.formula1.com`) | Live SignalR Stream *(13th registry session, `d418732`)* | Streamed live | N/A | `PUBLIC` | [[Files/Backend/pulse/stream/live_timing.py|live_timing.py]] / [[Files/Backend/pulse/stream/live_service.py|live_service.py]] | `ReplayEventProcessor(..., publish=True)` -> Agents + SIA + `LiveTimingView.tsx` |
| `main/backend/pulse/circuits/data/lusail.json` | 11th Circuit Map (`qa-2004`, `5,380 m`) | `1` | `10,000 B` | `OSM / MIT` | `bacinger/f1-circuits` (`d418732`) | [[Files/Backend/pulse/circuits/catalogue.py|catalogue.py]] / `TrackMap.tsx` |
|---|---|---|---|---|---|---|
| `captures/f1-2021-abu-dhabi` | Canonical Session Capture | 4 | 27,274,439 B | `LAB` | main/scripts/acquire_historical_race.py / generate_full_race_telemetry.py / generate_all_sessions_telemetry.py | main/backend/pulse/sessions/registry.py -> main/backend/pulse/replay/controller.py |
| `captures/f1-2021-belgium` | Canonical Session Capture | 4 | 27,059,290 B | `LAB` | main/scripts/acquire_historical_race.py / generate_full_race_telemetry.py / generate_all_sessions_telemetry.py | main/backend/pulse/sessions/registry.py -> main/backend/pulse/replay/controller.py |
| `captures/f1-2021-saudi-arabia` | Canonical Session Capture | 4 | 27,567,775 B | `LAB` | main/scripts/acquire_historical_race.py / generate_full_race_telemetry.py / generate_all_sessions_telemetry.py | main/backend/pulse/sessions/registry.py -> main/backend/pulse/replay/controller.py |
| `captures/f1-2023-australia` | Canonical Session Capture | 4 | 27,302,552 B | `LAB` | main/scripts/acquire_historical_race.py / generate_full_race_telemetry.py / generate_all_sessions_telemetry.py | main/backend/pulse/sessions/registry.py -> main/backend/pulse/replay/controller.py |
| `captures/f1-2023-austria` | Canonical Session Capture | 4 | 27,264,421 B | `LAB` | main/scripts/acquire_historical_race.py / generate_full_race_telemetry.py / generate_all_sessions_telemetry.py | main/backend/pulse/sessions/registry.py -> main/backend/pulse/replay/controller.py |
| `captures/f1-2023-las-vegas` | Canonical Session Capture | 4 | 27,199,607 B | `LAB` | main/scripts/acquire_historical_race.py / generate_full_race_telemetry.py / generate_all_sessions_telemetry.py | main/backend/pulse/sessions/registry.py -> main/backend/pulse/replay/controller.py |
| `captures/f1-2023-silverstone-race` | Canonical Session Capture | 9 | 83,255,317 B | `LAB` | main/scripts/acquire_historical_race.py / generate_full_race_telemetry.py / generate_all_sessions_telemetry.py | main/backend/pulse/sessions/registry.py -> main/backend/pulse/replay/controller.py |
| `captures/f1-2024-united-states` | Canonical Session Capture | 4 | 27,765,168 B | `LAB` | main/scripts/acquire_historical_race.py / generate_full_race_telemetry.py / generate_all_sessions_telemetry.py | main/backend/pulse/sessions/registry.py -> main/backend/pulse/replay/controller.py |
| `captures/f1-2026-monaco-sim` | Canonical Session Capture | 4 | 81,214,769 B | `SYNTHETIC` | main/scripts/acquire_historical_race.py / generate_full_race_telemetry.py / generate_all_sessions_telemetry.py | main/backend/pulse/sessions/registry.py -> main/backend/pulse/replay/controller.py |
| `captures/f1-2026-suzuka-race` | Canonical Session Capture | 4 | 81,267,578 B | `SYNTHETIC` | main/scripts/acquire_historical_race.py / generate_full_race_telemetry.py / generate_all_sessions_telemetry.py | main/backend/pulse/sessions/registry.py -> main/backend/pulse/replay/controller.py |
| `data/f1_corpus/corpus_manifest.json` | F1 Multi-Race Corpus Table | 1 | 7,184 B | `EMPIRICAL_CORPUS` | main/scripts/acquire_f1_corpus.py | Phase J & scientific eval research |
| `data/fastf1_cache` | FastF1 Offline PKL/SQLite Cache | 56 | 95,432,994 B | `OFFLINE_CACHE` | FastF1 Library | pace_and_tyre/baseline/phase_j scripts & tests |
| `data/openf1_cache` | OpenF1 Offline JSON Cache | 11 | 7,357,897 B | `OFFLINE_CACHE` | main/scripts/run_phase_j_generalization.py | main/backend/pulse/analytics/generalization_phase_j.py |
| `redundant/verified_duplicate_assets/captures` | Archived Alias Capture Duplicates (3 dirs) | 12 | 245,524,948 B | `DUPLICATE_ALIAS` | main/scripts/generate_full_race_telemetry.py | None (relocated out of captures/) |
