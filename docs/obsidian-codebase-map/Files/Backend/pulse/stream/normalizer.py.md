---
file_id: F0067
path: main/backend/pulse/stream/normalizer.py
pre_move_path: backend/pulse/stream/normalizer.py
classification: MAIN
subsystem: Kafka & Flink Streaming
category: Source
sha256: bbd56a552cf517bf2d94f4cca3e9faa4175fa9948d02bcaef5c604f03d053fa6
git_status: tracked
size_bytes: 2968
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/backend/pulse/stream/normalizer.py`

> **Summary:** Active backend application, package config, tests, or contract ledger

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0067` | VERIFIED |
| **Current Path** | `main/backend/pulse/stream/normalizer.py` | VERIFIED |
| **Pre-Move Path** | `backend/pulse/stream/normalizer.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Kafka Pipeline]] (Kafka & Flink Streaming) | VERIFIED |
| **Size** | 2,968 bytes | VERIFIED |
| **SHA-256** | `bbd56a552cf517bf2d94f4cca3e9faa4175fa9948d02bcaef5c604f03d053fa6` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active backend application, package config, tests, or contract ledger

## Architectural Role & Verified Behaviour

`normalizer.py` implements `StreamNormalizer`, normalizing raw telemetry/replay payloads into canonical `EventEnvelope` schemas when running in-process or without external Flink SQL job normalization.

- **Links:** [[Subsystems/Kafka Pipeline]], [[Files/Backend/pulse/contracts.py]], [[Files/Backend/pulse/main.py]]

## Code Surface & Environment

- **Classes / Types:** `StreamNormalizer`
- **Top-Level Functions / Exports:** None
- **External / Stdlib Packages:** `__future__`, `logging`, `typing`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/contracts.py|main/backend/pulse/contracts.py]] (`VERIFIED` — from pulse.contracts import ...)
- **IMPORTS** -> [[Files/Backend/pulse/topics.py|main/backend/pulse/topics.py]] (`VERIFIED` — from pulse.topics import ...)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/Backend/pulse/main.py|main/backend/pulse/main.py]] (`VERIFIED` — from pulse.stream.normalizer import ...)
- **IMPORTS** <- [[Files/Backend/pulse/stream/__init__.py|main/backend/pulse/stream/__init__.py]] (`VERIFIED` — from pulse.stream.normalizer import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
