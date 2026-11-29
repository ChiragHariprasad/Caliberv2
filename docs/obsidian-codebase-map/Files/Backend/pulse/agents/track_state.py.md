---
file_id: F0014
path: main/backend/pulse/agents/track_state.py
pre_move_path: backend/pulse/agents/track_state.py
classification: MAIN
subsystem: Specialist Agents
category: Source
sha256: b5427828aa9aa8836222e48ff4ad536a1d6d398d6a55b5b31ea84042b546e74c
git_status: tracked
size_bytes: 11743
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/backend/pulse/agents/track_state.py`

> **Summary:** Active backend application, package config, tests, or contract ledger

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0014` | VERIFIED |
| **Current Path** | `main/backend/pulse/agents/track_state.py` | VERIFIED |
| **Pre-Move Path** | `backend/pulse/agents/track_state.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Multi Agent System]] (Specialist Agents) | VERIFIED |
| **Size** | 11,743 bytes | VERIFIED |
| **SHA-256** | `b5427828aa9aa8836222e48ff4ad536a1d6d398d6a55b5b31ea84042b546e74c` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active Agent 02 sector hazard & weather surface state analyzer

## Purpose, Algorithm & Runtime Role

- Processes `WEATHER`, `TRACK_STATUS`, `SECTOR_STATUS`, and flag events into per-sector grip/surface regimes (`DRY`, `DAMP`, `WET`, hazard warnings) and emits `TRACK_CONDITION_STATE` / `WEATHER_TRANSITION` findings to `Agent 05`.
- **Related Diagrams:** [[Canvas/Multi-Agent Architecture.canvas]] · [[Canvas/Runtime Pipeline Flow.canvas]]

## Code Surface & Environment

- **Classes / Types:** `TrackStateAgent`
- **Top-Level Functions / Exports:** None
- **External / Stdlib Packages:** `__future__`, `logging`, `time`, `typing`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/agents/base.py|main/backend/pulse/agents/base.py]] (`VERIFIED` — from pulse.agents.base import ...)
- **IMPORTS** -> [[Files/Backend/pulse/contracts.py|main/backend/pulse/contracts.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** -> [[Files/Backend/pulse/topics.py|main/backend/pulse/topics.py]] (`VERIFIED` — from pulse.topics import ...)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_agents.py|main/backend/tests/test_agents.py]] (`VERIFIED` — Test module main/backend/tests/test_agents.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_multi_agent_pipeline.py|main/backend/tests/test_multi_agent_pipeline.py]] (`VERIFIED` — Test module main/backend/tests/test_multi_agent_pipeline.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_replay_processing.py|main/backend/tests/test_replay_processing.py]] (`VERIFIED` — Test module main/backend/tests/test_replay_processing.py imports module)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/Backend/pulse/agents/__init__.py|main/backend/pulse/agents/__init__.py]] (`VERIFIED` — from pulse.agents.track_state import ...)
- **IMPORTS** <- [[Files/Backend/pulse/main.py|main/backend/pulse/main.py]] (`VERIFIED` — from pulse.agents.track_state import ...)
- **IMPORTS** <- [[Files/Backend/pulse/testing/orchestrator.py|main/backend/pulse/testing/orchestrator.py]] (`VERIFIED` — from pulse.agents.track_state import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_agents.py|main/backend/tests/test_agents.py]] (`VERIFIED` — from pulse.agents.track_state import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_multi_agent_pipeline.py|main/backend/tests/test_multi_agent_pipeline.py]] (`VERIFIED` — from pulse.agents.track_state import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_replay_processing.py|main/backend/tests/test_replay_processing.py]] (`VERIFIED` — from pulse.agents.track_state import ...)
- **IMPORTS** <- [[Files/Scripts/benchmark_phase_j_kafka_sustained.py|main/scripts/benchmark_phase_j_kafka_sustained.py]] (`VERIFIED` — from pulse.agents.track_state import ...)
- **IMPORTS** <- [[Files/Scripts/benchmark_pipeline_latency.py|main/scripts/benchmark_pipeline_latency.py]] (`VERIFIED` — from pulse.agents.track_state import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
