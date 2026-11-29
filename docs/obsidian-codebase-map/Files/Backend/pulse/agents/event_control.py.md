---
file_id: F0012
path: main/backend/pulse/agents/event_control.py
pre_move_path: backend/pulse/agents/event_control.py
classification: MAIN
subsystem: Specialist Agents
category: Source
sha256: 152559c8080f728229d39472eed2dcbd98ff702758447f3b342267c3b8ae8d5f
git_status: tracked
size_bytes: 21434
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/backend/pulse/agents/event_control.py`

> **Summary:** Active backend application, package config, tests, or contract ledger

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0012` | VERIFIED |
| **Current Path** | `main/backend/pulse/agents/event_control.py` | VERIFIED |
| **Pre-Move Path** | `backend/pulse/agents/event_control.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Multi Agent System]] (Specialist Agents) | VERIFIED |
| **Size** | 21,434 bytes | VERIFIED |
| **SHA-256** | `152559c8080f728229d39472eed2dcbd98ff702758447f3b342267c3b8ae8d5f` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active Agent 01 race control & session status classifier

## Purpose, Algorithm & Runtime Role

- Subscribes to `RACE_CONTROL`, `TRACK_STATUS`, `SESSION_STATUS`, and `INCIDENT` events; parses FIA/timing strings (`SC`, `VSC`, `RED FLAG`, `TRACK CLEAR`, `PENALTY`, `RETIRED`, `DRS`) into structured `RACE_EVENT_LIFECYCLE` / `DRIVER_EVENT_EXPOSURE` findings emitted to `Agent 05`.
- **Related Diagrams:** [[Canvas/Multi-Agent Architecture.canvas]] · [[Canvas/Runtime Pipeline Flow.canvas]]

## Code Surface & Environment

- **Classes / Types:** `EventControlAgent`
- **Top-Level Functions / Exports:** None
- **External / Stdlib Packages:** `__future__`, `logging`, `time`, `typing`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/agents/base.py|main/backend/pulse/agents/base.py]] (`VERIFIED` — from pulse.agents.base import ...)
- **IMPORTS** -> [[Files/Backend/pulse/contracts.py|main/backend/pulse/contracts.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** -> [[Files/Backend/pulse/topics.py|main/backend/pulse/topics.py]] (`VERIFIED` — from pulse.topics import ...)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_agents.py|main/backend/tests/test_agents.py]] (`VERIFIED` — Test module main/backend/tests/test_agents.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_fault_injection.py|main/backend/tests/test_fault_injection.py]] (`VERIFIED` — Test module main/backend/tests/test_fault_injection.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_multi_agent_pipeline.py|main/backend/tests/test_multi_agent_pipeline.py]] (`VERIFIED` — Test module main/backend/tests/test_multi_agent_pipeline.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_phase4_reliability.py|main/backend/tests/test_phase4_reliability.py]] (`VERIFIED` — Test module main/backend/tests/test_phase4_reliability.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_replay_processing.py|main/backend/tests/test_replay_processing.py]] (`VERIFIED` — Test module main/backend/tests/test_replay_processing.py imports module)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/Backend/pulse/agents/__init__.py|main/backend/pulse/agents/__init__.py]] (`VERIFIED` — from pulse.agents.event_control import ...)
- **IMPORTS** <- [[Files/Backend/pulse/main.py|main/backend/pulse/main.py]] (`VERIFIED` — from pulse.agents.event_control import ...)
- **IMPORTS** <- [[Files/Backend/pulse/testing/orchestrator.py|main/backend/pulse/testing/orchestrator.py]] (`VERIFIED` — from pulse.agents.event_control import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_agents.py|main/backend/tests/test_agents.py]] (`VERIFIED` — from pulse.agents.event_control import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_fault_injection.py|main/backend/tests/test_fault_injection.py]] (`VERIFIED` — from pulse.agents.event_control import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_multi_agent_pipeline.py|main/backend/tests/test_multi_agent_pipeline.py]] (`VERIFIED` — from pulse.agents.event_control import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_phase4_reliability.py|main/backend/tests/test_phase4_reliability.py]] (`VERIFIED` — from pulse.agents.event_control import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_replay_processing.py|main/backend/tests/test_replay_processing.py]] (`VERIFIED` — from pulse.agents.event_control import ...)
- **IMPORTS** <- [[Files/Scripts/benchmark_phase_j_kafka_sustained.py|main/scripts/benchmark_phase_j_kafka_sustained.py]] (`VERIFIED` — from pulse.agents.event_control import ...)
- **IMPORTS** <- [[Files/Scripts/benchmark_pipeline_latency.py|main/scripts/benchmark_pipeline_latency.py]] (`VERIFIED` — from pulse.agents.event_control import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
