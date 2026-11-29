---
file_id: F0113
path: main/calibre_core/agents/base.py
pre_move_path: calibre_core/agents/base.py
classification: MAIN
subsystem: CALIBRE Core
category: Source
sha256: ee765a4020a743355a16c7fe4157952ff614528d620deb716725a6d0d125f9da
git_status: tracked
size_bytes: 5057
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/calibre_core/agents/base.py`

> **Summary:** CALIBRE Agent Archetype SDK (enforcing rules AR-1 through AR-10).

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0113` | VERIFIED |
| **Current Path** | `main/calibre_core/agents/base.py` | VERIFIED |
| **Pre-Move Path** | `calibre_core/agents/base.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/CALIBRE Core]] (CALIBRE Core) | VERIFIED |
| **Size** | 5,057 bytes | VERIFIED |
| **SHA-256** | `ee765a4020a743355a16c7fe4157952ff614528d620deb716725a6d0d125f9da` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active durable provenance, archive verifier, circuit geometry & A1-A5 contracts

## Code Surface & Environment

- **Classes / Types:** `RawSpanReference`, `Diagnostic`, `AgentArchetype`
- **Top-Level Functions / Exports:** None
- **External / Stdlib Packages:** `__future__`, `abc`, `dataclasses`, `datetime`, `logging`, `typing`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/SIA/sia_core/__init__.py|main/sia_core_v3/sia_core/__init__.py]] (`VERIFIED` — from sia_core import ...)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/CALIBRE/agents/__init__.py|main/calibre_core/agents/__init__.py]] (`VERIFIED` — from calibre_core.agents.base import ...)
- **IMPORTS** <- [[Files/CALIBRE/agents/context.py|main/calibre_core/agents/context.py]] (`VERIFIED` — from calibre_core.agents.base import ...)
- **IMPORTS** <- [[Files/CALIBRE/agents/spatial.py|main/calibre_core/agents/spatial.py]] (`VERIFIED` — from calibre_core.agents.base import ...)
- **IMPORTS** <- [[Files/CALIBRE/agents/supervisor.py|main/calibre_core/agents/supervisor.py]] (`VERIFIED` — from calibre_core.agents.base import ...)
- **IMPORTS** <- [[Files/CALIBRE/agents/telemetry.py|main/calibre_core/agents/telemetry.py]] (`VERIFIED` — from calibre_core.agents.base import ...)
- **IMPORTS** <- [[Files/CALIBRE/agents/timing.py|main/calibre_core/agents/timing.py]] (`VERIFIED` — from calibre_core.agents.base import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
