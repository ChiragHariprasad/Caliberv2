---
file_id: F0056
path: main/backend/pulse/simulator/scenarios.py
pre_move_path: backend/pulse/simulator/scenarios.py
classification: MAIN
subsystem: Replay & State
category: Source
sha256: 8367b2247e2ce618976fdfc789d4b076d827229b766c3aa0ad12de15ed6c6dae
git_status: tracked
size_bytes: 6058
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/backend/pulse/simulator/scenarios.py`

> **Summary:** Active backend application, package config, tests, or contract ledger

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0056` | VERIFIED |
| **Current Path** | `main/backend/pulse/simulator/scenarios.py` | VERIFIED |
| **Pre-Move Path** | `backend/pulse/simulator/scenarios.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Replay Architecture]] (Replay & State) | VERIFIED |
| **Size** | 6,058 bytes | VERIFIED |
| **SHA-256** | `8367b2247e2ce618976fdfc789d4b076d827229b766c3aa0ad12de15ed6c6dae` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active backend application, package config, tests, or contract ledger

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `create_envelope`, `build_vsc_scenario`
- **External / Stdlib Packages:** `__future__`, `datetime`, `typing`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/contracts.py|main/backend/pulse/contracts.py]] (`VERIFIED` — from pulse.contracts import ...)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_agents.py|main/backend/tests/test_agents.py]] (`VERIFIED` — Test module main/backend/tests/test_agents.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_simulator.py|main/backend/tests/test_simulator.py]] (`VERIFIED` — Test module main/backend/tests/test_simulator.py imports module)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/Backend/pulse/replay/controller.py|main/backend/pulse/replay/controller.py]] (`VERIFIED` — from pulse.simulator.scenarios import ...)
- **IMPORTS** <- [[Files/Backend/pulse/simulator/__init__.py|main/backend/pulse/simulator/__init__.py]] (`VERIFIED` — from pulse.simulator.scenarios import ...)
- **IMPORTS** <- [[Files/Backend/pulse/simulator/runner.py|main/backend/pulse/simulator/runner.py]] (`VERIFIED` — from pulse.simulator.scenarios import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_agents.py|main/backend/tests/test_agents.py]] (`VERIFIED` — from pulse.simulator.scenarios import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_simulator.py|main/backend/tests/test_simulator.py]] (`VERIFIED` — from pulse.simulator.scenarios import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
