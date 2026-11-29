---
file_id: F0055
path: main/backend/pulse/simulator/runner.py
pre_move_path: backend/pulse/simulator/runner.py
classification: MAIN
subsystem: Replay & State
category: Source
sha256: d96cbc89966e2d6ce5a8bb1ee33eff71ead30818dc1a58dbf2368657de554eae
git_status: tracked
size_bytes: 4843
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/backend/pulse/simulator/runner.py`

> **Summary:** Active backend application, package config, tests, or contract ledger

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0055` | VERIFIED |
| **Current Path** | `main/backend/pulse/simulator/runner.py` | VERIFIED |
| **Pre-Move Path** | `backend/pulse/simulator/runner.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Replay Architecture]] (Replay & State) | VERIFIED |
| **Size** | 4,843 bytes | VERIFIED |
| **SHA-256** | `d96cbc89966e2d6ce5a8bb1ee33eff71ead30818dc1a58dbf2368657de554eae` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active backend application, package config, tests, or contract ledger

## Architectural Role & Verified Behaviour

`simulator/runner.py` implements `ScenarioRunner` (`get_scenario_runner`), injecting deterministic scenario sequences (`simulator/scenarios.py`) into `PulseEventBus` across replay, verification, and SIA Logic Lab fault scenarios.

- **Links:** [[Subsystems/Replay Architecture]], [[Files/Backend/pulse/api/router.py]], [[Files/Backend/pulse/stream/bus.py]]

## Code Surface & Environment

- **Classes / Types:** `ScenarioRunner`
- **Top-Level Functions / Exports:** `get_scenario_runner`
- **External / Stdlib Packages:** `__future__`, `asyncio`, `logging`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/contracts.py|main/backend/pulse/contracts.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** -> [[Files/Backend/pulse/simulator/scenarios.py|main/backend/pulse/simulator/scenarios.py]] (`VERIFIED` — from pulse.simulator.scenarios import ...)
- **IMPORTS** -> [[Files/Backend/pulse/stream/bus.py|main/backend/pulse/stream/bus.py]] (`VERIFIED` — from pulse.stream.bus import ...)
- **IMPORTS** -> [[Files/Backend/pulse/topics.py|main/backend/pulse/topics.py]] (`VERIFIED` — from pulse.topics import ...)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_simulator.py|main/backend/tests/test_simulator.py]] (`VERIFIED` — Test module main/backend/tests/test_simulator.py imports module)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/Backend/pulse/api/router.py|main/backend/pulse/api/router.py]] (`VERIFIED` — from pulse.simulator.runner import ...)
- **IMPORTS** <- [[Files/Backend/pulse/main.py|main/backend/pulse/main.py]] (`VERIFIED` — from pulse.simulator.runner import ...)
- **IMPORTS** <- [[Files/Backend/pulse/simulator/__init__.py|main/backend/pulse/simulator/__init__.py]] (`VERIFIED` — from pulse.simulator.runner import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_simulator.py|main/backend/tests/test_simulator.py]] (`VERIFIED` — from pulse.simulator.runner import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
