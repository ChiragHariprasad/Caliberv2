---
file_id: F0137
path: main/calibre_core/tests/test_agents_and_contracts.py
pre_move_path: calibre_core/tests/test_agents_and_contracts.py
classification: MAIN
subsystem: CALIBRE Core
category: Test
sha256: 0cd3b8d7d72cb3a07aaf583c91cfad76a91c0bd0fb22834f22c5e84f306fc975
git_status: tracked
size_bytes: 8446
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/test
---

# `main/calibre_core/tests/test_agents_and_contracts.py`

> **Summary:** Unit and conformance tests for CALIBRE Specialist Agents (A1-A5) and Contracts (C01-C13).

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0137` | VERIFIED |
| **Current Path** | `main/calibre_core/tests/test_agents_and_contracts.py` | VERIFIED |
| **Pre-Move Path** | `calibre_core/tests/test_agents_and_contracts.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/CALIBRE Core]] (CALIBRE Core) | VERIFIED |
| **Size** | 8,446 bytes | VERIFIED |
| **SHA-256** | `0cd3b8d7d72cb3a07aaf583c91cfad76a91c0bd0fb22834f22c5e84f306fc975` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active durable provenance, archive verifier, circuit geometry & A1-A5 contracts

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `test_all_thirteen_contracts_present`, `test_a1_timing_agent_deterministic_atom_emission`, `test_a1_timing_agent_diagnostic_on_out_of_order_numbering`, `test_a2_telemetry_agent_kinematic_plausibility`, `test_a3_spatial_geometry_agent_effective_geometry`, `test_a4_session_context_agent_neutralisation_and_flags`, `test_a5_feed_supervisor_monotonic_ticks_and_guards`, `test_admission_log_hash_chain_and_reader_verification`, `test_admission_log_tamper_detection`
- **External / Stdlib Packages:** `__future__`, `datetime`, `pytest`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/CALIBRE/admission.py|main/calibre_core/admission.py]] (`VERIFIED` — from calibre_core.admission import ...)
- **IMPORTS** -> [[Files/CALIBRE/agents/context.py|main/calibre_core/agents/context.py]] (`VERIFIED` — from calibre_core.agents.context import ...)
- **IMPORTS** -> [[Files/CALIBRE/agents/spatial.py|main/calibre_core/agents/spatial.py]] (`VERIFIED` — from calibre_core.agents.spatial import ...)
- **IMPORTS** -> [[Files/CALIBRE/agents/supervisor.py|main/calibre_core/agents/supervisor.py]] (`VERIFIED` — from calibre_core.agents.supervisor import ...)
- **IMPORTS** -> [[Files/CALIBRE/agents/telemetry.py|main/calibre_core/agents/telemetry.py]] (`VERIFIED` — from calibre_core.agents.telemetry import ...)
- **IMPORTS** -> [[Files/CALIBRE/agents/timing.py|main/calibre_core/agents/timing.py]] (`VERIFIED` — from calibre_core.agents.timing import ...)
- **IMPORTS** -> [[Files/CALIBRE/contracts/catalogue.py|main/calibre_core/contracts/catalogue.py]] (`VERIFIED` — from calibre_core.contracts.catalogue import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/engine.py|main/sia_core_v3/sia_core/engine.py]] (`VERIFIED` — from sia_core.engine import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/model.py|main/sia_core_v3/sia_core/model.py]] (`VERIFIED` — from sia_core.model import ...)

## Incoming Dependents & Callers

- **VERIFIED_BY** <- [[Files/CALIBRE/admission.py|main/calibre_core/admission.py]] (`VERIFIED` — Test module main/calibre_core/tests/test_agents_and_contracts.py imports module)
- **VERIFIED_BY** <- [[Files/CALIBRE/agents/context.py|main/calibre_core/agents/context.py]] (`VERIFIED` — Test module main/calibre_core/tests/test_agents_and_contracts.py imports module)
- **VERIFIED_BY** <- [[Files/CALIBRE/agents/spatial.py|main/calibre_core/agents/spatial.py]] (`VERIFIED` — Test module main/calibre_core/tests/test_agents_and_contracts.py imports module)
- **VERIFIED_BY** <- [[Files/CALIBRE/agents/supervisor.py|main/calibre_core/agents/supervisor.py]] (`VERIFIED` — Test module main/calibre_core/tests/test_agents_and_contracts.py imports module)
- **VERIFIED_BY** <- [[Files/CALIBRE/agents/telemetry.py|main/calibre_core/agents/telemetry.py]] (`VERIFIED` — Test module main/calibre_core/tests/test_agents_and_contracts.py imports module)
- **VERIFIED_BY** <- [[Files/CALIBRE/agents/timing.py|main/calibre_core/agents/timing.py]] (`VERIFIED` — Test module main/calibre_core/tests/test_agents_and_contracts.py imports module)
- **VERIFIED_BY** <- [[Files/CALIBRE/contracts/catalogue.py|main/calibre_core/contracts/catalogue.py]] (`VERIFIED` — Test module main/calibre_core/tests/test_agents_and_contracts.py imports module)
- **VERIFIED_BY** <- [[Files/SIA/sia_core/engine.py|main/sia_core_v3/sia_core/engine.py]] (`VERIFIED` — Test module main/calibre_core/tests/test_agents_and_contracts.py imports module)
- **VERIFIED_BY** <- [[Files/SIA/sia_core/model.py|main/sia_core_v3/sia_core/model.py]] (`VERIFIED` — Test module main/calibre_core/tests/test_agents_and_contracts.py imports module)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
