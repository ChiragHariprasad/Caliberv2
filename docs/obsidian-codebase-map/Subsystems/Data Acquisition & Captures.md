---
subsystem: Data Acquisition & Captures
package: captures/ & data/
file_count: 118
tags:
  - subsystem
---

# Data Acquisition & Captures

> **10** canonical F1 capture archives, **17**-race empirical corpus, **live SignalR F1 ingestion (`f1-live-current`)**, and offline FastF1/OpenF1 caches (`data/pulse_verdicts.sqlite` & `data/sia_ledger.sqlite`).

- **Canonical Location:** `captures/ & data/`
- **Total Mapped Artifacts:** 119 ({'MAIN': 107, 'REDUNDANT': 12})
- **Navigation:** [[00 - Start Here]] · [[02 - System Architecture]] · [[Canvas/Dataset Lineage Graph.canvas]] · [[Canvas/Complete Data Lifecycle.canvas]]

## Component Inventory

| File Note | Classification | Category | Size |
|---|---|---|---|
| [[Files/Datasets/pulse_verdicts.sqlite|data/pulse_verdicts.sqlite]] | `MAIN` | Database | 2,580,480 B |
|---|---|---|---|
| [[Files/Captures/f1-2021-abu-dhabi/capture_manifest.json|captures/f1-2021-abu-dhabi/capture_manifest.json]] | `MAIN` | Capture Dataset | 614 B |
| [[Files/Captures/f1-2021-abu-dhabi/entry_list.json|captures/f1-2021-abu-dhabi/entry_list.json]] | `MAIN` | Capture Dataset | 7,070 B |
| [[Files/Captures/f1-2021-abu-dhabi/envelopes.jsonl|captures/f1-2021-abu-dhabi/envelopes.jsonl]] | `MAIN` | Capture Dataset | 27,266,474 B |
| [[Files/Captures/f1-2021-abu-dhabi/session_info.json|captures/f1-2021-abu-dhabi/session_info.json]] | `MAIN` | Capture Dataset | 281 B |
| [[Files/Captures/f1-2021-belgium/capture_manifest.json|captures/f1-2021-belgium/capture_manifest.json]] | `MAIN` | Capture Dataset | 601 B |
| [[Files/Captures/f1-2021-belgium/entry_list.json|captures/f1-2021-belgium/entry_list.json]] | `MAIN` | Capture Dataset | 7,070 B |
| [[Files/Captures/f1-2021-belgium/envelopes.jsonl|captures/f1-2021-belgium/envelopes.jsonl]] | `MAIN` | Capture Dataset | 27,051,351 B |
| [[Files/Captures/f1-2021-belgium/session_info.json|captures/f1-2021-belgium/session_info.json]] | `MAIN` | Capture Dataset | 268 B |
| [[Files/Captures/f1-2021-saudi-arabia/capture_manifest.json|captures/f1-2021-saudi-arabia/capture_manifest.json]] | `MAIN` | Capture Dataset | 620 B |
| [[Files/Captures/f1-2021-saudi-arabia/entry_list.json|captures/f1-2021-saudi-arabia/entry_list.json]] | `MAIN` | Capture Dataset | 7,070 B |
| [[Files/Captures/f1-2021-saudi-arabia/envelopes.jsonl|captures/f1-2021-saudi-arabia/envelopes.jsonl]] | `MAIN` | Capture Dataset | 27,559,798 B |
| [[Files/Captures/f1-2021-saudi-arabia/session_info.json|captures/f1-2021-saudi-arabia/session_info.json]] | `MAIN` | Capture Dataset | 287 B |
| [[Files/Captures/f1-2023-australia/capture_manifest.json|captures/f1-2023-australia/capture_manifest.json]] | `MAIN` | Capture Dataset | 616 B |
| [[Files/Captures/f1-2023-australia/entry_list.json|captures/f1-2023-australia/entry_list.json]] | `MAIN` | Capture Dataset | 7,070 B |
| [[Files/Captures/f1-2023-australia/envelopes.jsonl|captures/f1-2023-australia/envelopes.jsonl]] | `MAIN` | Capture Dataset | 27,294,583 B |
| [[Files/Captures/f1-2023-australia/session_info.json|captures/f1-2023-australia/session_info.json]] | `MAIN` | Capture Dataset | 283 B |
| [[Files/Captures/f1-2023-austria/capture_manifest.json|captures/f1-2023-austria/capture_manifest.json]] | `MAIN` | Capture Dataset | 612 B |
| [[Files/Captures/f1-2023-austria/entry_list.json|captures/f1-2023-austria/entry_list.json]] | `MAIN` | Capture Dataset | 7,070 B |
| [[Files/Captures/f1-2023-austria/envelopes.jsonl|captures/f1-2023-austria/envelopes.jsonl]] | `MAIN` | Capture Dataset | 27,256,460 B |
| [[Files/Captures/f1-2023-austria/session_info.json|captures/f1-2023-austria/session_info.json]] | `MAIN` | Capture Dataset | 279 B |
| [[Files/Captures/f1-2023-las-vegas/capture_manifest.json|captures/f1-2023-las-vegas/capture_manifest.json]] | `MAIN` | Capture Dataset | 613 B |
| [[Files/Captures/f1-2023-las-vegas/entry_list.json|captures/f1-2023-las-vegas/entry_list.json]] | `MAIN` | Capture Dataset | 7,070 B |
| [[Files/Captures/f1-2023-las-vegas/envelopes.jsonl|captures/f1-2023-las-vegas/envelopes.jsonl]] | `MAIN` | Capture Dataset | 27,191,644 B |
| [[Files/Captures/f1-2023-las-vegas/session_info.json|captures/f1-2023-las-vegas/session_info.json]] | `MAIN` | Capture Dataset | 280 B |
| [[Files/Captures/f1-2023-silverstone-race/capture_manifest.json|captures/f1-2023-silverstone-race/capture_manifest.json]] | `MAIN` | Capture Dataset | 671 B |
| [[Files/Captures/f1-2023-silverstone-race/entry_list.json|captures/f1-2023-silverstone-race/entry_list.json]] | `MAIN` | Capture Dataset | 7,070 B |
| [[Files/Captures/f1-2023-silverstone-race/envelopes.jsonl|captures/f1-2023-silverstone-race/envelopes.jsonl]] | `MAIN` | Capture Dataset | 83,087,369 B |
| [[Files/Captures/f1-2023-silverstone-race/laps.json|captures/f1-2023-silverstone-race/laps.json]] | `MAIN` | Capture Dataset | 148,857 B |
| [[Files/Captures/f1-2023-silverstone-race/pit_stops.json|captures/f1-2023-silverstone-race/pit_stops.json]] | `MAIN` | Capture Dataset | 4,266 B |
| [[Files/Captures/f1-2023-silverstone-race/race_control_log.json|captures/f1-2023-silverstone-race/race_control_log.json]] | `MAIN` | Capture Dataset | 5,267 B |
| [[Files/Captures/f1-2023-silverstone-race/session_info.json|captures/f1-2023-silverstone-race/session_info.json]] | `MAIN` | Capture Dataset | 300 B |
| [[Files/Captures/f1-2023-silverstone-race/telemetry_status.json|captures/f1-2023-silverstone-race/telemetry_status.json]] | `MAIN` | Capture Dataset | 624 B |
| [[Files/Captures/f1-2023-silverstone-race/weather.json|captures/f1-2023-silverstone-race/weather.json]] | `MAIN` | Capture Dataset | 893 B |
| [[Files/Captures/f1-2024-united-states/capture_manifest.json|captures/f1-2024-united-states/capture_manifest.json]] | `MAIN` | Capture Dataset | 620 B |
| [[Files/Captures/f1-2024-united-states/entry_list.json|captures/f1-2024-united-states/entry_list.json]] | `MAIN` | Capture Dataset | 7,070 B |
| [[Files/Captures/f1-2024-united-states/envelopes.jsonl|captures/f1-2024-united-states/envelopes.jsonl]] | `MAIN` | Capture Dataset | 27,757,191 B |
| [[Files/Captures/f1-2024-united-states/session_info.json|captures/f1-2024-united-states/session_info.json]] | `MAIN` | Capture Dataset | 287 B |
| [[Files/Captures/f1-2026-monaco-sim/capture_manifest.json|captures/f1-2026-monaco-sim/capture_manifest.json]] | `MAIN` | Capture Dataset | 668 B |
| [[Files/Captures/f1-2026-monaco-sim/entry_list.json|captures/f1-2026-monaco-sim/entry_list.json]] | `MAIN` | Capture Dataset | 7,070 B |
| [[Files/Captures/f1-2026-monaco-sim/envelopes.jsonl|captures/f1-2026-monaco-sim/envelopes.jsonl]] | `MAIN` | Capture Dataset | 81,206,746 B |
| [[Files/Captures/f1-2026-monaco-sim/session_info.json|captures/f1-2026-monaco-sim/session_info.json]] | `MAIN` | Capture Dataset | 285 B |
| [[Files/Captures/f1-2026-suzuka-race/capture_manifest.json|captures/f1-2026-suzuka-race/capture_manifest.json]] | `MAIN` | Capture Dataset | 669 B |
| [[Files/Captures/f1-2026-suzuka-race/entry_list.json|captures/f1-2026-suzuka-race/entry_list.json]] | `MAIN` | Capture Dataset | 7,070 B |
| [[Files/Captures/f1-2026-suzuka-race/envelopes.jsonl|captures/f1-2026-suzuka-race/envelopes.jsonl]] | `MAIN` | Capture Dataset | 81,259,553 B |
| [[Files/Captures/f1-2026-suzuka-race/session_info.json|captures/f1-2026-suzuka-race/session_info.json]] | `MAIN` | Capture Dataset | 286 B |
| [[Files/Redundant/verified_duplicate_assets/captures/pulse-capture-f1-2023-silverstone-race-v1/capture_manifest.json|redundant/verified_duplicate_assets/captures/pulse-capture-f1-2023-silverstone-race-v1/capture_manifest.json]] | `REDUNDANT` | Capture Alias | 671 B |
| [[Files/Redundant/verified_duplicate_assets/captures/pulse-capture-f1-2023-silverstone-race-v1/entry_list.json|redundant/verified_duplicate_assets/captures/pulse-capture-f1-2023-silverstone-race-v1/entry_list.json]] | `REDUNDANT` | Capture Alias | 7,070 B |
| [[Files/Redundant/verified_duplicate_assets/captures/pulse-capture-f1-2023-silverstone-race-v1/envelopes.jsonl|redundant/verified_duplicate_assets/captures/pulse-capture-f1-2023-silverstone-race-v1/envelopes.jsonl]] | `REDUNDANT` | Capture Alias | 83,087,369 B |
| [[Files/Redundant/verified_duplicate_assets/captures/pulse-capture-f1-2023-silverstone-race-v1/session_info.json|redundant/verified_duplicate_assets/captures/pulse-capture-f1-2023-silverstone-race-v1/session_info.json]] | `REDUNDANT` | Capture Alias | 300 B |
| [[Files/Redundant/verified_duplicate_assets/captures/pulse-sim-monaco-v1/capture_manifest.json|redundant/verified_duplicate_assets/captures/pulse-sim-monaco-v1/capture_manifest.json]] | `REDUNDANT` | Capture Alias | 668 B |
| [[Files/Redundant/verified_duplicate_assets/captures/pulse-sim-monaco-v1/entry_list.json|redundant/verified_duplicate_assets/captures/pulse-sim-monaco-v1/entry_list.json]] | `REDUNDANT` | Capture Alias | 7,070 B |
| [[Files/Redundant/verified_duplicate_assets/captures/pulse-sim-monaco-v1/envelopes.jsonl|redundant/verified_duplicate_assets/captures/pulse-sim-monaco-v1/envelopes.jsonl]] | `REDUNDANT` | Capture Alias | 81,206,746 B |
| [[Files/Redundant/verified_duplicate_assets/captures/pulse-sim-monaco-v1/session_info.json|redundant/verified_duplicate_assets/captures/pulse-sim-monaco-v1/session_info.json]] | `REDUNDANT` | Capture Alias | 285 B |
| [[Files/Redundant/verified_duplicate_assets/captures/pulse-sim-v1/capture_manifest.json|redundant/verified_duplicate_assets/captures/pulse-sim-v1/capture_manifest.json]] | `REDUNDANT` | Capture Alias | 668 B |
| [[Files/Redundant/verified_duplicate_assets/captures/pulse-sim-v1/entry_list.json|redundant/verified_duplicate_assets/captures/pulse-sim-v1/entry_list.json]] | `REDUNDANT` | Capture Alias | 7,070 B |
| [[Files/Redundant/verified_duplicate_assets/captures/pulse-sim-v1/envelopes.jsonl|redundant/verified_duplicate_assets/captures/pulse-sim-v1/envelopes.jsonl]] | `REDUNDANT` | Capture Alias | 81,206,746 B |
| [[Files/Redundant/verified_duplicate_assets/captures/pulse-sim-v1/session_info.json|redundant/verified_duplicate_assets/captures/pulse-sim-v1/session_info.json]] | `REDUNDANT` | Capture Alias | 285 B |
| [[Files/Datasets/f1_corpus/2021_abu_dhabi/entry_list.json|data/f1_corpus/2021_abu_dhabi/entry_list.json]] | `MAIN` | Corpus Dataset | 2,530 B |
| [[Files/Datasets/f1_corpus/2021_abu_dhabi/laps.json|data/f1_corpus/2021_abu_dhabi/laps.json]] | `MAIN` | Corpus Dataset | 172,752 B |
| [[Files/Datasets/f1_corpus/2021_abu_dhabi/manifest.json|data/f1_corpus/2021_abu_dhabi/manifest.json]] | `MAIN` | Corpus Dataset | 743 B |
| [[Files/Datasets/f1_corpus/2021_abu_dhabi/race_control_log.json|data/f1_corpus/2021_abu_dhabi/race_control_log.json]] | `MAIN` | Corpus Dataset | 13,266 B |
| [[Files/Datasets/f1_corpus/2021_abu_dhabi/session_metadata.json|data/f1_corpus/2021_abu_dhabi/session_metadata.json]] | `MAIN` | Corpus Dataset | 569 B |
| [[Files/Datasets/f1_corpus/2021_abu_dhabi/weather.json|data/f1_corpus/2021_abu_dhabi/weather.json]] | `MAIN` | Corpus Dataset | 23,517 B |
| [[Files/Datasets/f1_corpus/2021_belgium/entry_list.json|data/f1_corpus/2021_belgium/entry_list.json]] | `MAIN` | Corpus Dataset | 2,530 B |
| [[Files/Datasets/f1_corpus/2021_belgium/laps.json|data/f1_corpus/2021_belgium/laps.json]] | `MAIN` | Corpus Dataset | 11,050 B |
| [[Files/Datasets/f1_corpus/2021_belgium/manifest.json|data/f1_corpus/2021_belgium/manifest.json]] | `MAIN` | Corpus Dataset | 739 B |
| [[Files/Datasets/f1_corpus/2021_belgium/race_control_log.json|data/f1_corpus/2021_belgium/race_control_log.json]] | `MAIN` | Corpus Dataset | 5,391 B |
| [[Files/Datasets/f1_corpus/2021_belgium/session_metadata.json|data/f1_corpus/2021_belgium/session_metadata.json]] | `MAIN` | Corpus Dataset | 562 B |
| [[Files/Datasets/f1_corpus/2021_belgium/weather.json|data/f1_corpus/2021_belgium/weather.json]] | `MAIN` | Corpus Dataset | 43,717 B |
| [[Files/Datasets/f1_corpus/2021_great_britain/entry_list.json|data/f1_corpus/2021_great_britain/entry_list.json]] | `MAIN` | Corpus Dataset | 2,530 B |
| [[Files/Datasets/f1_corpus/2021_great_britain/laps.json|data/f1_corpus/2021_great_britain/laps.json]] | `MAIN` | Corpus Dataset | 167,891 B |
| [[Files/Datasets/f1_corpus/2021_great_britain/manifest.json|data/f1_corpus/2021_great_britain/manifest.json]] | `MAIN` | Corpus Dataset | 746 B |
| [[Files/Datasets/f1_corpus/2021_great_britain/race_control_log.json|data/f1_corpus/2021_great_britain/race_control_log.json]] | `MAIN` | Corpus Dataset | 11,823 B |
| [[Files/Datasets/f1_corpus/2021_great_britain/session_metadata.json|data/f1_corpus/2021_great_britain/session_metadata.json]] | `MAIN` | Corpus Dataset | 575 B |
| [[Files/Datasets/f1_corpus/2021_great_britain/weather.json|data/f1_corpus/2021_great_britain/weather.json]] | `MAIN` | Corpus Dataset | 27,748 B |
| [[Files/Datasets/f1_corpus/2021_saudi_arabia/entry_list.json|data/f1_corpus/2021_saudi_arabia/entry_list.json]] | `MAIN` | Corpus Dataset | 2,530 B |
| [[Files/Datasets/f1_corpus/2021_saudi_arabia/laps.json|data/f1_corpus/2021_saudi_arabia/laps.json]] | `MAIN` | Corpus Dataset | 146,800 B |
| [[Files/Datasets/f1_corpus/2021_saudi_arabia/manifest.json|data/f1_corpus/2021_saudi_arabia/manifest.json]] | `MAIN` | Corpus Dataset | 745 B |
| [[Files/Datasets/f1_corpus/2021_saudi_arabia/race_control_log.json|data/f1_corpus/2021_saudi_arabia/race_control_log.json]] | `MAIN` | Corpus Dataset | 16,818 B |
| [[Files/Datasets/f1_corpus/2021_saudi_arabia/session_metadata.json|data/f1_corpus/2021_saudi_arabia/session_metadata.json]] | `MAIN` | Corpus Dataset | 565 B |
| [[Files/Datasets/f1_corpus/2021_saudi_arabia/weather.json|data/f1_corpus/2021_saudi_arabia/weather.json]] | `MAIN` | Corpus Dataset | 29,086 B |
| [[Files/Datasets/f1_corpus/2022_japan/entry_list.json|data/f1_corpus/2022_japan/entry_list.json]] | `MAIN` | Corpus Dataset | 2,502 B |
| [[Files/Datasets/f1_corpus/2022_japan/laps.json|data/f1_corpus/2022_japan/laps.json]] | `MAIN` | Corpus Dataset | 88,916 B |
| [[Files/Datasets/f1_corpus/2022_japan/manifest.json|data/f1_corpus/2022_japan/manifest.json]] | `MAIN` | Corpus Dataset | 738 B |
| [[Files/Datasets/f1_corpus/2022_japan/race_control_log.json|data/f1_corpus/2022_japan/race_control_log.json]] | `MAIN` | Corpus Dataset | 7,497 B |
| [[Files/Datasets/f1_corpus/2022_japan/session_metadata.json|data/f1_corpus/2022_japan/session_metadata.json]] | `MAIN` | Corpus Dataset | 578 B |
| [[Files/Datasets/f1_corpus/2022_japan/weather.json|data/f1_corpus/2022_japan/weather.json]] | `MAIN` | Corpus Dataset | 38,424 B |
| [[Files/Datasets/f1_corpus/2022_monaco/entry_list.json|data/f1_corpus/2022_monaco/entry_list.json]] | `MAIN` | Corpus Dataset | 2,502 B |
| [[Files/Datasets/f1_corpus/2022_monaco/laps.json|data/f1_corpus/2022_monaco/laps.json]] | `MAIN` | Corpus Dataset | 204,796 B |
| [[Files/Datasets/f1_corpus/2022_monaco/manifest.json|data/f1_corpus/2022_monaco/manifest.json]] | `MAIN` | Corpus Dataset | 741 B |
| [[Files/Datasets/f1_corpus/2022_monaco/race_control_log.json|data/f1_corpus/2022_monaco/race_control_log.json]] | `MAIN` | Corpus Dataset | 30,029 B |
| [[Files/Datasets/f1_corpus/2022_monaco/session_metadata.json|data/f1_corpus/2022_monaco/session_metadata.json]] | `MAIN` | Corpus Dataset | 580 B |
| [[Files/Datasets/f1_corpus/2022_monaco/weather.json|data/f1_corpus/2022_monaco/weather.json]] | `MAIN` | Corpus Dataset | 36,663 B |
| [[Files/Datasets/f1_corpus/2023_australia/entry_list.json|data/f1_corpus/2023_australia/entry_list.json]] | `MAIN` | Corpus Dataset | 2,509 B |
| [[Files/Datasets/f1_corpus/2023_australia/laps.json|data/f1_corpus/2023_australia/laps.json]] | `MAIN` | Corpus Dataset | 14,544 B |
| [[Files/Datasets/f1_corpus/2023_australia/manifest.json|data/f1_corpus/2023_australia/manifest.json]] | `MAIN` | Corpus Dataset | 738 B |
| [[Files/Datasets/f1_corpus/2023_australia/race_control_log.json|data/f1_corpus/2023_australia/race_control_log.json]] | `MAIN` | Corpus Dataset | 383 B |
| [[Files/Datasets/f1_corpus/2023_australia/session_metadata.json|data/f1_corpus/2023_australia/session_metadata.json]] | `MAIN` | Corpus Dataset | 610 B |
| [[Files/Datasets/f1_corpus/2023_australia/weather.json|data/f1_corpus/2023_australia/weather.json]] | `MAIN` | Corpus Dataset | 158 B |
| [[Files/Datasets/f1_corpus/2023_austria/entry_list.json|data/f1_corpus/2023_austria/entry_list.json]] | `MAIN` | Corpus Dataset | 2,509 B |
| [[Files/Datasets/f1_corpus/2023_austria/laps.json|data/f1_corpus/2023_austria/laps.json]] | `MAIN` | Corpus Dataset | 14,100 B |
| [[Files/Datasets/f1_corpus/2023_austria/manifest.json|data/f1_corpus/2023_austria/manifest.json]] | `MAIN` | Corpus Dataset | 736 B |
| [[Files/Datasets/f1_corpus/2023_austria/race_control_log.json|data/f1_corpus/2023_austria/race_control_log.json]] | `MAIN` | Corpus Dataset | 385 B |
| [[Files/Datasets/f1_corpus/2023_austria/session_metadata.json|data/f1_corpus/2023_austria/session_metadata.json]] | `MAIN` | Corpus Dataset | 601 B |
| [[Files/Datasets/f1_corpus/2023_austria/weather.json|data/f1_corpus/2023_austria/weather.json]] | `MAIN` | Corpus Dataset | 158 B |
| [[Files/Datasets/f1_corpus/2023_las_vegas/entry_list.json|data/f1_corpus/2023_las_vegas/entry_list.json]] | `MAIN` | Corpus Dataset | 2,511 B |
| [[Files/Datasets/f1_corpus/2023_las_vegas/laps.json|data/f1_corpus/2023_las_vegas/laps.json]] | `MAIN` | Corpus Dataset | 9,047 B |
| [[Files/Datasets/f1_corpus/2023_las_vegas/manifest.json|data/f1_corpus/2023_las_vegas/manifest.json]] | `MAIN` | Corpus Dataset | 738 B |
| [[Files/Datasets/f1_corpus/2023_las_vegas/race_control_log.json|data/f1_corpus/2023_las_vegas/race_control_log.json]] | `MAIN` | Corpus Dataset | 392 B |
| [[Files/Datasets/f1_corpus/2023_las_vegas/session_metadata.json|data/f1_corpus/2023_las_vegas/session_metadata.json]] | `MAIN` | Corpus Dataset | 582 B |
| [[Files/Datasets/f1_corpus/2023_las_vegas/weather.json|data/f1_corpus/2023_las_vegas/weather.json]] | `MAIN` | Corpus Dataset | 158 B |
| [[Files/Datasets/f1_corpus/2024_united_states/entry_list.json|data/f1_corpus/2024_united_states/entry_list.json]] | `MAIN` | Corpus Dataset | 2,502 B |
| [[Files/Datasets/f1_corpus/2024_united_states/laps.json|data/f1_corpus/2024_united_states/laps.json]] | `MAIN` | Corpus Dataset | 7,747 B |
| [[Files/Datasets/f1_corpus/2024_united_states/manifest.json|data/f1_corpus/2024_united_states/manifest.json]] | `MAIN` | Corpus Dataset | 742 B |
| [[Files/Datasets/f1_corpus/2024_united_states/race_control_log.json|data/f1_corpus/2024_united_states/race_control_log.json]] | `MAIN` | Corpus Dataset | 386 B |
| [[Files/Datasets/f1_corpus/2024_united_states/session_metadata.json|data/f1_corpus/2024_united_states/session_metadata.json]] | `MAIN` | Corpus Dataset | 584 B |
| [[Files/Datasets/f1_corpus/2024_united_states/weather.json|data/f1_corpus/2024_united_states/weather.json]] | `MAIN` | Corpus Dataset | 158 B |
| [[Files/Datasets/f1_corpus/corpus_manifest.json|data/f1_corpus/corpus_manifest.json]] | `MAIN` | Corpus Dataset | 7,184 B |
