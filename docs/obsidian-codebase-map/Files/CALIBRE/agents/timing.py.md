---
file_id: F0118
path: main/calibre_core/agents/timing.py
pre_move_path: calibre_core/agents/timing.py
classification: MAIN
subsystem: CALIBRE Core
category: Source
sha256: 758d8fda143b2ecc7a5a57740e838fc0e4d30f499fbd8a27e3bab9d0cfc09b0d
git_status: tracked
size_bytes: 6870
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/calibre_core/agents/timing.py`

> **Summary:** A1 Measurement Archetype: Timing Agent (F1).

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0118` | VERIFIED |
| **Current Path** | `main/calibre_core/agents/timing.py` | VERIFIED |
| **Pre-Move Path** | `calibre_core/agents/timing.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/CALIBRE Core]] (CALIBRE Core) | VERIFIED |
| **Size** | 6,870 bytes | VERIFIED |
| **SHA-256** | `758d8fda143b2ecc7a5a57740e838fc0e4d30f499fbd8a27e3bab9d0cfc09b0d` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active durable provenance, archive verifier, circuit geometry & A1-A5 contracts

## Code Surface & Environment

- **Classes / Types:** `TimingAgent`
- **Top-Level Functions / Exports:** None
- **External / Stdlib Packages:** `__future__`, `typing`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/CALIBRE/agents/base.py|main/calibre_core/agents/base.py]] (`VERIFIED` — from calibre_core.agents.base import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/__init__.py|main/sia_core_v3/sia_core/__init__.py]] (`VERIFIED` — from sia_core import ...)
- **VERIFIED_BY** -> [[Files/CALIBRE/tests/test_agents_and_contracts.py|main/calibre_core/tests/test_agents_and_contracts.py]] (`VERIFIED` — Test module main/calibre_core/tests/test_agents_and_contracts.py imports module)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/CALIBRE/agents/__init__.py|main/calibre_core/agents/__init__.py]] (`VERIFIED` — from calibre_core.agents.timing import ...)
- **IMPORTS** <- [[Files/CALIBRE/tests/test_agents_and_contracts.py|main/calibre_core/tests/test_agents_and_contracts.py]] (`VERIFIED` — from calibre_core.agents.timing import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
