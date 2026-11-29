---
file_id: F0098
path: main/backend/tests/test_phase3_contracts_and_integration.py
pre_move_path: backend/tests/test_phase3_contracts_and_integration.py
classification: MAIN
subsystem: Verification & Testing
category: Test
sha256: 4721be244f9f12b3e2a233fe28624a8f7241a5b2bb62d105e4c77e7ab90e1013
git_status: tracked
size_bytes: 11959
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/test
---

# `main/backend/tests/test_phase3_contracts_and_integration.py`

> **Summary:** Active backend application, package config, tests, or contract ledger

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0098` | VERIFIED |
| **Current Path** | `main/backend/tests/test_phase3_contracts_and_integration.py` | VERIFIED |
| **Pre-Move Path** | `backend/tests/test_phase3_contracts_and_integration.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Verification & Testing]] (Verification & Testing) | VERIFIED |
| **Size** | 11,959 bytes | VERIFIED |
| **SHA-256** | `4721be244f9f12b3e2a233fe28624a8f7241a5b2bb62d105e4c77e7ab90e1013` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active backend application, package config, tests, or contract ledger

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `reset_simulation_state`, `test_01_monaco_geometry_rendering`, `test_02_silverstone_geometry_rendering`, `test_03_suzuka_geometry_rendering`, `test_04_dynamic_twenty_plus_driver_entries`, `test_05_driver_hover_and_click_payloads`, `test_06_missing_telemetry_channels_handling`, `test_07_estimated_versus_observed_positions`, `test_08_stale_telemetry_freshness`, `test_09_official_versus_pulse_event_separation`, `test_10_all_five_agent_operational_cards`, `test_11_agent_execution_trace`, `test_12_finding_lineage`, `test_13a_flink_live_cluster_integration_job_running`, `test_13b_flink_offline_unit_safe_fallback`, `test_14_kafka_transport_status`, `test_15_pipeline_lab_metrics`, `test_16_replay_versus_simulation_labels`, `test_17_sse_endpoint_connects`
- **External / Stdlib Packages:** `__future__`, `datetime`, `fastapi`, `pytest`, `typing`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/circuits/__init__.py|main/backend/pulse/circuits/__init__.py]] (`VERIFIED` — from pulse.circuits import ...)
- **IMPORTS** -> [[Files/Backend/pulse/circuits/models.py|main/backend/pulse/circuits/models.py]] (`VERIFIED` — from pulse.circuits.models import ...)
- **IMPORTS** -> [[Files/Backend/pulse/contracts.py|main/backend/pulse/contracts.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** -> [[Files/Backend/pulse/main.py|main/backend/pulse/main.py]] (`VERIFIED` — from pulse.main import ...)
- **IMPORTS** -> [[Files/Backend/pulse/state/store.py|main/backend/pulse/state/store.py]] (`VERIFIED` — from pulse.state.store import ...)
- **IMPORTS** -> [[Files/Backend/pulse/stream/flink/manager.py|main/backend/pulse/stream/flink/manager.py]] (`VERIFIED` — from pulse.stream.flink.manager import ...)

## Incoming Dependents & Callers

- **VERIFIED_BY** <- [[Files/Backend/pulse/circuits/__init__.py|main/backend/pulse/circuits/__init__.py]] (`VERIFIED` — Test module main/backend/tests/test_phase3_contracts_and_integration.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/circuits/models.py|main/backend/pulse/circuits/models.py]] (`VERIFIED` — Test module main/backend/tests/test_phase3_contracts_and_integration.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/contracts.py|main/backend/pulse/contracts.py]] (`VERIFIED` — Test module main/backend/tests/test_phase3_contracts_and_integration.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/main.py|main/backend/pulse/main.py]] (`VERIFIED` — Test module main/backend/tests/test_phase3_contracts_and_integration.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/state/store.py|main/backend/pulse/state/store.py]] (`VERIFIED` — Test module main/backend/tests/test_phase3_contracts_and_integration.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/stream/flink/manager.py|main/backend/pulse/stream/flink/manager.py]] (`VERIFIED` — Test module main/backend/tests/test_phase3_contracts_and_integration.py imports module)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
