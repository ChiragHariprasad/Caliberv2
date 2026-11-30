---
file_id: F0703
path: main/backend/tests/test_live_timing_ingestion.py
pre_move_path: null
classification: MAIN
subsystem: Verification & Testing
category: Test
sha256: fd0837ceefb77392442165a33581ced06b1fecca220a08afd1b5d36c65cb66ee
git_status: tracked
size_bytes: 9598
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/test
---

# `main/backend/tests/test_live_timing_ingestion.py`

> **Summary:** 6-test unit & integration suite validating SignalR Core/Legacy frame parsing, `.z` decompression, Lusail circuit mapping, full agent/SIA pipeline live flow, and `/api/live/*` routes.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0703` | VERIFIED |
| **Current Path** | `main/backend/tests/test_live_timing_ingestion.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`, added commit `d418732`) | VERIFIED |
| **Subsystem** | [[Subsystems/Verification & Testing]] · [[Subsystems/Kafka Pipeline]] | VERIFIED |
| **Size** | 9,598 bytes | VERIFIED |

## Purpose & Coverage (`6` Test Functions)

1. `test_lusail_circuit_and_live_session_registered`: Verifies `lusail` (`5,380 m`) + aliases (`Losail`, `qatar`) and `f1-live-current` (`AVAILABLE_LIVE`, `PUBLIC`, `is_synthetic=False`).
2. `test_merge_f1_delta_and_z_decompression`: Tests recursive `merge_f1_delta()` list patches, `_deleted` filtering, and raw deflate `.z` payload decompression.
3. `test_signalr_core_and_legacy_parsers`: Exercises SignalR Core (`\x1e` delimited) and Legacy (`R`/`M`) parsers.
4. `test_resolve_circuit_mapping`: Maps SignalR `SessionInfo` metadata (`Lusail`, `Yas Marina`, `Great Britain`) to circuit IDs.
5. `test_live_timing_service_feeds_agents_and_sia`: Drives synthetic SignalR snapshots/updates through `LiveTimingService` -> all 5 domain agents + `IntegrityAgent` -> verifies `RunMode.LIVE`, `lusail` projection, VSC reaction, and SIA chain `OK`.
6. `test_live_api_endpoints_and_lusail_circuit_route`: Tests `GET /api/circuit/lusail`, `/api/live/{status,state}`, and `POST /api/live/{start,stop}` via FastAPI `TestClient` with mocked WebSocket client.

## Dependencies

- **TESTS** -> [[Files/Backend/pulse/stream/live_timing.py|live_timing.py]] · [[Files/Backend/pulse/stream/live_service.py|live_service.py]] · [[Files/Backend/pulse/circuits/data/lusail.json|lusail.json]] · [[Files/Backend/pulse/main.py|main.py]] · [[Files/Backend/pulse/integrity/agent.py|agent.py]]

## Related Diagrams

- [[Canvas/Test Coverage Graph.canvas]] · [[Canvas/Verification and Research Evidence.canvas]]

## Importance

Establishes regression coverage over all live SignalR ingestion contracts, parsers, API routes, and SIA coupling introduced in `d418732`.

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
