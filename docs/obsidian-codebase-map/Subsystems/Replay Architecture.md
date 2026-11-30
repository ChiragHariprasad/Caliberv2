---
subsystem: Replay Architecture
package: main/backend/pulse/replay/
file_count: 10
tags:
  - subsystem
---

# Replay Architecture

> Checkpointed seek, deterministic replay controller (`13` sessions incl. `f1-live-current`), simulator & `StateStore`.

- **Canonical Location:** `main/backend/pulse/replay/`
- **Total Mapped Artifacts:** 11 ({'MAIN': 11})
- **Navigation:** [[00 - Start Here]] · [[02 - System Architecture]] · [[Canvas/Replay Architecture.canvas]] · [[Canvas/Master Architecture.canvas]]

## Architecture & Lifecycle

- `ReplayController` (`ALLOWED_SPEEDS = [0.25, 0.5, 1.0, 2.0, 5.0]`, `CHECKPOINT_INTERVAL = 2000`, `MAX_CHECKPOINTS_PER_SESSION = 35`) saves/restores full `StateStore`, agent states, and `IntegrityEngine.export_state()`, rebuilding locally (`publish=False`) on warm/cold seek while pausing/resuming SIA WAL writes.
- Selecting `f1-live-current` or invoking `/api/live/start` delegates live SignalR frames from [[Files/Backend/pulse/stream/live_service.py|live_service.py]] through `ReplayEventProcessor(..., publish=True)`.

```mermaid
flowchart LR
    SEL["SessionRegistry (13 sessions)\nReplay / Live / Sim / No-Data"] --> RC["ReplayController\n(ckpts every 2000, max 35)"]
    LIVE["LiveTimingService\n(f1-live-current)"] -->|"emit_live_envelope"| REP["ReplayEventProcessor\n(publish=True live | False seek)"]
    RC --> REP -->|"MEMORY / KAFKA / Local"| SS["StateStore + SIA Engine"]
```

## Component Inventory

| File Note | Classification | Category | Size |
|---|---|---|---|
| [[Files/Backend/pulse/replay/__init__.py|main/backend/pulse/replay/__init__.py]] | `MAIN` | Source | 181 B |
| [[Files/Backend/pulse/replay/controller.py|main/backend/pulse/replay/controller.py]] | `MAIN` | Source | 24,137 B |
| [[Files/Backend/pulse/replay/processor.py|main/backend/pulse/replay/processor.py]] | `MAIN` | Source | 1,888 B |
| [[Files/Backend/pulse/stream/live_service.py|main/backend/pulse/stream/live_service.py]] | `MAIN` | Source | 8,646 B |
| [[Files/Backend/pulse/sessions/__init__.py|main/backend/pulse/sessions/__init__.py]] | `MAIN` | Source | 310 B |
| [[Files/Backend/pulse/sessions/registry.py|main/backend/pulse/sessions/registry.py]] | `MAIN` | Source | 13,564 B |
| [[Files/Backend/pulse/simulator/__init__.py|main/backend/pulse/simulator/__init__.py]] | `MAIN` | Source | 240 B |
| [[Files/Backend/pulse/simulator/runner.py|main/backend/pulse/simulator/runner.py]] | `MAIN` | Source | 4,843 B |
| [[Files/Backend/pulse/simulator/scenarios.py|main/backend/pulse/simulator/scenarios.py]] | `MAIN` | Source | 6,058 B |
| [[Files/Backend/pulse/state/__init__.py|main/backend/pulse/state/__init__.py]] | `MAIN` | Source | 103 B |
| [[Files/Backend/pulse/state/store.py|main/backend/pulse/state/store.py]] | `MAIN` | Source | 32,998 B |
