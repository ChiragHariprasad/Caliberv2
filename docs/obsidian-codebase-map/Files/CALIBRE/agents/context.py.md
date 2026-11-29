---
file_id: F0114
path: main/calibre_core/agents/context.py
pre_move_path: calibre_core/agents/context.py
classification: MAIN
subsystem: CALIBRE Core
category: Source
sha256: b9de2cddcf76761982f15f01651feb5da6af7b0a0123d6c059a034ab7501feb7
git_status: tracked
size_bytes: 5021
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/calibre_core/agents/context.py`

> **Summary:** A4 Context Archetype: Session Context Agent (F1).

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0114` | VERIFIED |
| **Current Path** | `main/calibre_core/agents/context.py` | VERIFIED |
| **Pre-Move Path** | `calibre_core/agents/context.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/CALIBRE Core]] (CALIBRE Core) | VERIFIED |
| **Size** | 5,021 bytes | VERIFIED |
| **SHA-256** | `b9de2cddcf76761982f15f01651feb5da6af7b0a0123d6c059a034ab7501feb7` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active durable provenance, archive verifier, circuit geometry & A1-A5 contracts

## Code Surface & Environment

- **Classes / Types:** `SessionContextAgent`
- **Top-Level Functions / Exports:** None
- **External / Stdlib Packages:** `__future__`, `re`, `typing`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/CALIBRE/agents/base.py|main/calibre_core/agents/base.py]] (`VERIFIED` — from calibre_core.agents.base import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/__init__.py|main/sia_core_v3/sia_core/__init__.py]] (`VERIFIED` — from sia_core import ...)
- **VERIFIED_BY** -> [[Files/CALIBRE/tests/test_agents_and_contracts.py|main/calibre_core/tests/test_agents_and_contracts.py]] (`VERIFIED` — Test module main/calibre_core/tests/test_agents_and_contracts.py imports module)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/CALIBRE/agents/__init__.py|main/calibre_core/agents/__init__.py]] (`VERIFIED` — from calibre_core.agents.context import ...)
- **IMPORTS** <- [[Files/CALIBRE/tests/test_agents_and_contracts.py|main/calibre_core/tests/test_agents_and_contracts.py]] (`VERIFIED` — from calibre_core.agents.context import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
