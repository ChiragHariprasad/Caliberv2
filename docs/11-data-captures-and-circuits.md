# 11 — Data, Captures, Corpus, Lineage and Circuit Geometry

> **Terms.** *Capture*: a file of pre-built `EventEnvelope`s that can be replayed as if live. *Corpus*: a curated set of race data used for analysis. *FastF1*: an open-source Python library that downloads F1 timing data from public archive endpoints. *OpenF1*: a public community REST API for F1 data. *Jolpica-F1*: the community successor of the Ergast results API. *Data regime*: the evidential status of a dataset (`SYNTHETIC`, `LAB`, `PUBLIC`, `PREVIEW` in PULSE).

---

## 0. Current state (remediation Phase 1, authoritative)

Sections 1–2 below describe the captures **before** remediation and are kept for history.

Since Phase 1, every race capture is a **simulation-enriched replay of a real race**, rebuilt by one script:

```
pip install -r main/scripts/requirements-data.txt   # fastf1, only for the 2021 races
python main/scripts/build_captures.py               # fetch once (cached in data/cache/), then build
python main/scripts/build_captures.py --offline     # rebuild from the local cache only
```

| What | Source | `quality.interpretation` | `source.provider` |
|---|---|---|---|
| Lap/sector times, lap start/end, pit entry/exit and lane time, compounds and stints, race control (SC/VSC/flags/stewards), weather | OpenF1 historical API (2023+), FastF1 cache (2021) | `OBSERVED` | `OPENF1` / `FASTF1` |
| Position and gap stream | OpenF1 `position` + `intervals` | `OBSERVED` | `OPENF1` |
| Position and gap per lap (2021 races) | Rebuilt from FastF1 lap-end times | `DERIVED` | `FASTF1` |
| Finishing status / retirements | Jolpica results (FastF1 results for 2021) | `OBSERVED` | `JOLPICA` / `FASTF1` |
| Progress on track, speed, throttle, brake, gear, rpm, tyre surface temperature | `pulse.simulator.channels` (model `calibre-channel-sim-v1`, seed in manifest) | `SIMULATED` | `CALIBRE_SIM` |
| `f1-2026-monaco-sim` (fictional race) | `main/scripts/generate_full_race_telemetry.py` | `SIMULATED` | `CALIBRE_SIM` |

Rules enforced at load time by `pulse/replay/provenance.py`:
- no envelope may claim an official FIA/FOM feed;
- simulator output must be `SIMULATED`;
- a `SYNTHETIC` capture may not contain `OBSERVED` envelopes.

In SIA, `SIMULATED` evidence is graded `SUSPECT`, so it can feed the demo but can never become a healthy observation. `CALIBRE_SIM` is its own origin, with upstream `CALIBRE_CHANNEL_SIMULATOR`. `OPENF1` declares its true upstream `F1_FOM_TIMING`.

`envelopes.jsonl` and `data/cache/` are gitignored. The committed `capture_manifest.json` records the sources, simulation model, seed, parameters and per-interpretation counts.

Races with both a real Safety Car and a real VSC: 2023 Silverstone, Austria, Australia and Las Vegas, and 2021 Abu Dhabi and Saudi Arabia.

---

## 1. Inventory

| Location | Contents | Used by | Regime (as labelled by code) |
|---|---|---|---|
| `captures/` (10 sessions) | `envelopes.jsonl`, `entry_list.json`, `session_info.json`, `capture_manifest.json` (+ extra files for Silverstone) | Replay at runtime | 2 `SYNTHETIC`, 8 `LAB` |
| `data/f1_corpus/` (10 races) | per race `manifest.json`, `entry_list.json`, `laps.json`, `race_control_log.json`, `session_metadata.json`, `weather.json`; `corpus_manifest.json` | Capture generation scripts | "PUBLIC with declared shared upstream" (script docstring) |
| `data/fastf1_cache/` | FastF1 HTTP cache (~44 MB SQLite) + pickles for 6 races (2021 British, Belgian, Saudi, Abu Dhabi; 2022 Monaco, Japanese) | Offline evaluation | — |
| `data/openf1_cache/` (11 races) | JSON bundles `{year, name, session_key, laps, stints, pit, weather, race_control, drivers}` for 2023–2024 | Offline evaluation only | — |
| `data/sia_ledger.sqlite`, `data/pulse_verdicts.sqlite` (+ `-wal`, `-shm`) | Runtime databases written by the backend | Runtime | — |
| `main/backend/data/sia_ledger.sqlite` | Same schema, created when the backend ran with working directory `main/backend` (paths are relative) | — | [Inferred] |
| `main/backend/pulse/circuits/data/` | 11 circuit geometries + `geometry_audit.json` + `README.md` | API, UI | — |
| `redundant/verified_duplicate_assets/captures/` | Older alias copies of captures (e.g. `pulse-capture-f1-2023-silverstone-race-v1`) | The E2E verifier's default `--capture-id` still points here [Code: `testing/run_e2e.py`] | — |

