---
file_id: F0117
path: main/calibre_core/agents/telemetry.py
pre_move_path: calibre_core/agents/telemetry.py
classification: MAIN
subsystem: CALIBRE Core
category: Source
sha256: 6975660063f81904758656674026ec82471b4ddab067cc8dff88b5dd7e298fb6
git_status: tracked
size_bytes: 6237
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/calibre_core/agents/telemetry.py`

> **Summary:** A2 Asset Telemetry Archetype: Vehicle Telemetry Agent (F1).

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0117` | VERIFIED |
| **Current Path** | `main/calibre_core/agents/telemetry.py` | VERIFIED |
| **Pre-Move Path** | `calibre_core/agents/telemetry.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/CALIBRE Core]] (CALIBRE Core) | VERIFIED |
| **Size** | 6,237 bytes | VERIFIED |
| **SHA-256** | `6975660063f81904758656674026ec82471b4ddab067cc8dff88b5dd7e298fb6` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active durable provenance, archive verifier, circuit geometry & A1-A5 contracts

## Code Surface & Environment

- **Classes / Types:** `VehicleTelemetryAgent`
- **Top-Level Functions / Exports:** None
- **External / Stdlib Packages:** `__future__`, `typing`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/CALIBRE/agents/base.py|main/calibre_core/agents/base.py]] (`VERIFIED` — from calibre_core.agents.base import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/__init__.py|main/sia_core_v3/sia_core/__init__.py]] (`VERIFIED` — from sia_core import ...)
- **VERIFIED_BY** -> [[Files/CALIBRE/tests/test_agents_and_contracts.py|main/calibre_core/tests/test_agents_and_contracts.py]] (`VERIFIED` — Test module main/calibre_core/tests/test_agents_and_contracts.py imports module)
- **VERIFIED_BY** -> [[Files/CALIBRE/tests/test_historical_scenarios.py|main/calibre_core/tests/test_historical_scenarios.py]] (`VERIFIED` — Test module main/calibre_core/tests/test_historical_scenarios.py imports module)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/CALIBRE/agents/__init__.py|main/calibre_core/agents/__init__.py]] (`VERIFIED` — from calibre_core.agents.telemetry import ...)
- **IMPORTS** <- [[Files/CALIBRE/tests/test_agents_and_contracts.py|main/calibre_core/tests/test_agents_and_contracts.py]] (`VERIFIED` — from calibre_core.agents.telemetry import ...)
- **IMPORTS** <- [[Files/CALIBRE/tests/test_historical_scenarios.py|main/calibre_core/tests/test_historical_scenarios.py]] (`VERIFIED` — from calibre_core.agents.telemetry import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
