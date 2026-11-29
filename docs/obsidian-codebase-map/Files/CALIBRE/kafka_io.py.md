---
file_id: F0126
path: main/calibre_core/kafka_io.py
pre_move_path: calibre_core/kafka_io.py
classification: MAIN
subsystem: CALIBRE Core
category: Source
sha256: ad43b4a56868a030b2859debc2a777fb3d6a38988deca43a96beace1120182f7
git_status: tracked
size_bytes: 1028
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/calibre_core/kafka_io.py`

> **Summary:** Alias module redirecting to pulse.stream.kafka_io for full CALIBRE specification compatibility.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0126` | VERIFIED |
| **Current Path** | `main/calibre_core/kafka_io.py` | VERIFIED |
| **Pre-Move Path** | `calibre_core/kafka_io.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/CALIBRE Core]] (CALIBRE Core) | VERIFIED |
| **Size** | 1,028 bytes | VERIFIED |
| **SHA-256** | `ad43b4a56868a030b2859debc2a777fb3d6a38988deca43a96beace1120182f7` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active durable provenance, archive verifier, circuit geometry & A1-A5 contracts

## Architectural Role & Verified Behaviour

`calibre_core/kafka_io.py` (`49` lines) acts as a **reverse compatibility shim** that re-exports Kafka helpers and `TopicSpec` catalogue bindings from `pulse.stream.kafka_io` rather than maintaining duplicate Kafka client logic.

- **Important Dependency Direction:** `calibre_core` imports from `pulse.stream.kafka_io` here, confirming `pulse` is the authoritative runtime streaming owner while `calibre_core` remains a companion library/verification suite.
- **Links:** [[Subsystems/CALIBRE Core]], [[Subsystems/Kafka Pipeline]], [[Files/Backend/pulse/stream/kafka_io.py]]

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** None
- **External / Stdlib Packages:** None
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/stream/kafka_io.py|main/backend/pulse/stream/kafka_io.py]] (`VERIFIED` — from pulse.stream.kafka_io import ...)

## Incoming Dependents & Callers

- None recorded within indexed project-owned files.

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
