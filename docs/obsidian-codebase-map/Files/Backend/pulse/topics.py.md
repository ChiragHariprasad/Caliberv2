---
file_id: F0072
path: main/backend/pulse/topics.py
pre_move_path: backend/pulse/topics.py
classification: MAIN
subsystem: Backend API & App
category: Source
sha256: 7c9c882b549604af3322d1185c4670e1fa042f10ed6be13152324ca799980ebd
git_status: tracked
size_bytes: 3698
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/backend/pulse/topics.py`

> **Summary:** Versioned Kafka topic names and routing helpers.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0072` | VERIFIED |
| **Current Path** | `main/backend/pulse/topics.py` | VERIFIED |
| **Pre-Move Path** | `backend/pulse/topics.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/PULSE Backend]] (Backend API & App) | VERIFIED |
| **Size** | 3,698 bytes | VERIFIED |
| **SHA-256** | `7c9c882b549604af3322d1185c4670e1fa042f10ed6be13152324ca799980ebd` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active backend application, package config, tests, or contract ledger

## Purpose, Topic Inventory & Routing Role

- **Purpose:** Authoritative runtime definition of `29` versioned `pulse.*` topics across `6` channel families (`9` `RAW_TOPICS`, `5` `NORMALISED_TOPICS`, `3` `FEATURE_TOPICS`, `6` `AGENT_TOPICS`, `4` `INTELLIGENCE_TOPICS`, `2` `OPS_TOPICS`).
- **Routing:** `raw_topic_for_event()` maps canonical `EventEnvelope.event_type` -> raw Kafka topic; `routing_key()` computes partition affinity (`session|driver_number` or `session|track`).
- **Caveat:** Includes `pulse.agent.integrity.findings.v1`, which is currently omitted from `build_topic_catalogue()` inside [[Files/Backend/pulse/stream/kafka_io.py|kafka_io.py]] (`DEF-02`).
- **Related Diagrams:** [[Canvas/Kafka and Flink Streaming Graph.canvas]] · [[Canvas/PULSE Backend Dependency Graph.canvas]]

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `raw_topic_for_event`, `routing_key`
- **External / Stdlib Packages:** None
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **VERIFIED_BY** -> [[Files/Backend/tests/test_fault_injection.py|main/backend/tests/test_fault_injection.py]] (`VERIFIED` — Test module main/backend/tests/test_fault_injection.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_phase4_reliability.py|main/backend/tests/test_phase4_reliability.py]] (`VERIFIED` — Test module main/backend/tests/test_phase4_reliability.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_phase_h_verification.py|main/backend/tests/test_phase_h_verification.py]] (`VERIFIED` — Test module main/backend/tests/test_phase_h_verification.py imports module)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/Backend/pulse/agents/event_control.py|main/backend/pulse/agents/event_control.py]] (`VERIFIED` — from pulse.topics import ...)
- **IMPORTS** <- [[Files/Backend/pulse/agents/fusion.py|main/backend/pulse/agents/fusion.py]] (`VERIFIED` — from pulse.topics import ...)
- **IMPORTS** <- [[Files/Backend/pulse/agents/track_state.py|main/backend/pulse/agents/track_state.py]] (`VERIFIED` — from pulse.topics import ...)
- **IMPORTS** <- [[Files/Backend/pulse/agents/tyre_strategy.py|main/backend/pulse/agents/tyre_strategy.py]] (`VERIFIED` — from pulse.topics import ...)
- **IMPORTS** <- [[Files/Backend/pulse/agents/vehicle_response.py|main/backend/pulse/agents/vehicle_response.py]] (`VERIFIED` — from pulse.topics import ...)
- **IMPORTS** <- [[Files/Backend/pulse/main.py|main/backend/pulse/main.py]] (`VERIFIED` — from pulse.topics import ...)
- **IMPORTS** <- [[Files/Backend/pulse/replay/controller.py|main/backend/pulse/replay/controller.py]] (`VERIFIED` — from pulse.topics import ...)
- **IMPORTS** <- [[Files/Backend/pulse/replay/processor.py|main/backend/pulse/replay/processor.py]] (`VERIFIED` — from pulse.topics import ...)
- **IMPORTS** <- [[Files/Backend/pulse/simulator/runner.py|main/backend/pulse/simulator/runner.py]] (`VERIFIED` — from pulse.topics import ...)
- **IMPORTS** <- [[Files/Backend/pulse/stream/kafka_client.py|main/backend/pulse/stream/kafka_client.py]] (`VERIFIED` — from pulse.topics import ...)
- **IMPORTS** <- [[Files/Backend/pulse/stream/normalizer.py|main/backend/pulse/stream/normalizer.py]] (`VERIFIED` — from pulse.topics import ...)
- **IMPORTS** <- [[Files/Backend/pulse/testing/orchestrator.py|main/backend/pulse/testing/orchestrator.py]] (`VERIFIED` — from pulse.topics import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_fault_injection.py|main/backend/tests/test_fault_injection.py]] (`VERIFIED` — from pulse.topics import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_phase4_reliability.py|main/backend/tests/test_phase4_reliability.py]] (`VERIFIED` — from pulse.topics import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_phase_h_verification.py|main/backend/tests/test_phase_h_verification.py]] (`VERIFIED` — from pulse.topics import ...)
- **IMPORTS** <- [[Files/Scripts/benchmark_phase_j_kafka_sustained.py|main/scripts/benchmark_phase_j_kafka_sustained.py]] (`VERIFIED` — from pulse.topics import ...)
- **IMPORTS** <- [[Files/Scripts/benchmark_pipeline_latency.py|main/scripts/benchmark_pipeline_latency.py]] (`VERIFIED` — from pulse.topics import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
