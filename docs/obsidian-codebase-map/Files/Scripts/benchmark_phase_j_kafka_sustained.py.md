---
file_id: F0646
path: main/scripts/benchmark_phase_j_kafka_sustained.py
pre_move_path: scripts/benchmark_phase_j_kafka_sustained.py
classification: MAIN
subsystem: Operational Scripts
category: Script
sha256: d040a4609d210da6858a547d3850bac9497d32f932db943681fdda7161a6bec0
git_status: tracked
size_bytes: 27379
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/script
---

# `main/scripts/benchmark_phase_j_kafka_sustained.py`

> **Summary:** Phase J Distributed System Release Validation: Broker vs E2E Analytics Throughput.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0646` | VERIFIED |
| **Current Path** | `main/scripts/benchmark_phase_j_kafka_sustained.py` | VERIFIED |
| **Pre-Move Path** | `scripts/benchmark_phase_j_kafka_sustained.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Verification & Testing]] (Operational Scripts) | VERIFIED |
| **Size** | 27,379 bytes | VERIFIED |
| **SHA-256** | `d040a4609d210da6858a547d3850bac9497d32f932db943681fdda7161a6bec0` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active benchmark, acquisition, documentation guard, or validation script

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `_rss_mb`, `_ensure_temp_topic`, `_flink_snapshot`, `_tier1_broker_and_drain`, `_load_sample_envelopes`, `_tier2_sustained_flink_e2e`, `main`
- **External / Stdlib Packages:** `__future__`, `asyncio`, `confluent_kafka`, `datetime`, `gc`, `json`, `os`, `pathlib`, `psutil`, `statistics`, `tempfile`, `threading`, `time`, `typing`, `urllib`
- **Environment Variable Keys:** `PULSE_TRANSPORT_MODE`

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/agents/event_control.py|main/backend/pulse/agents/event_control.py]] (`VERIFIED` — from pulse.agents.event_control import ...)
- **IMPORTS** -> [[Files/Backend/pulse/agents/fusion.py|main/backend/pulse/agents/fusion.py]] (`VERIFIED` — from pulse.agents.fusion import ...)
- **IMPORTS** -> [[Files/Backend/pulse/agents/track_state.py|main/backend/pulse/agents/track_state.py]] (`VERIFIED` — from pulse.agents.track_state import ...)
- **IMPORTS** -> [[Files/Backend/pulse/agents/tyre_strategy.py|main/backend/pulse/agents/tyre_strategy.py]] (`VERIFIED` — from pulse.agents.tyre_strategy import ...)
- **IMPORTS** -> [[Files/Backend/pulse/agents/vehicle_response.py|main/backend/pulse/agents/vehicle_response.py]] (`VERIFIED` — from pulse.agents.vehicle_response import ...)
- **IMPORTS** -> [[Files/Backend/pulse/contracts.py|main/backend/pulse/contracts.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** -> [[Files/Backend/pulse/integrity/agent.py|main/backend/pulse/integrity/agent.py]] (`VERIFIED` — from pulse.integrity.agent import ...)
- **IMPORTS** -> [[Files/Backend/pulse/state/store.py|main/backend/pulse/state/store.py]] (`VERIFIED` — from pulse.state.store import ...)
- **IMPORTS** -> [[Files/Backend/pulse/stream/bus.py|main/backend/pulse/stream/bus.py]] (`VERIFIED` — from pulse.stream.bus import ...)
- **IMPORTS** -> [[Files/Backend/pulse/stream/kafka_io.py|main/backend/pulse/stream/kafka_io.py]] (`VERIFIED` — from pulse.stream.kafka_io import ...)
- **IMPORTS** -> [[Files/Backend/pulse/topics.py|main/backend/pulse/topics.py]] (`VERIFIED` — from pulse.topics import ...)
- **WRITES_REPORT** -> [[Files/Reports/benchmarks/phase_j_kafka_sustained.json|reports/benchmarks/phase_j_kafka_sustained.json]] (`VERIFIED` — Path reference matching phase_j_kafka_sustained\.json)

## Incoming Dependents & Callers

- None recorded within indexed project-owned files.

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
