---
file_id: F0108
path: main/backend/tests/test_replay_processing.py
pre_move_path: backend/tests/test_replay_processing.py
classification: MAIN
subsystem: Verification & Testing
category: Test
sha256: 6214f6c3f8b767cb05027194e818f1b58183fa1e1695b402169308f2a9a84075
git_status: tracked
size_bytes: 7329
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/test
---

# `main/backend/tests/test_replay_processing.py`

> **Summary:** Active backend application, package config, tests, or contract ledger

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0108` | VERIFIED |
| **Current Path** | `main/backend/tests/test_replay_processing.py` | VERIFIED |
| **Pre-Move Path** | `backend/tests/test_replay_processing.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Verification & Testing]] (Verification & Testing) | VERIFIED |
| **Size** | 7,329 bytes | VERIFIED |
| **SHA-256** | `6214f6c3f8b767cb05027194e818f1b58183fa1e1695b402169308f2a9a84075` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active backend application, package config, tests, or contract ledger

## Code Surface & Environment

- **Classes / Types:** `RecordingProcessor`
- **Top-Level Functions / Exports:** `make_event`, `test_seek_rebuilds_prior_events_through_the_processing_callback_without_republishing`, `test_normal_playback_uses_the_same_processing_callback_with_publication`, `test_processing_callback_failure_marks_replay_failed`, `test_connected_broker_publish_failure_is_visible_to_the_caller`, `test_local_only_rebuild_dispatches_handlers_without_transport_publication`, `test_processor_dispatches_canonical_event_but_never_publishes_on_rebuild`, `test_all_specialist_agents_implement_domain_reset`, `test_lifespan_wires_and_unwires_replay_event_processor`
- **External / Stdlib Packages:** `__future__`, `asyncio`, `datetime`, `fastapi`, `pytest`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/agents/event_control.py|main/backend/pulse/agents/event_control.py]] (`VERIFIED` — from pulse.agents.event_control import ...)
- **IMPORTS** -> [[Files/Backend/pulse/agents/fusion.py|main/backend/pulse/agents/fusion.py]] (`VERIFIED` — from pulse.agents.fusion import ...)
- **IMPORTS** -> [[Files/Backend/pulse/agents/track_state.py|main/backend/pulse/agents/track_state.py]] (`VERIFIED` — from pulse.agents.track_state import ...)
- **IMPORTS** -> [[Files/Backend/pulse/agents/tyre_strategy.py|main/backend/pulse/agents/tyre_strategy.py]] (`VERIFIED` — from pulse.agents.tyre_strategy import ...)
- **IMPORTS** -> [[Files/Backend/pulse/agents/vehicle_response.py|main/backend/pulse/agents/vehicle_response.py]] (`VERIFIED` — from pulse.agents.vehicle_response import ...)
- **IMPORTS** -> [[Files/Backend/pulse/contracts.py|main/backend/pulse/contracts.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** -> [[Files/Backend/pulse/integrity/agent.py|main/backend/pulse/integrity/agent.py]] (`VERIFIED` — from pulse.integrity.agent import ...)
- **IMPORTS** -> [[Files/Backend/pulse/main.py|main/backend/pulse/main.py]] (`VERIFIED` — from pulse.main import ...)
- **IMPORTS** -> [[Files/Backend/pulse/replay/controller.py|main/backend/pulse/replay/controller.py]] (`VERIFIED` — from pulse.replay.controller import ...)
- **IMPORTS** -> [[Files/Backend/pulse/replay/processor.py|main/backend/pulse/replay/processor.py]] (`VERIFIED` — from pulse.replay.processor import ...)
- **IMPORTS** -> [[Files/Backend/pulse/stream/bus.py|main/backend/pulse/stream/bus.py]] (`VERIFIED` — from pulse.stream.bus import ...)

## Incoming Dependents & Callers

- **VERIFIED_BY** <- [[Files/Backend/pulse/agents/event_control.py|main/backend/pulse/agents/event_control.py]] (`VERIFIED` — Test module main/backend/tests/test_replay_processing.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/agents/fusion.py|main/backend/pulse/agents/fusion.py]] (`VERIFIED` — Test module main/backend/tests/test_replay_processing.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/agents/track_state.py|main/backend/pulse/agents/track_state.py]] (`VERIFIED` — Test module main/backend/tests/test_replay_processing.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/agents/tyre_strategy.py|main/backend/pulse/agents/tyre_strategy.py]] (`VERIFIED` — Test module main/backend/tests/test_replay_processing.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/agents/vehicle_response.py|main/backend/pulse/agents/vehicle_response.py]] (`VERIFIED` — Test module main/backend/tests/test_replay_processing.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/contracts.py|main/backend/pulse/contracts.py]] (`VERIFIED` — Test module main/backend/tests/test_replay_processing.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/integrity/agent.py|main/backend/pulse/integrity/agent.py]] (`VERIFIED` — Test module main/backend/tests/test_replay_processing.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/main.py|main/backend/pulse/main.py]] (`VERIFIED` — Test module main/backend/tests/test_replay_processing.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/replay/controller.py|main/backend/pulse/replay/controller.py]] (`VERIFIED` — Test module main/backend/tests/test_replay_processing.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/replay/processor.py|main/backend/pulse/replay/processor.py]] (`VERIFIED` — Test module main/backend/tests/test_replay_processing.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/stream/bus.py|main/backend/pulse/stream/bus.py]] (`VERIFIED` — Test module main/backend/tests/test_replay_processing.py imports module)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
