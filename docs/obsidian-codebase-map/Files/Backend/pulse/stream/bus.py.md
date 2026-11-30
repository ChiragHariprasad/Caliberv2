---
file_id: F0060
path: main/backend/pulse/stream/bus.py
pre_move_path: backend/pulse/stream/bus.py
classification: MAIN
subsystem: Kafka & Flink Streaming
category: Source
sha256: a796776786bb128be53cf337e45bea18281e528b42619f4808bc8f6def688888
git_status: tracked
size_bytes: 3640
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/backend/pulse/stream/bus.py`

> **Summary:** Active backend application, package config, tests, or contract ledger

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0060` | VERIFIED |
| **Current Path** | `main/backend/pulse/stream/bus.py` | VERIFIED |
| **Pre-Move Path** | `backend/pulse/stream/bus.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Kafka Pipeline]] (Kafka & Flink Streaming) | VERIFIED |
| **Size** | 3,640 bytes | VERIFIED |
| **SHA-256** | `a796776786bb128be53cf337e45bea18281e528b42619f4808bc8f6def688888` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active backend application, package config, tests, or contract ledger

## Architectural Role & Verified Behaviour

`bus.py` provides `PulseEventBus` (`get_event_bus`), the runtime fan-out broker abstraction bridging either the asyncio in-memory bus or Confluent Kafka / `aiokafka` transport (`kafka_client.py`) across `main.py`, specialist agents (`agents/base.py`), `ReplayController`, and `PulseSimulator`.

- **Links:** [[Subsystems/Kafka Pipeline]], [[Files/Backend/pulse/stream/kafka_client.py]], [[Files/Backend/pulse/agents/base.py]], [[Files/Backend/pulse/replay/controller.py]]

## Code Surface & Environment

- **Classes / Types:** `_BrokerProtocol`, `PulseEventBus`
- **Top-Level Functions / Exports:** `get_event_bus`
- **External / Stdlib Packages:** `__future__`, `asyncio`, `collections`, `contextlib`, `contextvars`, `logging`, `typing`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/stream/kafka_client.py|main/backend/pulse/stream/kafka_client.py]] (`VERIFIED` — from pulse.stream.kafka_client import ...)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_fault_injection.py|main/backend/tests/test_fault_injection.py]] (`VERIFIED` — Test module main/backend/tests/test_fault_injection.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_phase4_reliability.py|main/backend/tests/test_phase4_reliability.py]] (`VERIFIED` — Test module main/backend/tests/test_phase4_reliability.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_replay_processing.py|main/backend/tests/test_replay_processing.py]] (`VERIFIED` — Test module main/backend/tests/test_replay_processing.py imports module)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/Backend/pulse/agents/base.py|main/backend/pulse/agents/base.py]] (`VERIFIED` — from pulse.stream.bus import ...)
- **IMPORTS** <- [[Files/Backend/pulse/main.py|main/backend/pulse/main.py]] (`VERIFIED` — from pulse.stream.bus import ...)
- **IMPORTS** <- [[Files/Backend/pulse/replay/controller.py|main/backend/pulse/replay/controller.py]] (`VERIFIED` — from pulse.stream.bus import ...)
- **IMPORTS** <- [[Files/Backend/pulse/simulator/runner.py|main/backend/pulse/simulator/runner.py]] (`VERIFIED` — from pulse.stream.bus import ...)
- **IMPORTS** <- [[Files/Backend/pulse/stream/__init__.py|main/backend/pulse/stream/__init__.py]] (`VERIFIED` — from pulse.stream.bus import ...)
- **IMPORTS** <- [[Files/Backend/pulse/testing/orchestrator.py|main/backend/pulse/testing/orchestrator.py]] (`VERIFIED` — from pulse.stream.bus import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_fault_injection.py|main/backend/tests/test_fault_injection.py]] (`VERIFIED` — from pulse.stream.bus import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_phase4_reliability.py|main/backend/tests/test_phase4_reliability.py]] (`VERIFIED` — from pulse.stream.bus import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_replay_processing.py|main/backend/tests/test_replay_processing.py]] (`VERIFIED` — from pulse.stream.bus import ...)
- **IMPORTS** <- [[Files/Scripts/benchmark_phase_j_kafka_sustained.py|main/scripts/benchmark_phase_j_kafka_sustained.py]] (`VERIFIED` — from pulse.stream.bus import ...)
- **IMPORTS** <- [[Files/Scripts/benchmark_pipeline_latency.py|main/scripts/benchmark_pipeline_latency.py]] (`VERIFIED` — import pulse.stream.bus)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
