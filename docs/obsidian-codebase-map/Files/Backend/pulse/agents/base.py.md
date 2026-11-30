---
file_id: F0011
path: main/backend/pulse/agents/base.py
pre_move_path: backend/pulse/agents/base.py
classification: MAIN
subsystem: Specialist Agents
category: Source
sha256: cdf1692a789e7c4bad6570d864d5348157d8f9979dfb3785cf062e0836591fe0
git_status: tracked
size_bytes: 7310
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/backend/pulse/agents/base.py`

> **Summary:** Active backend application, package config, tests, or contract ledger

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0011` | VERIFIED |
| **Current Path** | `main/backend/pulse/agents/base.py` | VERIFIED |
| **Pre-Move Path** | `backend/pulse/agents/base.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Multi Agent System]] (Specialist Agents) | VERIFIED |
| **Size** | 7,310 bytes | VERIFIED |
| **SHA-256** | `cdf1692a789e7c4bad6570d864d5348157d8f9979dfb3785cf062e0836591fe0` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active backend application, package config, tests, or contract ledger

## Architectural Role & Verified Behaviour

`agents/base.py` defines `BaseAgent` and `AgentExecutionMetrics`, providing the shared asyncio subscription lifecycle, bounded execution bookkeeping, and `StateStore` / `PulseEventBus` integration inherited by specialist Agents `01–04`, Integrity `06`, and Fusion `05`.

- **Links:** [[Subsystems/Multi Agent System]], [[Files/Backend/pulse/agents/fusion.py]], [[Files/Backend/pulse/integrity/agent.py]]

## Code Surface & Environment

- **Classes / Types:** `AgentExecutionMetrics`, `BaseAgent`
- **Top-Level Functions / Exports:** None
- **External / Stdlib Packages:** `__future__`, `abc`, `collections`, `logging`, `math`, `pydantic`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/contracts.py|main/backend/pulse/contracts.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** -> [[Files/Backend/pulse/state/store.py|main/backend/pulse/state/store.py]] (`VERIFIED` — from pulse.state.store import ...)
- **IMPORTS** -> [[Files/Backend/pulse/stream/bus.py|main/backend/pulse/stream/bus.py]] (`VERIFIED` — from pulse.stream.bus import ...)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_phase10_audit_regressions.py|main/backend/tests/test_phase10_audit_regressions.py]] (`VERIFIED` — Test module main/backend/tests/test_phase10_audit_regressions.py imports module)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/Backend/pulse/agents/__init__.py|main/backend/pulse/agents/__init__.py]] (`VERIFIED` — from pulse.agents.base import ...)
- **IMPORTS** <- [[Files/Backend/pulse/agents/event_control.py|main/backend/pulse/agents/event_control.py]] (`VERIFIED` — from pulse.agents.base import ...)
- **IMPORTS** <- [[Files/Backend/pulse/agents/fusion.py|main/backend/pulse/agents/fusion.py]] (`VERIFIED` — from pulse.agents.base import ...)
- **IMPORTS** <- [[Files/Backend/pulse/agents/track_state.py|main/backend/pulse/agents/track_state.py]] (`VERIFIED` — from pulse.agents.base import ...)
- **IMPORTS** <- [[Files/Backend/pulse/agents/tyre_strategy.py|main/backend/pulse/agents/tyre_strategy.py]] (`VERIFIED` — from pulse.agents.base import ...)
- **IMPORTS** <- [[Files/Backend/pulse/agents/vehicle_response.py|main/backend/pulse/agents/vehicle_response.py]] (`VERIFIED` — from pulse.agents.base import ...)
- **IMPORTS** <- [[Files/Backend/pulse/integrity/agent.py|main/backend/pulse/integrity/agent.py]] (`VERIFIED` — from pulse.agents.base import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_phase10_audit_regressions.py|main/backend/tests/test_phase10_audit_regressions.py]] (`VERIFIED` — from pulse.agents.base import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
