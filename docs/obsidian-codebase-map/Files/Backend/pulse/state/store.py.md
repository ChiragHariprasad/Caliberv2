---
file_id: F0058
path: main/backend/pulse/state/store.py
pre_move_path: backend/pulse/state/store.py
classification: MAIN
subsystem: Replay & State
category: Source
sha256: 01ae13b4c5860372781adc2f7687304b82e7c95c33cffb50b62965a87eaedb74
git_status: tracked
size_bytes: 32998
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/backend/pulse/state/store.py`

> **Summary:** Active backend application, package config, tests, or contract ledger

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0058` | VERIFIED |
| **Current Path** | `main/backend/pulse/state/store.py` | VERIFIED |
| **Pre-Move Path** | `backend/pulse/state/store.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Replay Architecture]] (Replay & State) | VERIFIED |
| **Size** | 32,998 bytes | VERIFIED |
| **SHA-256** | `01ae13b4c5860372781adc2f7687304b82e7c95c33cffb50b62965a87eaedb74` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active thread-safe StateStore, event deduplicator & bounded SSE broadcaster

## Purpose, Data Flow & Limits

- **Purpose:** Holds live projected race snapshot state (`RaceStateProjector`), assessment supersession transitions (`SUPERSEDED`), retired run tracking (`deque(maxlen=500)`), duplicate event-ID suppression (`deque(maxlen=20000)`), `500`-event SSE history ring buffer, and atomic `try_add_listener(Settings.max_sse_listeners)` listener management (`64` cap -> HTTP `429`).
- **SSE Events:** Broadcasts `SNAPSHOT`, `PING`, and `9` update event types including `LIVE_TIMING_UPDATED` (`d418732`).
- **Related Diagrams:** [[Canvas/Replay Architecture.canvas]] · [[Canvas/Master Architecture.canvas]] · [[Canvas/PULSE Backend Dependency Graph.canvas]]

## Code Surface & Environment

- **Classes / Types:** `StateStore`
- **Top-Level Functions / Exports:** `get_state_store`
- **External / Stdlib Packages:** `__future__`, `asyncio`, `collections`, `datetime`, `json`, `logging`, `pathlib`, `pickle`, `time`, `typing`, `uuid`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/config.py|main/backend/pulse/config.py]] (`VERIFIED` — from pulse.config import ...)
- **IMPORTS** -> [[Files/Backend/pulse/contracts.py|main/backend/pulse/contracts.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** -> [[Files/Backend/pulse/sessions/registry.py|main/backend/pulse/sessions/registry.py]] (`VERIFIED` — from pulse.sessions.registry import ...)
- **IMPORTS** -> [[Files/Backend/pulse/stream/kafka_client.py|main/backend/pulse/stream/kafka_client.py]] (`VERIFIED` — from pulse.stream.kafka_client import ...)
- **IMPORTS** -> [[Files/Backend/pulse/stream/projections.py|main/backend/pulse/stream/projections.py]] (`VERIFIED` — from pulse.stream.projections import ...)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_circuits_and_operations.py|main/backend/tests/test_circuits_and_operations.py]] (`VERIFIED` — Test module main/backend/tests/test_circuits_and_operations.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_integrity.py|main/backend/tests/test_integrity.py]] (`VERIFIED` — Test module main/backend/tests/test_integrity.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_phase10_audit_regressions.py|main/backend/tests/test_phase10_audit_regressions.py]] (`VERIFIED` — Test module main/backend/tests/test_phase10_audit_regressions.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_phase3_contracts_and_integration.py|main/backend/tests/test_phase3_contracts_and_integration.py]] (`VERIFIED` — Test module main/backend/tests/test_phase3_contracts_and_integration.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_phase4_reliability.py|main/backend/tests/test_phase4_reliability.py]] (`VERIFIED` — Test module main/backend/tests/test_phase4_reliability.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_phase6_replay_and_api_isolation.py|main/backend/tests/test_phase6_replay_and_api_isolation.py]] (`VERIFIED` — Test module main/backend/tests/test_phase6_replay_and_api_isolation.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_phase_h_verification.py|main/backend/tests/test_phase_h_verification.py]] (`VERIFIED` — Test module main/backend/tests/test_phase_h_verification.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_phase_i_scientific_semantics.py|main/backend/tests/test_phase_i_scientific_semantics.py]] (`VERIFIED` — Test module main/backend/tests/test_phase_i_scientific_semantics.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_phase_j_security.py|main/backend/tests/test_phase_j_security.py]] (`VERIFIED` — Test module main/backend/tests/test_phase_j_security.py imports module)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/Backend/pulse/agents/base.py|main/backend/pulse/agents/base.py]] (`VERIFIED` — from pulse.state.store import ...)
- **IMPORTS** <- [[Files/Backend/pulse/agents/fusion.py|main/backend/pulse/agents/fusion.py]] (`VERIFIED` — from pulse.state.store import ...)
- **IMPORTS** <- [[Files/Backend/pulse/api/router.py|main/backend/pulse/api/router.py]] (`VERIFIED` — from pulse.state.store import ...)
- **IMPORTS** <- [[Files/Backend/pulse/integrity/router.py|main/backend/pulse/integrity/router.py]] (`VERIFIED` — from pulse.state.store import ...)
- **IMPORTS** <- [[Files/Backend/pulse/main.py|main/backend/pulse/main.py]] (`VERIFIED` — from pulse.state.store import ...)
- **IMPORTS** <- [[Files/Backend/pulse/replay/controller.py|main/backend/pulse/replay/controller.py]] (`VERIFIED` — from pulse.state.store import ...)
- **IMPORTS** <- [[Files/Backend/pulse/state/__init__.py|main/backend/pulse/state/__init__.py]] (`VERIFIED` — from pulse.state.store import ...)
- **IMPORTS** <- [[Files/Backend/pulse/testing/orchestrator.py|main/backend/pulse/testing/orchestrator.py]] (`VERIFIED` — from pulse.state.store import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_circuits_and_operations.py|main/backend/tests/test_circuits_and_operations.py]] (`VERIFIED` — from pulse.state.store import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_integrity.py|main/backend/tests/test_integrity.py]] (`VERIFIED` — from pulse.state.store import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_phase10_audit_regressions.py|main/backend/tests/test_phase10_audit_regressions.py]] (`VERIFIED` — from pulse.state.store import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_phase3_contracts_and_integration.py|main/backend/tests/test_phase3_contracts_and_integration.py]] (`VERIFIED` — from pulse.state.store import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_phase4_reliability.py|main/backend/tests/test_phase4_reliability.py]] (`VERIFIED` — from pulse.state.store import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_phase6_replay_and_api_isolation.py|main/backend/tests/test_phase6_replay_and_api_isolation.py]] (`VERIFIED` — from pulse.state.store import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_phase_h_verification.py|main/backend/tests/test_phase_h_verification.py]] (`VERIFIED` — from pulse.state.store import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_phase_i_scientific_semantics.py|main/backend/tests/test_phase_i_scientific_semantics.py]] (`VERIFIED` — from pulse.state.store import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_phase_j_security.py|main/backend/tests/test_phase_j_security.py]] (`VERIFIED` — from pulse.state.store import ...)
- **IMPORTS** <- [[Files/Scripts/benchmark_phase_i_replay.py|main/scripts/benchmark_phase_i_replay.py]] (`VERIFIED` — from pulse.state.store import ...)
- **IMPORTS** <- [[Files/Scripts/benchmark_phase_j_kafka_sustained.py|main/scripts/benchmark_phase_j_kafka_sustained.py]] (`VERIFIED` — from pulse.state.store import ...)
- **IMPORTS** <- [[Files/Scripts/benchmark_phase_j_replay.py|main/scripts/benchmark_phase_j_replay.py]] (`VERIFIED` — from pulse.state.store import ...)
- **IMPORTS** <- [[Files/Scripts/benchmark_pipeline_latency.py|main/scripts/benchmark_pipeline_latency.py]] (`VERIFIED` — import pulse.state.store)
- **IMPORTS** <- [[Files/Scripts/profile_cold_seek.py|main/scripts/profile_cold_seek.py]] (`VERIFIED` — from pulse.state.store import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
