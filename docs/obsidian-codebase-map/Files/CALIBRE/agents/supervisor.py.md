---
file_id: F0116
path: main/calibre_core/agents/supervisor.py
pre_move_path: calibre_core/agents/supervisor.py
classification: MAIN
subsystem: CALIBRE Core
category: Source
sha256: 0d236d529b7332902245786a5764597110a660bd7eaa7309509249ef4fed895b
git_status: tracked
size_bytes: 4468
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/calibre_core/agents/supervisor.py`

> **Summary:** A5 Supervisor Archetype: Feed Supervisor Agent (Independent Path).

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0116` | VERIFIED |
| **Current Path** | `main/calibre_core/agents/supervisor.py` | VERIFIED |
| **Pre-Move Path** | `calibre_core/agents/supervisor.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/CALIBRE Core]] (CALIBRE Core) | VERIFIED |
| **Size** | 4,468 bytes | VERIFIED |
| **SHA-256** | `0d236d529b7332902245786a5764597110a660bd7eaa7309509249ef4fed895b` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active durable provenance, archive verifier, circuit geometry & A1-A5 contracts

## Code Surface & Environment

- **Classes / Types:** `FeedSupervisorAgent`
- **Top-Level Functions / Exports:** None
- **External / Stdlib Packages:** `__future__`, `time`, `typing`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/CALIBRE/agents/base.py|main/calibre_core/agents/base.py]] (`VERIFIED` — from calibre_core.agents.base import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/__init__.py|main/sia_core_v3/sia_core/__init__.py]] (`VERIFIED` — from sia_core import ...)
- **VERIFIED_BY** -> [[Files/CALIBRE/tests/test_agents_and_contracts.py|main/calibre_core/tests/test_agents_and_contracts.py]] (`VERIFIED` — Test module main/calibre_core/tests/test_agents_and_contracts.py imports module)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/CALIBRE/agents/__init__.py|main/calibre_core/agents/__init__.py]] (`VERIFIED` — from calibre_core.agents.supervisor import ...)
- **IMPORTS** <- [[Files/CALIBRE/tests/test_agents_and_contracts.py|main/calibre_core/tests/test_agents_and_contracts.py]] (`VERIFIED` — from calibre_core.agents.supervisor import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
