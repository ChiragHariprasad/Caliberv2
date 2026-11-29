---
file_id: F0070
path: main/backend/pulse/testing/orchestrator.py
pre_move_path: backend/pulse/testing/orchestrator.py
classification: MAIN
subsystem: Verification & Testing
category: Source
sha256: fd106893f7324df3a2f8d605d96d454568d70ffb87225ea1ee96f0a0f36f486e
git_status: tracked
size_bytes: 64758
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/backend/pulse/testing/orchestrator.py`

> **Summary:** Active backend application, package config, tests, or contract ledger

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0070` | VERIFIED |
| **Current Path** | `main/backend/pulse/testing/orchestrator.py` | VERIFIED |
| **Pre-Move Path** | `backend/pulse/testing/orchestrator.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Verification & Testing]] (Verification & Testing) | VERIFIED |
| **Size** | 64,758 bytes | VERIFIED |
| **SHA-256** | `fd106893f7324df3a2f8d605d96d454568d70ffb87225ea1ee96f0a0f36f486e` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active backend application, package config, tests, or contract ledger

## Architectural Role & Verified Behaviour

`testing/orchestrator.py` implements `VerticalSliceVerifier`, running the staged E2E backend + streaming + specialist pipeline + SIA/state verification suite and emitting `reports/e2e_report.json`, `pipeline_trace.json`, and `stage_reconciliation.csv`.

- **Links:** [[Subsystems/Verification & Testing]], [[Files/Backend/pulse/agents/fusion.py]], [[Files/Backend/pulse/stream/flink/manager.py]]

## Code Surface & Environment

- **Classes / Types:** `StageMetrics`, `VerificationResult`, `VerticalSliceVerifier`
- **Top-Level Functions / Exports:** None
- **External / Stdlib Packages:** `__future__`, `asyncio`, `confluent_kafka`, `csv`, `datetime`, `hashlib`, `httpx`, `json`, `logging`, `pathlib`, `pydantic`, `shutil`, `time`, `typing`, `uuid`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/agents/event_control.py|main/backend/pulse/agents/event_control.py]] (`VERIFIED` — from pulse.agents.event_control import ...)
- **IMPORTS** -> [[Files/Backend/pulse/agents/fusion.py|main/backend/pulse/agents/fusion.py]] (`VERIFIED` — from pulse.agents.fusion import ...)
- **IMPORTS** -> [[Files/Backend/pulse/agents/track_state.py|main/backend/pulse/agents/track_state.py]] (`VERIFIED` — from pulse.agents.track_state import ...)
- **IMPORTS** -> [[Files/Backend/pulse/agents/tyre_strategy.py|main/backend/pulse/agents/tyre_strategy.py]] (`VERIFIED` — from pulse.agents.tyre_strategy import ...)
- **IMPORTS** -> [[Files/Backend/pulse/agents/vehicle_response.py|main/backend/pulse/agents/vehicle_response.py]] (`VERIFIED` — from pulse.agents.vehicle_response import ...)
- **IMPORTS** -> [[Files/Backend/pulse/config.py|main/backend/pulse/config.py]] (`VERIFIED` — from pulse.config import ...)
- **IMPORTS** -> [[Files/Backend/pulse/contracts.py|main/backend/pulse/contracts.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** -> [[Files/Backend/pulse/state/store.py|main/backend/pulse/state/store.py]] (`VERIFIED` — from pulse.state.store import ...)
- **IMPORTS** -> [[Files/Backend/pulse/stream/bus.py|main/backend/pulse/stream/bus.py]] (`VERIFIED` — from pulse.stream.bus import ...)
- **IMPORTS** -> [[Files/Backend/pulse/stream/flink/manager.py|main/backend/pulse/stream/flink/manager.py]] (`VERIFIED` — from pulse.stream.flink.manager import ...)
- **IMPORTS** -> [[Files/Backend/pulse/stream/kafka_client.py|main/backend/pulse/stream/kafka_client.py]] (`VERIFIED` — from pulse.stream.kafka_client import ...)
- **IMPORTS** -> [[Files/Backend/pulse/topics.py|main/backend/pulse/topics.py]] (`VERIFIED` — from pulse.topics import ...)
- **READS_CAPTURE** -> [[Files/Captures/f1-2023-silverstone-race/envelopes.jsonl|captures/f1-2023-silverstone-race/envelopes.jsonl]] (`VERIFIED` — Path reference matching captures/f1-2023-silverstone-race)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_phase4_reliability.py|main/backend/tests/test_phase4_reliability.py]] (`VERIFIED` — Test module main/backend/tests/test_phase4_reliability.py imports module)
- **WRITES_REPORT** -> [[Files/Reports/f1_scientific_eval.json|reports/f1_scientific_eval.json]] (`VERIFIED` — Path reference matching reports/f1_scientific_eval\.json)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/Backend/pulse/testing/run_e2e.py|main/backend/pulse/testing/run_e2e.py]] (`VERIFIED` — from pulse.testing.orchestrator import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_phase4_reliability.py|main/backend/tests/test_phase4_reliability.py]] (`VERIFIED` — from pulse.testing.orchestrator import ...)
- **IMPORTS** <- [[Files/Scripts/benchmark_kafka_production.py|main/scripts/benchmark_kafka_production.py]] (`VERIFIED` — from pulse.testing.orchestrator import ...)
- **IMPORTS** <- [[Files/Scripts/benchmark_pipeline_latency.py|main/scripts/benchmark_pipeline_latency.py]] (`VERIFIED` — from pulse.testing.orchestrator import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
