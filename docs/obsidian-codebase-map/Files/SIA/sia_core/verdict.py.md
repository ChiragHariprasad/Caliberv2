---
file_id: F0685
path: main/sia_core_v3/sia_core/verdict.py
pre_move_path: sia_core_v3/sia_core/verdict.py
classification: MAIN
subsystem: SIA Core v3
category: Source
sha256: fe7a9377315af3c9a09ef51d6a1670f1bd7f173963cbca9525a8e2c74f321c6a
git_status: tracked
size_bytes: 10589
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/sia_core_v3/sia_core/verdict.py`

> **Summary:** Integrity Assessments: hash-chained revisions, bitemporal index, verification, explanation.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0685` | VERIFIED |
| **Current Path** | `main/sia_core_v3/sia_core/verdict.py` | VERIFIED |
| **Pre-Move Path** | `sia_core_v3/sia_core/verdict.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/SIA Core]] (SIA Core v3) | VERIFIED |
| **Size** | 10,589 bytes | VERIFIED |
| **SHA-256** | `fe7a9377315af3c9a09ef51d6a1670f1bd7f173963cbca9525a8e2c74f321c6a` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Authoritative stdlib Scoped Integrity Algebra kernel & formal verification suite

## Purpose & Hash-Chain Semantics

- Implements `Assessment` records decoupling `content_hash` (evaluation-clock invariant verdict hash) from `record_hash` (`H(content_hash, prev_record_hash, rev, knowledge_time, reason)` chained from `GENESIS = "0"*64`), `BitemporalIndex` (`as_of(K)` non-mutating history lookup), `verify_chain()`, and deterministic `explain()`.
- **Related Diagrams:** [[Canvas/SIA Verification Architecture.canvas]] · [[Canvas/Database and WAL Topology.canvas]]

## Code Surface & Environment

- **Classes / Types:** `Assessment`, `BitemporalIndex`
- **Top-Level Functions / Exports:** `binding_witness`, `make_record`, `verify_chain`, `revision_diff`, `explain`
- **External / Stdlib Packages:** `__future__`, `dataclasses`, `typing`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/SIA/sia_core/algebra.py|main/sia_core_v3/sia_core/algebra.py]] (`VERIFIED` — from sia_core.algebra import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/canon.py|main/sia_core_v3/sia_core/canon.py]] (`VERIFIED` — from sia_core.canon import ...)
- **VERIFIED_BY** -> [[Files/SIA/tests/test_core.py|main/sia_core_v3/tests/test_core.py]] (`VERIFIED` — Test module main/sia_core_v3/tests/test_core.py imports module)
- **VERIFIED_BY** -> [[Files/SIA/tests/test_properties.py|main/sia_core_v3/tests/test_properties.py]] (`VERIFIED` — Test module main/sia_core_v3/tests/test_properties.py imports module)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/Backend/pulse/integrity/agent.py|main/backend/pulse/integrity/agent.py]] (`VERIFIED` — from sia_core.verdict import ...)
- **IMPORTS** <- [[Files/Backend/pulse/integrity/bridge.py|main/backend/pulse/integrity/bridge.py]] (`VERIFIED` — from sia_core.verdict import ...)
- **IMPORTS** <- [[Files/SIA/sia_core/__init__.py|main/sia_core_v3/sia_core/__init__.py]] (`VERIFIED` — from sia_core.verdict import ...)
- **IMPORTS** <- [[Files/SIA/sia_core/engine.py|main/sia_core_v3/sia_core/engine.py]] (`VERIFIED` — from sia_core.verdict import ...)
- **IMPORTS** <- [[Files/SIA/sia_core/wal.py|main/sia_core_v3/sia_core/wal.py]] (`VERIFIED` — from sia_core.verdict import ...)
- **IMPORTS** <- [[Files/SIA/tests/test_core.py|main/sia_core_v3/tests/test_core.py]] (`VERIFIED` — from sia_core.verdict import ...)
- **IMPORTS** <- [[Files/SIA/tests/test_properties.py|main/sia_core_v3/tests/test_properties.py]] (`VERIFIED` — from sia_core.verdict import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
