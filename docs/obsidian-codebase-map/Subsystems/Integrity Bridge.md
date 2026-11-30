---
subsystem: Integrity Bridge
package: main/backend/pulse/integrity/
file_count: 5
tags:
  - subsystem
---

# Integrity Bridge

> Maps canonical `REPLAY` & `LIVE` (`F1_LIVE_TIMING -> F1_FOM_TIMING`) F1 `EventEnvelope`s into `5` runtime SIA contracts (`pit_speed`, `lap_time`, `sector_time`, `driver_position`, `weather_observation`), atoms, guards, and verdict assessments.

- **Canonical Location:** `main/backend/pulse/integrity/`
- **Total Mapped Artifacts:** 5 ({'MAIN': 5})
- **Navigation:** [[00 - Start Here]] · [[02 - System Architecture]] · [[Canvas/SIA Verification Architecture.canvas]] · [[Canvas/Multi-Agent Architecture.canvas]]

## Runtime Behavior & Boundaries

- [[Files/Backend/pulse/integrity/agent.py|IntegrityAgent]] throttles repetitive 1 Hz `position_report`/`vehicle_speed` heartbeats (`12s` window) and persists state via `SIAWALStore`.
- [[Files/Backend/pulse/integrity/router.py|integrity/router.py]] exposes `11` read GETs (`/summary`, `/ledger`, `/contracts`, `/decisions`, `/verdicts`, `/verdicts/{id}{,/history,/explain,/as-of}`, `/verify`, `/quarantine`) + auth-protected `POST /lab-scenario` (`3` fault drills).

## Component Inventory

## Component Inventory

| File Note | Classification | Category | Size |
|---|---|---|---|
| [[Files/Backend/pulse/integrity/__init__.py|main/backend/pulse/integrity/__init__.py]] | `MAIN` | Source | 629 B |
| [[Files/Backend/pulse/integrity/agent.py|main/backend/pulse/integrity/agent.py]] | `MAIN` | Source | 42,687 B |
| [[Files/Backend/pulse/integrity/bridge.py|main/backend/pulse/integrity/bridge.py]] | `MAIN` | Source | 18,794 B |
| [[Files/Backend/pulse/integrity/contracts.py|main/backend/pulse/integrity/contracts.py]] | `MAIN` | Source | 13,732 B |
| [[Files/Backend/pulse/integrity/router.py|main/backend/pulse/integrity/router.py]] | `MAIN` | Source | 6,113 B |
