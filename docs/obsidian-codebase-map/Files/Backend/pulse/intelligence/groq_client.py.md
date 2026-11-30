---
file_id: F0047
path: main/backend/pulse/intelligence/groq_client.py
pre_move_path: backend/pulse/intelligence/groq_client.py
classification: MAIN
subsystem: LLM Intelligence
category: Source
sha256: 0c20e1ddfd6755add4e360fbe3fcb3720c63277b53666f3d72ecd9ec9918952f
git_status: tracked
size_bytes: 5538
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/backend/pulse/intelligence/groq_client.py`

> **Summary:** Active backend application, package config, tests, or contract ledger

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0047` | VERIFIED |
| **Current Path** | `main/backend/pulse/intelligence/groq_client.py` | VERIFIED |
| **Pre-Move Path** | `backend/pulse/intelligence/groq_client.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/PULSE Backend]] (LLM Intelligence) | VERIFIED |
| **Size** | 5,538 bytes | VERIFIED |
| **SHA-256** | `0c20e1ddfd6755add4e360fbe3fcb3720c63277b53666f3d72ecd9ec9918952f` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active backend application, package config, tests, or contract ledger

## Architectural Role & Verified Behaviour

`groq_client.py` defines `GroqRaceAnalyst` (`get_groq_analyst`), reading `Settings.groq_enabled` (`True` default) and `Settings.groq_model` (`"openai/gpt-oss-120b"`).

- **Verified Discrepancy / Non-Wiring:** Despite being exported by `pulse/intelligence/__init__.py` and configured in `config.py`, **zero** modules across `main/backend/pulse/` import or invoke `GroqRaceAnalyst` or `get_groq_analyst` at runtime.
- **Links:** [[Subsystems/PULSE Backend]], [[Files/Backend/pulse/config.py]]

## Code Surface & Environment

- **Classes / Types:** `GroqRaceAnalyst`
- **Top-Level Functions / Exports:** `get_groq_analyst`
- **External / Stdlib Packages:** `__future__`, `groq`, `json`, `logging`, `typing`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/config.py|main/backend/pulse/config.py]] (`VERIFIED` — from pulse.config import ...)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/Backend/pulse/intelligence/__init__.py|main/backend/pulse/intelligence/__init__.py]] (`VERIFIED` — from pulse.intelligence.groq_client import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
