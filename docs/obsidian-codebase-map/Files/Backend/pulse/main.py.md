---
file_id: F0048
path: main/backend/pulse/main.py
pre_move_path: backend/pulse/main.py
classification: MAIN
subsystem: Backend API & App
category: Source
sha256: ec6fae522e482bd6686bc6840f77b003724e844f65123b1316c7684e43fb7163
git_status: tracked
size_bytes: 20997
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/backend/pulse/main.py`

> **Summary:** Active backend application, package config, tests, or contract ledger

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0048` | VERIFIED |
| **Current Path** | `main/backend/pulse/main.py` | VERIFIED |
| **Pre-Move Path** | `backend/pulse/main.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/PULSE Backend]] (Backend API & App) | VERIFIED |
| **Size** | 20,997 bytes | VERIFIED |
| **SHA-256** | `ec6fae522e482bd6686bc6840f77b003724e844f65123b1316c7684e43fb7163` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active backend application, package config, tests, or contract ledger

## Purpose, Data Flow & Runtime Role

- **Application Entrypoint:** Defines FastAPI `create_app()` and `lifespan()` mounting REST `api_router`, `integrity_router`, and CORS middleware restricted to `settings.cors_origin_list`.
- **Lifecycle Orchestration:** Enforces `settings.validate_security_posture()`, ensures Kafka topics & Flink `normalizer-v3` job when `transport_mode == "KAFKA"`, instantiates Agents `01–05` + `IntegrityAgent(06)` with `settings.sia_wal_path`, connects consumer group `"pulse-backend-normalised-consumer-v2"` (`enable.auto.commit=False`) paired with `IdempotentVerdictSink("data/pulse_verdicts.sqlite")`, configures `ReplayController`, and wires `LiveTimingService.set_emitter(emit_live_envelope)` (`d418732`).
- **Caveats & Importance:** Primary runtime wiring hub. Note hardcoded `"data/pulse_verdicts.sqlite"` path and `"pulse-backend-normalised-consumer-v2"` consumer group (non-2PC coordination with `sia_ledger.sqlite`), paused replay backlog cap (`deque(maxlen=5000)`), and retired-run tombstone filtering.
- **Related Diagrams:** [[Canvas/Master Architecture.canvas]] · [[Canvas/PULSE Backend Dependency Graph.canvas]] · [[Canvas/Runtime Pipeline Flow.canvas]]

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `lifespan`, `create_app`
- **External / Stdlib Packages:** `__future__`, `aiokafka`, `asyncio`, `collections`, `contextlib`, `fastapi`, `json`, `logging`, `pathlib`, `typing`, `uvicorn`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/agents/event_control.py|main/backend/pulse/agents/event_control.py]] (`VERIFIED` — from pulse.agents.event_control import ...)
- **IMPORTS** -> [[Files/Backend/pulse/agents/fusion.py|main/backend/pulse/agents/fusion.py]] (`VERIFIED` — from pulse.agents.fusion import ...)
- **IMPORTS** -> [[Files/Backend/pulse/agents/track_state.py|main/backend/pulse/agents/track_state.py]] (`VERIFIED` — from pulse.agents.track_state import ...)
- **IMPORTS** -> [[Files/Backend/pulse/agents/tyre_strategy.py|main/backend/pulse/agents/tyre_strategy.py]] (`VERIFIED` — from pulse.agents.tyre_strategy import ...)
- **IMPORTS** -> [[Files/Backend/pulse/agents/vehicle_response.py|main/backend/pulse/agents/vehicle_response.py]] (`VERIFIED` — from pulse.agents.vehicle_response import ...)
- **IMPORTS** -> [[Files/Backend/pulse/api/router.py|main/backend/pulse/api/router.py]] (`VERIFIED` — from pulse.api.router import ...)
- **IMPORTS** -> [[Files/Backend/pulse/config.py|main/backend/pulse/config.py]] (`VERIFIED` — from pulse.config import ...)
- **IMPORTS** -> [[Files/Backend/pulse/contracts.py|main/backend/pulse/contracts.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** -> [[Files/Backend/pulse/integrity/agent.py|main/backend/pulse/integrity/agent.py]] (`VERIFIED` — from pulse.integrity.agent import ...)
- **IMPORTS** -> [[Files/Backend/pulse/integrity/router.py|main/backend/pulse/integrity/router.py]] (`VERIFIED` — from pulse.integrity.router import ...)
- **IMPORTS** -> [[Files/Backend/pulse/replay/controller.py|main/backend/pulse/replay/controller.py]] (`VERIFIED` — from pulse.replay.controller import ...)
- **IMPORTS** -> [[Files/Backend/pulse/replay/processor.py|main/backend/pulse/replay/processor.py]] (`VERIFIED` — from pulse.replay.processor import ...)
- **IMPORTS** -> [[Files/Backend/pulse/simulator/runner.py|main/backend/pulse/simulator/runner.py]] (`VERIFIED` — from pulse.simulator.runner import ...)
- **IMPORTS** -> [[Files/Backend/pulse/state/store.py|main/backend/pulse/state/store.py]] (`VERIFIED` — from pulse.state.store import ...)
- **IMPORTS** -> [[Files/Backend/pulse/stream/bus.py|main/backend/pulse/stream/bus.py]] (`VERIFIED` — from pulse.stream.bus import ...)
- **IMPORTS** -> [[Files/Backend/pulse/stream/flink/manager.py|main/backend/pulse/stream/flink/manager.py]] (`VERIFIED` — from pulse.stream.flink.manager import ...)
- **IMPORTS** -> [[Files/Backend/pulse/stream/kafka_client.py|main/backend/pulse/stream/kafka_client.py]] (`VERIFIED` — from pulse.stream.kafka_client import ...)
- **IMPORTS** -> [[Files/Backend/pulse/stream/kafka_io.py|main/backend/pulse/stream/kafka_io.py]] (`VERIFIED` — from pulse.stream.kafka_io import ...)
- **IMPORTS** -> [[Files/Backend/pulse/stream/normalizer.py|main/backend/pulse/stream/normalizer.py]] (`VERIFIED` — from pulse.stream.normalizer import ...)
- **IMPORTS** -> [[Files/Backend/pulse/topics.py|main/backend/pulse/topics.py]] (`VERIFIED` — from pulse.topics import ...)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_api.py|main/backend/tests/test_api.py]] (`VERIFIED` — Test module main/backend/tests/test_api.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_circuits_and_operations.py|main/backend/tests/test_circuits_and_operations.py]] (`VERIFIED` — Test module main/backend/tests/test_circuits_and_operations.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_integrity.py|main/backend/tests/test_integrity.py]] (`VERIFIED` — Test module main/backend/tests/test_integrity.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_phase10_audit_regressions.py|main/backend/tests/test_phase10_audit_regressions.py]] (`VERIFIED` — Test module main/backend/tests/test_phase10_audit_regressions.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_phase3_contracts_and_integration.py|main/backend/tests/test_phase3_contracts_and_integration.py]] (`VERIFIED` — Test module main/backend/tests/test_phase3_contracts_and_integration.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_phase4_2_streaming.py|main/backend/tests/test_phase4_2_streaming.py]] (`VERIFIED` — Test module main/backend/tests/test_phase4_2_streaming.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_phase6_replay_and_api_isolation.py|main/backend/tests/test_phase6_replay_and_api_isolation.py]] (`VERIFIED` — Test module main/backend/tests/test_phase6_replay_and_api_isolation.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_phase_h_verification.py|main/backend/tests/test_phase_h_verification.py]] (`VERIFIED` — Test module main/backend/tests/test_phase_h_verification.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_phase_j_security.py|main/backend/tests/test_phase_j_security.py]] (`VERIFIED` — Test module main/backend/tests/test_phase_j_security.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_replay_processing.py|main/backend/tests/test_replay_processing.py]] (`VERIFIED` — Test module main/backend/tests/test_replay_processing.py imports module)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/Backend/tests/test_api.py|main/backend/tests/test_api.py]] (`VERIFIED` — from pulse.main import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_circuits_and_operations.py|main/backend/tests/test_circuits_and_operations.py]] (`VERIFIED` — from pulse.main import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_integrity.py|main/backend/tests/test_integrity.py]] (`VERIFIED` — from pulse.main import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_phase10_audit_regressions.py|main/backend/tests/test_phase10_audit_regressions.py]] (`VERIFIED` — from pulse.main import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_phase3_contracts_and_integration.py|main/backend/tests/test_phase3_contracts_and_integration.py]] (`VERIFIED` — from pulse.main import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_phase4_2_streaming.py|main/backend/tests/test_phase4_2_streaming.py]] (`VERIFIED` — from pulse.main import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_phase6_replay_and_api_isolation.py|main/backend/tests/test_phase6_replay_and_api_isolation.py]] (`VERIFIED` — from pulse.main import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_phase_h_verification.py|main/backend/tests/test_phase_h_verification.py]] (`VERIFIED` — from pulse.main import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_phase_j_security.py|main/backend/tests/test_phase_j_security.py]] (`VERIFIED` — from pulse.main import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_replay_processing.py|main/backend/tests/test_replay_processing.py]] (`VERIFIED` — from pulse.main import ...)
- **IMPORTS** <- [[Files/Scripts/benchmark_phase_i_replay.py|main/scripts/benchmark_phase_i_replay.py]] (`VERIFIED` — from pulse.main import ...)
- **IMPORTS** <- [[Files/Scripts/benchmark_phase_j_replay.py|main/scripts/benchmark_phase_j_replay.py]] (`VERIFIED` — from pulse.main import ...)
- **IMPORTS** <- [[Files/Scripts/benchmark_pipeline_latency.py|main/scripts/benchmark_pipeline_latency.py]] (`VERIFIED` — from pulse.main import ...)
- **IMPORTS** <- [[Files/Scripts/profile_cold_seek.py|main/scripts/profile_cold_seek.py]] (`VERIFIED` — from pulse.main import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
