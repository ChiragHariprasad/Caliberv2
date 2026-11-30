---
file_id: F0042
path: main/backend/pulse/integrity/agent.py
pre_move_path: backend/pulse/integrity/agent.py
classification: MAIN
subsystem: Integrity Bridge
category: Source
sha256: ff29e921604cd6f9afe5e6b5c351978a44117e81dd1b4a35384bc1b1533fd226
git_status: tracked
size_bytes: 42687
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/backend/pulse/integrity/agent.py`

> **Summary:** IntegrityAgent (Agent 6): SIA Core v3 decision-scoped integrity evaluation.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0042` | VERIFIED |
| **Current Path** | `main/backend/pulse/integrity/agent.py` | VERIFIED |
| **Pre-Move Path** | `backend/pulse/integrity/agent.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Integrity Bridge]] (Integrity Bridge) | VERIFIED |
| **Size** | 42,687 bytes | VERIFIED |
| **SHA-256** | `ff29e921604cd6f9afe5e6b5c351978a44117e81dd1b4a35384bc1b1533fd226` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active Agent 06 SIA Core v3 integration bridge and SQLite WAL host

## Purpose, Responsibilities & Known Boundaries

- **Purpose:** Translates incoming canonical `EventEnvelope`s (`REPLAY`, `SIMULATED`, and `LIVE` SignalR events) into `sia_core_v3` `EvidenceAtom`s, `ReferenceFact`s, and `GuardFact`s, runs `IntegrityEngine.tick(K)`, persists revision chains into `SIAWALStore` (`settings.sia_wal_path`), and emits `INTEGRITY_ASSESSMENT` findings to `Agent 05`.
- **Throttling & Performance:** Throttles repetitive 1 Hz `position_report`/`vehicle_speed` heartbeats (`12s` window) cleanly; in sustained streaming (`~129 ms` p50), per-event `sync_engine()` SQLite WAL rewrites are the primary throughput governor (`~9.67–11.04 ev/s` Tier 2 ceiling).
- **Known Boundary (`DEF-03`):** Forwards scalar `integrity_state` + `finality_status` inside `Finding.result` rather than complete `EvalOutput.content` vectors.
- **Related Diagrams:** [[Canvas/SIA Verification Architecture.canvas]] · [[Canvas/Multi-Agent Architecture.canvas]] · [[Canvas/Database and WAL Topology.canvas]]

## Code Surface & Environment

- **Classes / Types:** `IntegrityAgent`
- **Top-Level Functions / Exports:** `_enum_or_str`
- **External / Stdlib Packages:** `__future__`, `logging`, `pathlib`, `time`, `typing`, `uuid`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/agents/base.py|main/backend/pulse/agents/base.py]] (`VERIFIED` — from pulse.agents.base import ...)
- **IMPORTS** -> [[Files/Backend/pulse/contracts.py|main/backend/pulse/contracts.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** -> [[Files/Backend/pulse/integrity/bridge.py|main/backend/pulse/integrity/bridge.py]] (`VERIFIED` — from pulse.integrity.bridge import ...)
- **IMPORTS** -> [[Files/Backend/pulse/integrity/contracts.py|main/backend/pulse/integrity/contracts.py]] (`VERIFIED` — from pulse.integrity.contracts import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/__init__.py|main/sia_core_v3/sia_core/__init__.py]] (`VERIFIED` — from sia_core import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/evaluator.py|main/sia_core_v3/sia_core/evaluator.py]] (`VERIFIED` — from sia_core.evaluator import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/verdict.py|main/sia_core_v3/sia_core/verdict.py]] (`VERIFIED` — from sia_core.verdict import ...)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_integrity.py|main/backend/tests/test_integrity.py]] (`VERIFIED` — Test module main/backend/tests/test_integrity.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_phase_h_verification.py|main/backend/tests/test_phase_h_verification.py]] (`VERIFIED` — Test module main/backend/tests/test_phase_h_verification.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_phase_i_replay_and_durability.py|main/backend/tests/test_phase_i_replay_and_durability.py]] (`VERIFIED` — Test module main/backend/tests/test_phase_i_replay_and_durability.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_replay_processing.py|main/backend/tests/test_replay_processing.py]] (`VERIFIED` — Test module main/backend/tests/test_replay_processing.py imports module)
- **VERIFIED_BY** -> [[Files/SIA/tests/test_sia_durability_and_hardening.py|main/sia_core_v3/tests/test_sia_durability_and_hardening.py]] (`VERIFIED` — Test module main/sia_core_v3/tests/test_sia_durability_and_hardening.py imports module)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/Backend/pulse/agents/__init__.py|main/backend/pulse/agents/__init__.py]] (`VERIFIED` — from pulse.integrity.agent import ...)
- **IMPORTS** <- [[Files/Backend/pulse/integrity/router.py|main/backend/pulse/integrity/router.py]] (`VERIFIED` — from pulse.integrity.agent import ...)
- **IMPORTS** <- [[Files/Backend/pulse/main.py|main/backend/pulse/main.py]] (`VERIFIED` — from pulse.integrity.agent import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_integrity.py|main/backend/tests/test_integrity.py]] (`VERIFIED` — from pulse.integrity.agent import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_phase_h_verification.py|main/backend/tests/test_phase_h_verification.py]] (`VERIFIED` — from pulse.integrity.agent import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_phase_i_replay_and_durability.py|main/backend/tests/test_phase_i_replay_and_durability.py]] (`VERIFIED` — from pulse.integrity.agent import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_replay_processing.py|main/backend/tests/test_replay_processing.py]] (`VERIFIED` — from pulse.integrity.agent import ...)
- **IMPORTS** <- [[Files/Scripts/benchmark_phase_j_kafka_sustained.py|main/scripts/benchmark_phase_j_kafka_sustained.py]] (`VERIFIED` — from pulse.integrity.agent import ...)
- **IMPORTS** <- [[Files/Scripts/benchmark_phase_j_replay.py|main/scripts/benchmark_phase_j_replay.py]] (`VERIFIED` — from pulse.integrity.agent import ...)
- **IMPORTS** <- [[Files/Scripts/benchmark_pipeline_latency.py|main/scripts/benchmark_pipeline_latency.py]] (`VERIFIED` — from pulse.integrity.agent import ...)
- **IMPORTS** <- [[Files/SIA/tests/test_sia_durability_and_hardening.py|main/sia_core_v3/tests/test_sia_durability_and_hardening.py]] (`VERIFIED` — from pulse.integrity.agent import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
