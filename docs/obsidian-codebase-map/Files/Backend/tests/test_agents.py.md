---
file_id: F0085
path: main/backend/tests/test_agents.py
pre_move_path: backend/tests/test_agents.py
classification: MAIN
subsystem: Verification & Testing
category: Test
sha256: 14503bfd6a39ed6f8b2469a673705d0ab483e495bc36fc17c25579b3aa8696e0
git_status: tracked
size_bytes: 3302
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/test
---

# `main/backend/tests/test_agents.py`

> **Summary:** Active backend application, package config, tests, or contract ledger

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0085` | VERIFIED |
| **Current Path** | `main/backend/tests/test_agents.py` | VERIFIED |
| **Pre-Move Path** | `backend/tests/test_agents.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Verification & Testing]] (Verification & Testing) | VERIFIED |
| **Size** | 3,302 bytes | VERIFIED |
| **SHA-256** | `14503bfd6a39ed6f8b2469a673705d0ab483e495bc36fc17c25579b3aa8696e0` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active backend application, package config, tests, or contract ledger

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `test_event_control_agent_vsc_lifecycle_only`, `test_event_control_agent_vsc_with_driver_exposure`, `test_track_state_agent`, `test_tyre_strategy_agent_pit_window_savings`
- **External / Stdlib Packages:** `pytest`, `unittest`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/agents/event_control.py|main/backend/pulse/agents/event_control.py]] (`VERIFIED` — from pulse.agents.event_control import ...)
- **IMPORTS** -> [[Files/Backend/pulse/agents/track_state.py|main/backend/pulse/agents/track_state.py]] (`VERIFIED` — from pulse.agents.track_state import ...)
- **IMPORTS** -> [[Files/Backend/pulse/agents/tyre_strategy.py|main/backend/pulse/agents/tyre_strategy.py]] (`VERIFIED` — from pulse.agents.tyre_strategy import ...)
- **IMPORTS** -> [[Files/Backend/pulse/simulator/scenarios.py|main/backend/pulse/simulator/scenarios.py]] (`VERIFIED` — from pulse.simulator.scenarios import ...)

## Incoming Dependents & Callers

- **VERIFIED_BY** <- [[Files/Backend/pulse/agents/event_control.py|main/backend/pulse/agents/event_control.py]] (`VERIFIED` — Test module main/backend/tests/test_agents.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/agents/track_state.py|main/backend/pulse/agents/track_state.py]] (`VERIFIED` — Test module main/backend/tests/test_agents.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/agents/tyre_strategy.py|main/backend/pulse/agents/tyre_strategy.py]] (`VERIFIED` — Test module main/backend/tests/test_agents.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/simulator/scenarios.py|main/backend/pulse/simulator/scenarios.py]] (`VERIFIED` — Test module main/backend/tests/test_agents.py imports module)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