The SQLite files were **not opened** for this documentation (opening WAL databases creates side files); their schemas are taken from the code that creates them ([07](07-sia-integrity-engine.md) §7, [05](05-streaming-pipeline.md) §4.2).

---

## 2. The ten captures and what they really are

| Session ID | Circuit | Laps | Envelope file | Code classification |
|---|---|---|---|---|
| `f1-2026-monaco-sim` | Monaco | 78 | 77.4 MB | `SYNTHETIC` simulator |
| `f1-2026-suzuka-race` | Suzuka | 53 | 77.5 MB | `SYNTHETIC` simulator |
| `f1-2023-silverstone-race` | Silverstone | 52 | 79.2 MB | `LAB` — "Jolpica open data + synthetic telemetry" |
| `f1-2021-abu-dhabi`, `f1-2021-belgium`, `f1-2021-saudi-arabia`, `f1-2023-austria`, `f1-2023-australia`, `f1-2023-las-vegas`, `f1-2024-united-states` | various | 44–71 | ~26 MB each | `LAB` — "windowed replay derived from FastF1/Ergast metadata" |

[Code: `sessions/registry.py::_apply_honest_session_provenance`, capture manifests, file sizes]

**None of the captures is a verbatim recording of official timing or telemetry.** Evidence:

- The registry's provenance override marks every capture `is_synthetic = True` [Code].
- All ten entry lists contain the **same 20-driver grid in the same order** (Verstappen, Norris, Leclerc, Hamilton, Piastri, Russell, …). The "2021 Abu Dhabi" capture therefore includes Oscar Piastri, who first raced in 2023 [Code: `captures/*/entry_list.json`].
- The generators `main/scripts/generate_full_race_telemetry.py` (Silverstone, Monaco, Suzuka; per-second telemetry for 20 drivers derived from circuit curvature, with pit cycles, tyre wear, VSC/SC, weather and notices) and `generate_all_sessions_telemetry.py` (seven "landmark controversy" races) hard-code this grid [Code].
- The Silverstone file still claims `provider: "FIA_OFFICIAL_TIMING"` and `session.season: 2024` for a 2023 race; the replay loader relabels the provider at load time [Code: first line of `envelopes.jsonl`; `replay/controller.py`].

The capture manifests acknowledge this: "Legacy raw envelopes preserved verbatim; runtime loader normalizes synthetic/lab provenance honestly" [Code: `capture_manifest.json`]. What is real in the LAB captures (e.g. race-control notices or lap counts taken from the corpus) is not documented per field — **[Unknown]**, owner question.

An earlier acquisition script for Silverstone 2023 describes real sources — Jolpica classification, lap times and pit stops; FIA race-control documents; Météo-France weather — and marks telemetry `UNAVAILABLE` per F1 TV terms [Code: `main/scripts/acquire_historical_race.py` docstring]. The present Silverstone capture nevertheless contains synthetic per-second telemetry, so it was regenerated afterwards [Inferred: file size and grid].

---

## 3. Data lineage

```mermaid
flowchart LR
    J["Jolpica API"] --> AH["acquire_historical_race.py"]
    FF["FastF1 archive"] --> AC["acquire_f1_corpus.py"]
    J --> AC
    AC --> COR["data/f1_corpus"]
    AC --> FFC["data/fastf1_cache"]
    COR --> GEN["generate_all_sessions_telemetry.py"]
    GEO["circuit geometry"] --> GEN
    GEO --> GFR["generate_full_race_telemetry.py"]
    AH --> CAP["captures/*"]
    GEN --> CAP
    GFR --> CAP
    CAP --> RC["ReplayController"]
    FFC --> EV["evaluation harness"]
    OF["OpenF1 API"] --> OFC["data/openf1_cache"]
    OFC --> EV
    LT["livetiming.formula1.com"] --> LS["LiveTimingService"]
    RC --> PIPE["PULSE pipeline"]
    LS --> PIPE
```

