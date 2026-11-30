---
file_id: F0111
path: main/calibre_core/admission.py
pre_move_path: calibre_core/admission.py
classification: MAIN
subsystem: CALIBRE Core
category: Source
sha256: f47245edc1e21c5f2771975664cafde678d00c21a98710a1722dd6d7ff16c95f
git_status: tracked
size_bytes: 10307
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/calibre_core/admission.py`

> **Summary:** CALIBRE Admission Log Engine conforming to LOG v1.0 specification.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0111` | VERIFIED |
| **Current Path** | `main/calibre_core/admission.py` | VERIFIED |
| **Pre-Move Path** | `calibre_core/admission.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/CALIBRE Core]] (CALIBRE Core) | VERIFIED |
| **Size** | 10,307 bytes | VERIFIED |
| **SHA-256** | `f47245edc1e21c5f2771975664cafde678d00c21a98710a1722dd6d7ff16c95f` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active durable provenance, archive verifier, circuit geometry & A1-A5 contracts

## Architectural Role & Verified Behaviour

`admission.py` implements source admission gating and schema conformance checks for CALIBRE v4 multi-agent pipelines (`A1–A5`).

- **Runtime Boundary with PULSE:** Distinct from PULSE's `pulse/integrity/bridge.py` + `pulse/contracts.py` intake path; tested independently under `main/calibre_core/`.
- **Links:** [[Subsystems/CALIBRE Core]], [[Files/CALIBRE/contracts/catalogue.py]], [[Files/Backend/pulse/integrity/bridge.py]]

## Code Surface & Environment

- **Classes / Types:** `AdmissionEntry`, `AdmissionLogWriter`, `AdmissionLogReader`
- **Top-Level Functions / Exports:** `compute_entry_digest`
- **External / Stdlib Packages:** `__future__`, `dataclasses`, `json`, `pathlib`, `typing`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/CALIBRE/durable.py|main/calibre_core/durable.py]] (`VERIFIED` — from calibre_core.durable import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/engine.py|main/sia_core_v3/sia_core/engine.py]] (`VERIFIED` — from sia_core.engine import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/model.py|main/sia_core_v3/sia_core/model.py]] (`VERIFIED` — from sia_core.model import ...)
- **VERIFIED_BY** -> [[Files/CALIBRE/tests/test_agents_and_contracts.py|main/calibre_core/tests/test_agents_and_contracts.py]] (`VERIFIED` — Test module main/calibre_core/tests/test_agents_and_contracts.py imports module)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/CALIBRE/tests/test_agents_and_contracts.py|main/calibre_core/tests/test_agents_and_contracts.py]] (`VERIFIED` — from calibre_core.admission import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
