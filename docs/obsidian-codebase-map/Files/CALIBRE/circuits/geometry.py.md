---
file_id: F0122
path: main/calibre_core/circuits/geometry.py
pre_move_path: calibre_core/circuits/geometry.py
classification: MAIN
subsystem: CALIBRE Core
category: Source
sha256: f2a645d38c6115e758f0ddb2ee1965c82751c3de73ac221b3f4b7d1ab7086e39
git_status: tracked
size_bytes: 9718
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/calibre_core/circuits/geometry.py`

> **Summary:** Programmatic Circuit Geometry & Gate Coordinate Representation for CALIBRE.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0122` | VERIFIED |
| **Current Path** | `main/calibre_core/circuits/geometry.py` | VERIFIED |
| **Pre-Move Path** | `calibre_core/circuits/geometry.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/CALIBRE Core]] (CALIBRE Core) | VERIFIED |
| **Size** | 9,718 bytes | VERIFIED |
| **SHA-256** | `f2a645d38c6115e758f0ddb2ee1965c82751c3de73ac221b3f4b7d1ab7086e39` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active durable provenance, archive verifier, circuit geometry & A1-A5 contracts

## Code Surface & Environment

- **Classes / Types:** `Gate`, `CircuitLayout`
- **Top-Level Functions / Exports:** `get_circuit_layout`, `list_circuit_layouts`
- **External / Stdlib Packages:** `__future__`, `dataclasses`, `datetime`, `typing`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- None recorded by static/runtime verification.

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/CALIBRE/agents/spatial.py|main/calibre_core/agents/spatial.py]] (`VERIFIED` — from calibre_core.circuits.geometry import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
