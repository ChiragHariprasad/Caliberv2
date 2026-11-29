---
file_id: F0115
path: main/calibre_core/agents/spatial.py
pre_move_path: calibre_core/agents/spatial.py
classification: MAIN
subsystem: CALIBRE Core
category: Source
sha256: 56e580f32dc4691656e71c81014b90b4f1ef9806887da168b69d39a18efb36b3
git_status: tracked
size_bytes: 6591
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/calibre_core/agents/spatial.py`

> **Summary:** A3 Spatial Archetype: Position and Geometry Agent (F1).

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0115` | VERIFIED |
| **Current Path** | `main/calibre_core/agents/spatial.py` | VERIFIED |
| **Pre-Move Path** | `calibre_core/agents/spatial.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/CALIBRE Core]] (CALIBRE Core) | VERIFIED |
| **Size** | 6,591 bytes | VERIFIED |
| **SHA-256** | `56e580f32dc4691656e71c81014b90b4f1ef9806887da168b69d39a18efb36b3` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active durable provenance, archive verifier, circuit geometry & A1-A5 contracts

## Code Surface & Environment

- **Classes / Types:** `SpatialAgent`
- **Top-Level Functions / Exports:** None
- **External / Stdlib Packages:** `__future__`, `datetime`, `math`, `typing`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/CALIBRE/agents/base.py|main/calibre_core/agents/base.py]] (`VERIFIED` — from calibre_core.agents.base import ...)
- **IMPORTS** -> [[Files/CALIBRE/circuits/geometry.py|main/calibre_core/circuits/geometry.py]] (`VERIFIED` — from calibre_core.circuits.geometry import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/__init__.py|main/sia_core_v3/sia_core/__init__.py]] (`VERIFIED` — from sia_core import ...)
- **VERIFIED_BY** -> [[Files/CALIBRE/tests/test_agents_and_contracts.py|main/calibre_core/tests/test_agents_and_contracts.py]] (`VERIFIED` — Test module main/calibre_core/tests/test_agents_and_contracts.py imports module)
- **VERIFIED_BY** -> [[Files/CALIBRE/tests/test_historical_scenarios.py|main/calibre_core/tests/test_historical_scenarios.py]] (`VERIFIED` — Test module main/calibre_core/tests/test_historical_scenarios.py imports module)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/CALIBRE/agents/__init__.py|main/calibre_core/agents/__init__.py]] (`VERIFIED` — from calibre_core.agents.spatial import ...)
- **IMPORTS** <- [[Files/CALIBRE/tests/test_agents_and_contracts.py|main/calibre_core/tests/test_agents_and_contracts.py]] (`VERIFIED` — from calibre_core.agents.spatial import ...)
- **IMPORTS** <- [[Files/CALIBRE/tests/test_historical_scenarios.py|main/calibre_core/tests/test_historical_scenarios.py]] (`VERIFIED` — from calibre_core.agents.spatial import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
