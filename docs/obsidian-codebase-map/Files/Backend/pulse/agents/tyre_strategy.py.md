---
file_id: F0015
path: main/backend/pulse/agents/tyre_strategy.py
pre_move_path: backend/pulse/agents/tyre_strategy.py
classification: MAIN
subsystem: Specialist Agents
category: Source
sha256: 1cc19cfb62ee9f2894004acce9621da987786bfaa2d288702d91dc3a283f1b5e
git_status: tracked
size_bytes: 20223
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/backend/pulse/agents/tyre_strategy.py`

> **Summary:** Active backend application, package config, tests, or contract ledger

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0015` | VERIFIED |
| **Current Path** | `main/backend/pulse/agents/tyre_strategy.py` | VERIFIED |
| **Pre-Move Path** | `backend/pulse/agents/tyre_strategy.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Multi Agent System]] (Specialist Agents) | VERIFIED |
| **Size** | 20,223 bytes | VERIFIED |
| **SHA-256** | `1cc19cfb62ee9f2894004acce9621da987786bfaa2d288702d91dc3a283f1b5e` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active Agent 04 tyre degradation & pit-window advisory analyzer

## Purpose, Algorithm & Runtime Role

- Tracks stint age and compound (`S`/`M`/`H`/`I`/`W`); fits `FuelCompensatedDegradationModel` (`>= 5` inliers and `>= 3` lap span required for `DRIVER_STINT_CALIBRATED`, otherwise `INSUFFICIENT_SAMPLES`); runs bounded `PitWindowStrategySimulator` (`strategy_scope="ADVISORY_LOCAL_PIT_WINDOW_ONLY"`, `is_globally_optimal=False`) under Green (`21.5s`), VSC (`11.0s`), and SC (`8.5s` backend prior).
- **Related Diagrams:** [[Canvas/Multi-Agent Architecture.canvas]] · [[Canvas/Verification and Research Evidence.canvas]]

## Code Surface & Environment

- **Classes / Types:** `TyreStrategyAgent`
- **Top-Level Functions / Exports:** None
- **External / Stdlib Packages:** `__future__`, `collections`, `logging`, `time`, `typing`, `uuid`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/agents/base.py|main/backend/pulse/agents/base.py]] (`VERIFIED` — from pulse.agents.base import ...)
- **IMPORTS** -> [[Files/Backend/pulse/analytics/pace_and_tyre.py|main/backend/pulse/analytics/pace_and_tyre.py]] (`VERIFIED` — from pulse.analytics.pace_and_tyre import ...)
- **IMPORTS** -> [[Files/Backend/pulse/contracts.py|main/backend/pulse/contracts.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** -> [[Files/Backend/pulse/topics.py|main/backend/pulse/topics.py]] (`VERIFIED` — from pulse.topics import ...)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_agents.py|main/backend/tests/test_agents.py]] (`VERIFIED` — Test module main/backend/tests/test_agents.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_multi_agent_pipeline.py|main/backend/tests/test_multi_agent_pipeline.py]] (`VERIFIED` — Test module main/backend/tests/test_multi_agent_pipeline.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_phase3_f1_scientific.py|main/backend/tests/test_phase3_f1_scientific.py]] (`VERIFIED` — Test module main/backend/tests/test_phase3_f1_scientific.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_phase_i_scientific_semantics.py|main/backend/tests/test_phase_i_scientific_semantics.py]] (`VERIFIED` — Test module main/backend/tests/test_phase_i_scientific_semantics.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_replay_processing.py|main/backend/tests/test_replay_processing.py]] (`VERIFIED` — Test module main/backend/tests/test_replay_processing.py imports module)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/Backend/pulse/agents/__init__.py|main/backend/pulse/agents/__init__.py]] (`VERIFIED` — from pulse.agents.tyre_strategy import ...)
- **IMPORTS** <- [[Files/Backend/pulse/main.py|main/backend/pulse/main.py]] (`VERIFIED` — from pulse.agents.tyre_strategy import ...)
- **IMPORTS** <- [[Files/Backend/pulse/testing/orchestrator.py|main/backend/pulse/testing/orchestrator.py]] (`VERIFIED` — from pulse.agents.tyre_strategy import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_agents.py|main/backend/tests/test_agents.py]] (`VERIFIED` — from pulse.agents.tyre_strategy import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_multi_agent_pipeline.py|main/backend/tests/test_multi_agent_pipeline.py]] (`VERIFIED` — from pulse.agents.tyre_strategy import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_phase3_f1_scientific.py|main/backend/tests/test_phase3_f1_scientific.py]] (`VERIFIED` — from pulse.agents.tyre_strategy import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_phase_i_scientific_semantics.py|main/backend/tests/test_phase_i_scientific_semantics.py]] (`VERIFIED` — from pulse.agents.tyre_strategy import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_replay_processing.py|main/backend/tests/test_replay_processing.py]] (`VERIFIED` — from pulse.agents.tyre_strategy import ...)
- **IMPORTS** <- [[Files/Scripts/benchmark_phase_j_kafka_sustained.py|main/scripts/benchmark_phase_j_kafka_sustained.py]] (`VERIFIED` — from pulse.agents.tyre_strategy import ...)
- **IMPORTS** <- [[Files/Scripts/benchmark_pipeline_latency.py|main/scripts/benchmark_pipeline_latency.py]] (`VERIFIED` — from pulse.agents.tyre_strategy import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
