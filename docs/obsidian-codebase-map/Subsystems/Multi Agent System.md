---
subsystem: Multi Agent System
package: main/backend/pulse/agents/
file_count: 7
tags:
  - subsystem
---

# Multi Agent System

> Five streaming specialist agents (`01–05`) plus SIA Integrity Agent `06` (`main/backend/pulse/agents/` & `integrity/`).

- **Canonical Location:** `main/backend/pulse/agents/`
- **Total Mapped Artifacts:** 7 (`pulse/agents/*`) + Integrity Agent `06` (`pulse/integrity/agent.py`)
- **Navigation:** [[00 - Start Here]] · [[02 - System Architecture]] · [[Canvas/Multi-Agent Architecture.canvas]] · [[Canvas/Master Architecture.canvas]]

## Interaction Sequence & Runtime Notes

```mermaid
sequenceDiagram
    participant E as Canonical EventEnvelope
    participant A14 as Agents 01-04 (Event, Track, Vehicle, Tyre)
    participant A6 as Agent 06 IntegrityAgent (SIA Core v3)
    participant A5 as Agent 05 ConsequenceFusionEngine
    participant SS as StateStore + SSE

    E->>A14: Race Control, Weather, Laps, Stints
    E->>A6: EvidenceAtom / ReferenceFact -> SIA WAL
    A14->>A5: Domain Findings (clean_air_status, pit delta, deg)
    A6->>A5: INTEGRITY_ASSESSMENT (integrity_state, finality_status)
    A5->>SS: Apply FindingStatus Gate -> Supersede Driver Assessment
```

- **Important Distinctions:** Runtime executes Agents `01–06` above; `main/calibre_core/agents/` (`A1–A5`) are companion offline archetypes, and `pulse/intelligence/groq_client.py` (`GroqRaceAnalyst`) is unimported at runtime.
- **Fusion Boundary:** `ConsequenceFusionEngine` currently consumes scalar `(integrity_state, finality_status)` keyed by `(session_id, driver_num)` rather than multidimensional per-contract vectors (`EvalOutput.content`).

## Component Inventory

| File Note | Classification | Category | Size |
|---|---|---|---|
| [[Files/Backend/pulse/agents/__init__.py|main/backend/pulse/agents/__init__.py]] | `MAIN` | Source | 652 B |
| [[Files/Backend/pulse/agents/base.py|main/backend/pulse/agents/base.py]] | `MAIN` | Source | 7,310 B |
| [[Files/Backend/pulse/agents/event_control.py|main/backend/pulse/agents/event_control.py]] | `MAIN` | Source | 21,434 B |
| [[Files/Backend/pulse/agents/fusion.py|main/backend/pulse/agents/fusion.py]] | `MAIN` | Source | 31,657 B |
| [[Files/Backend/pulse/agents/track_state.py|main/backend/pulse/agents/track_state.py]] | `MAIN` | Source | 11,743 B |
| [[Files/Backend/pulse/agents/tyre_strategy.py|main/backend/pulse/agents/tyre_strategy.py]] | `MAIN` | Source | 20,223 B |
| [[Files/Backend/pulse/agents/vehicle_response.py|main/backend/pulse/agents/vehicle_response.py]] | `MAIN` | Source | 14,631 B |
