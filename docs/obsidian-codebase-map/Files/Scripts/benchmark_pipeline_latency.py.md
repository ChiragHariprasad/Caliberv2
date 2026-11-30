---
file_id: F0648
path: main/scripts/benchmark_pipeline_latency.py
pre_move_path: scripts/benchmark_pipeline_latency.py
classification: MAIN
subsystem: Operational Scripts
category: Script
sha256: c8e9c717872a27a46a62d5b6420486fd3d98cdd9d31dbfce3a68c9e3076f0ebe
git_status: tracked
size_bytes: 26526
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/script
---

# `main/scripts/benchmark_pipeline_latency.py`

> **Summary:** Comprehensive benchmark & reconciliation suite for the PULSE Formula 1 streaming pipeline.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0648` | VERIFIED |
| **Current Path** | `main/scripts/benchmark_pipeline_latency.py` | VERIFIED |
| **Pre-Move Path** | `scripts/benchmark_pipeline_latency.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Verification & Testing]] (Operational Scripts) | VERIFIED |
| **Size** | 26,526 bytes | VERIFIED |
| **SHA-256** | `c8e9c717872a27a46a62d5b6420486fd3d98cdd9d31dbfce3a68c9e3076f0ebe` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active benchmark, acquisition, documentation guard, or validation script

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `get_process_rss_mb`, `capture_docker_stats`, `compute_stats`, `benchmark_per_event_layers`, `benchmark_seek_wal_and_snapshot`, `benchmark_full_pipeline_multi_runs`, `main`
- **External / Stdlib Packages:** `__future__`, `argparse`, `asyncio`, `ctypes`, `datetime`, `fastapi`, `json`, `logging`, `math`, `os`, `pathlib`, `statistics`, `subprocess`, `tempfile`, `time`, `typing`, `uuid`
- **Environment Variable Keys:** `PULSE_SIA_WAL_PATH`, `PULSE_TRANSPORT_MODE`

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/agents/event_control.py|main/backend/pulse/agents/event_control.py]] (`VERIFIED` — from pulse.agents.event_control import ...)
- **IMPORTS** -> [[Files/Backend/pulse/agents/fusion.py|main/backend/pulse/agents/fusion.py]] (`VERIFIED` — from pulse.agents.fusion import ...)
- **IMPORTS** -> [[Files/Backend/pulse/agents/track_state.py|main/backend/pulse/agents/track_state.py]] (`VERIFIED` — from pulse.agents.track_state import ...)
- **IMPORTS** -> [[Files/Backend/pulse/agents/tyre_strategy.py|main/backend/pulse/agents/tyre_strategy.py]] (`VERIFIED` — from pulse.agents.tyre_strategy import ...)
- **IMPORTS** -> [[Files/Backend/pulse/agents/vehicle_response.py|main/backend/pulse/agents/vehicle_response.py]] (`VERIFIED` — from pulse.agents.vehicle_response import ...)
- **IMPORTS** -> [[Files/Backend/pulse/config.py|main/backend/pulse/config.py]] (`VERIFIED` — from pulse.config import ...)
- **IMPORTS** -> [[Files/Backend/pulse/contracts.py|main/backend/pulse/contracts.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** -> [[Files/Backend/pulse/integrity/agent.py|main/backend/pulse/integrity/agent.py]] (`VERIFIED` — from pulse.integrity.agent import ...)
- **IMPORTS** -> [[Files/Backend/pulse/main.py|main/backend/pulse/main.py]] (`VERIFIED` — from pulse.main import ...)
- **IMPORTS** -> [[Files/Backend/pulse/replay/controller.py|main/backend/pulse/replay/controller.py]] (`VERIFIED` — import pulse.replay.controller)
- **IMPORTS** -> [[Files/Backend/pulse/state/store.py|main/backend/pulse/state/store.py]] (`VERIFIED` — import pulse.state.store)
- **IMPORTS** -> [[Files/Backend/pulse/stream/bus.py|main/backend/pulse/stream/bus.py]] (`VERIFIED` — import pulse.stream.bus)
- **IMPORTS** -> [[Files/Backend/pulse/stream/flink/manager.py|main/backend/pulse/stream/flink/manager.py]] (`VERIFIED` — from pulse.stream.flink.manager import ...)
- **IMPORTS** -> [[Files/Backend/pulse/stream/kafka_client.py|main/backend/pulse/stream/kafka_client.py]] (`VERIFIED` — from pulse.stream.kafka_client import ...)
- **IMPORTS** -> [[Files/Backend/pulse/stream/kafka_io.py|main/backend/pulse/stream/kafka_io.py]] (`VERIFIED` — from pulse.stream.kafka_io import ...)
- **IMPORTS** -> [[Files/Backend/pulse/testing/orchestrator.py|main/backend/pulse/testing/orchestrator.py]] (`VERIFIED` — from pulse.testing.orchestrator import ...)
- **IMPORTS** -> [[Files/Backend/pulse/topics.py|main/backend/pulse/topics.py]] (`VERIFIED` — from pulse.topics import ...)
- **READS_CAPTURE** -> [[Files/Captures/f1-2023-silverstone-race/envelopes.jsonl|captures/f1-2023-silverstone-race/envelopes.jsonl]] (`VERIFIED` — Path reference matching captures/f1-2023-silverstone-race)
- **WRITES_REPORT** -> [[Files/Reports/pipeline_latency_report.json|reports/pipeline_latency_report.json]] (`VERIFIED` — Path reference matching reports/pipeline_latency_report\.json)

## Incoming Dependents & Callers

- None recorded within indexed project-owned files.

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