*Figure 1 — Lineage.* **How to read it:** left are external sources, middle are scripts, right are consumers. The runtime pipeline consumes captures and the live feed; the scientific evaluation consumes the FastF1 and OpenF1 caches **directly**, never through the pipeline. Scripts were run in the past; their exact invocations and the order in which captures were regenerated are **[Unknown]**.

---

## 4. Sessions in the registry

13 sessions: the 10 captures, two previews with no data (`f1-2026-suzuka-preview`, `f1-unloaded-preview`; regime `PREVIEW`), and `f1-live-current` (regime `PUBLIC`, provider `F1_LIVETIMING_SIGNALR_PUBLIC`, default circuit Lusail) [Code: `sessions/registry.py`]. Switching to a preview clears the grid; switching to live waits for the SignalR feed; switching to a simulation loads a hard-coded demo grid at lap 24 [Code: `state/store.py::switch_session`].

---

## 5. Circuit geometry

| Aspect | Implementation |
|---|---|
| Source | `bacinger/f1-circuits` (MIT licence), GeoJSON `LineString` centrelines derived from OpenStreetMap [Code: `circuits/data/README.md`] |
| Processing | Equirectangular projection, uniform scaling into a 1000 × 650 `LOCAL_NORMALIZED_1000` frame; existing metadata, lengths, directions and sector progress values kept |
| Cleared | Inner/outer track boundaries, pit-lane paths, DRS zones — the source does not supply them |
| Approximate | Corner markers remapped by progress along the previous schematic path; "not independently verified against an official FIA turn map" |
| Circuits (vertices / corners) | Albert Park 145/6, COTA 170/7, Jeddah 151/4, Las Vegas 99/5, Lusail 107/16, Monaco 159/19, Red Bull Ring 80/6, Silverstone 134/18, Spa 152/11, Suzuka 171/18 (figure-eight), Yas Marina 132/6 |
| Integrity | Each file has `checksum_sha256`, `geometry_source`, `geometry_notes`; `geometry_audit.json` summarises them |

[Code: `circuits/data/*.json`, `geometry_audit.json`]

**Placing cars.** `interpolate_track_position(circuit, progress)` walks the centreline by cumulative segment length; `resolve_driver_position` returns a coordinate and a mode — `MEASURED_GPS` (only if a measured coordinate is supplied, which no current source does), `TIMING_ESTIMATED` (from progress) or pit-lane interpolation [Code: `circuits/catalogue.py`]. On replay, `progress` after each lap is computed as `(lap × 0.17 + (21 − position) × 0.048) mod 1` [Code: `stream/projections.py`] — an illustrative placement that keeps cars ordered and moving, not a physical position. On the live feed, progress comes from mini-sector completion where available [Code: `live_timing.py::_estimate_progress`].

An earlier generation of hand-drawn geometries came from `main/scripts/generate_new_circuits.py` [Code]; the OSM-derived versions replaced them in `3c1c6ed` and `d418732` (Lusail) [History].

---

## 6. Corpus

`data/f1_corpus/corpus_manifest.json` describes "10 Most Significant Controversial Formula 1 Races from 2021 onwards": 2021 Abu Dhabi, Belgium, Great Britain, Saudi Arabia; 2022 Japan, Monaco; 2023 Australia, Austria, Las Vegas; 2024 United States — each with a `primary_controversy` text, counts and a manifest checksum (SHA-256) [Code]. An older document states that the four 2023–2024 corpus folders contain Jolpica summaries without lap timestamps and are excluded from lap modelling [Doc: ARCHITECTURE_HISTORY]; not re-verified.

## 7. Limitations

- No genuine recorded telemetry is replayed; runtime behaviour on real timing has only been exercised through the live feed.
- Captures are large and loaded fully into memory.
- Several generator scripts reference pre-reorganisation paths (`WORKSPACE_ROOT / "backend"`) and undeclared dependencies (`fastf1`, `numpy`) [Code].
- Licensing of cached third-party data (FastF1, OpenF1, Jolpica — the latter CC BY-NC-SA per older docs) for redistribution in a public repository is an open question [Doc: RESEARCH_AND_PRIOR_ART].
