---
file_id: F0013
path: main/backend/pulse/agents/fusion.py
pre_move_path: backend/pulse/agents/fusion.py
classification: MAIN
subsystem: Specialist Agents
category: Source
sha256: b1173af2506b4951a91b95891c5e7ea797012c8358ab11506c034498f1f73c4e
git_status: tracked
size_bytes: 31657
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/backend/pulse/agents/fusion.py`

> **Summary:** Active backend application, package config, tests, or contract ledger

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0013` | VERIFIED |
| **Current Path** | `main/backend/pulse/agents/fusion.py` | VERIFIED |
| **Pre-Move Path** | `backend/pulse/agents/fusion.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Multi Agent System]] (Specialist Agents) | VERIFIED |
| **Size** | 31,657 bytes | VERIFIED |
| **SHA-256** | `b1173af2506b4951a91b95891c5e7ea797012c8358ab11506c034498f1f73c4e` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active Agent 05 cross-domain fusion engine & epistemic policy gate

## Purpose, Algorithm & Known Caveats

- **Purpose:** Fuses findings from Agents `01–04` plus `INTEGRITY_ASSESSMENT` alerts from Agent `06` (`IntegrityAgent`), tracks active race regimes, creates/supersedes driver `Assessment` cards (`v1 -> v2 -> ...`), and enforces the 5-state `FindingStatus` confirmation gate (`OBSERVED`, `PROVISIONAL`, `CONFIRMED`, `REJECTED`, `SUPERSEDED`).
- **Known Boundary (`DEF-03`):** Currently keys `_integrity_alerts` by `(session_id, driver_num)` rather than `(session_id, driver_num, contract_id)` and inspects scalar `(integrity_state, finality_status)` without consuming multidimensional `EvalOutput.content` vectors.
- **Related Diagrams:** [[Canvas/Multi-Agent Architecture.canvas]] · [[Canvas/Runtime Pipeline Flow.canvas]] · [[Canvas/Master Architecture.canvas]]

## Code Surface & Environment

- **Classes / Types:** `ConsequenceFusionEngine`
- **Top-Level Functions / Exports:** None
- **External / Stdlib Packages:** `__future__`, `collections`, `logging`, `time`, `typing`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/agents/base.py|main/backend/pulse/agents/base.py]] (`VERIFIED` — from pulse.agents.base import ...)
- **IMPORTS** -> [[Files/Backend/pulse/contracts.py|main/backend/pulse/contracts.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** -> [[Files/Backend/pulse/state/store.py|main/backend/pulse/state/store.py]] (`VERIFIED` — from pulse.state.store import ...)
- **IMPORTS** -> [[Files/Backend/pulse/topics.py|main/backend/pulse/topics.py]] (`VERIFIED` — from pulse.topics import ...)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_fusion.py|main/backend/tests/test_fusion.py]] (`VERIFIED` — Test module main/backend/tests/test_fusion.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_multi_agent_pipeline.py|main/backend/tests/test_multi_agent_pipeline.py]] (`VERIFIED` — Test module main/backend/tests/test_multi_agent_pipeline.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_phase4_reliability.py|main/backend/tests/test_phase4_reliability.py]] (`VERIFIED` — Test module main/backend/tests/test_phase4_reliability.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_replay_processing.py|main/backend/tests/test_replay_processing.py]] (`VERIFIED` — Test module main/backend/tests/test_replay_processing.py imports module)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/Backend/pulse/agents/__init__.py|main/backend/pulse/agents/__init__.py]] (`VERIFIED` — from pulse.agents.fusion import ...)
- **IMPORTS** <- [[Files/Backend/pulse/analytics/baseline_comparison.py|main/backend/pulse/analytics/baseline_comparison.py]] (`VERIFIED` — from pulse.agents.fusion import ...)
- **IMPORTS** <- [[Files/Backend/pulse/main.py|main/backend/pulse/main.py]] (`VERIFIED` — from pulse.agents.fusion import ...)
- **IMPORTS** <- [[Files/Backend/pulse/testing/orchestrator.py|main/backend/pulse/testing/orchestrator.py]] (`VERIFIED` — from pulse.agents.fusion import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_fusion.py|main/backend/tests/test_fusion.py]] (`VERIFIED` — from pulse.agents.fusion import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_multi_agent_pipeline.py|main/backend/tests/test_multi_agent_pipeline.py]] (`VERIFIED` — from pulse.agents.fusion import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_phase4_reliability.py|main/backend/tests/test_phase4_reliability.py]] (`VERIFIED` — from pulse.agents.fusion import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_replay_processing.py|main/backend/tests/test_replay_processing.py]] (`VERIFIED` — from pulse.agents.fusion import ...)
- **IMPORTS** <- [[Files/Scripts/benchmark_phase_j_kafka_sustained.py|main/scripts/benchmark_phase_j_kafka_sustained.py]] (`VERIFIED` — from pulse.agents.fusion import ...)
- **IMPORTS** <- [[Files/Scripts/benchmark_pipeline_latency.py|main/scripts/benchmark_pipeline_latency.py]] (`VERIFIED` — from pulse.agents.fusion import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
