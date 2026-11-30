---
subsystem: CALIBRE Core
package: main/calibre_core/
file_count: 30
tags:
  - subsystem
---

# CALIBRE Core

> Companion `v4` durable `ArchiveBundle` / stdlib verifier, `SourcePack` regime provenance, `LOG v1.0` admission chain, `A1–A5` & `C01–C13` specs *(NOT imported by live PULSE FastAPI runtime)*.

- **Canonical Location:** `main/calibre_core/`
- **Total Mapped Artifacts:** 30 ({'MAIN': 30})
- **Navigation:** [[00 - Start Here]] · [[02 - System Architecture]] · [[Canvas/CALIBRE Core Relationship Graph.canvas]] · [[Canvas/Master Architecture.canvas]]

## Relationship with PULSE & SIA

- Imports `sia_core` via `sys.path` insertion (`calibre_core/__init__.py`) for `AdmissionLogWriter` and `A1–A5` agent conformance tests (`23` unit/scenario tests).
- `calibre_core/kafka_io.py` is a reverse compatibility shim re-exporting symbols **from** `pulse.stream.kafka_io`; PULSE runtime (`main/backend/pulse/`) does **not** import `calibre_core`, while `main/scripts/archive_capture.py` uses `capture_archive.py` to build portable verified bundles.

## Component Inventory

## Component Inventory

| File Note | Classification | Category | Size |
|---|---|---|---|
| [[Files/CALIBRE/__init__.py|main/calibre_core/__init__.py]] | `MAIN` | Source | 789 B |
| [[Files/CALIBRE/admission.py|main/calibre_core/admission.py]] | `MAIN` | Source | 10,307 B |
| [[Files/CALIBRE/agents/__init__.py|main/calibre_core/agents/__init__.py]] | `MAIN` | Source | 514 B |
| [[Files/CALIBRE/agents/base.py|main/calibre_core/agents/base.py]] | `MAIN` | Source | 5,057 B |
| [[Files/CALIBRE/agents/context.py|main/calibre_core/agents/context.py]] | `MAIN` | Source | 5,021 B |
| [[Files/CALIBRE/agents/spatial.py|main/calibre_core/agents/spatial.py]] | `MAIN` | Source | 6,591 B |
| [[Files/CALIBRE/agents/supervisor.py|main/calibre_core/agents/supervisor.py]] | `MAIN` | Source | 4,468 B |
| [[Files/CALIBRE/agents/telemetry.py|main/calibre_core/agents/telemetry.py]] | `MAIN` | Source | 6,237 B |
| [[Files/CALIBRE/agents/timing.py|main/calibre_core/agents/timing.py]] | `MAIN` | Source | 6,870 B |
| [[Files/CALIBRE/archive.py|main/calibre_core/archive.py]] | `MAIN` | Source | 5,138 B |
| [[Files/CALIBRE/batch.py|main/calibre_core/batch.py]] | `MAIN` | Source | 3,038 B |
| [[Files/CALIBRE/capture_archive.py|main/calibre_core/capture_archive.py]] | `MAIN` | Source | 3,056 B |
| [[Files/CALIBRE/circuits/geometry.py|main/calibre_core/circuits/geometry.py]] | `MAIN` | Source | 9,718 B |
| [[Files/CALIBRE/contracts/__init__.py|main/calibre_core/contracts/__init__.py]] | `MAIN` | Source | 172 B |
| [[Files/CALIBRE/contracts/catalogue.py|main/calibre_core/contracts/catalogue.py]] | `MAIN` | Source | 21,619 B |
| [[Files/CALIBRE/durable.py|main/calibre_core/durable.py]] | `MAIN` | Source | 5,180 B |
| [[Files/CALIBRE/kafka_io.py|main/calibre_core/kafka_io.py]] | `MAIN` | Source | 1,028 B |
| [[Files/CALIBRE/references.py|main/calibre_core/references.py]] | `MAIN` | Source | 2,527 B |
| [[Files/CALIBRE/source_pack.py|main/calibre_core/source_pack.py]] | `MAIN` | Source | 4,409 B |
| [[Files/CALIBRE/specs/BUN_v1.0.json|main/calibre_core/specs/BUN_v1.0.json]] | `MAIN` | Specification | 3,496 B |
| [[Files/CALIBRE/specs/conformance_vectors.json|main/calibre_core/specs/conformance_vectors.json]] | `MAIN` | Specification | 5,136 B |
| [[Files/CALIBRE/specs/DEC_v1.0.json|main/calibre_core/specs/DEC_v1.0.json]] | `MAIN` | Specification | 2,694 B |
| [[Files/CALIBRE/specs/EE_v1.0.json|main/calibre_core/specs/EE_v1.0.json]] | `MAIN` | Specification | 2,556 B |
| [[Files/CALIBRE/specs/IA_v1.0.json|main/calibre_core/specs/IA_v1.0.json]] | `MAIN` | Specification | 2,518 B |
| [[Files/CALIBRE/specs/LOG_v1.0.json|main/calibre_core/specs/LOG_v1.0.json]] | `MAIN` | Specification | 665 B |
| [[Files/CALIBRE/specs/PACK_v1.0.json|main/calibre_core/specs/PACK_v1.0.json]] | `MAIN` | Specification | 2,253 B |
| [[Files/CALIBRE/standalone_verifier.py|main/calibre_core/standalone_verifier.py]] | `MAIN` | Source | 1,851 B |
| [[Files/CALIBRE/tests/test_agents_and_contracts.py|main/calibre_core/tests/test_agents_and_contracts.py]] | `MAIN` | Test | 8,446 B |
| [[Files/CALIBRE/tests/test_durable_platform.py|main/calibre_core/tests/test_durable_platform.py]] | `MAIN` | Test | 6,187 B |
| [[Files/CALIBRE/tests/test_historical_scenarios.py|main/calibre_core/tests/test_historical_scenarios.py]] | `MAIN` | Test | 12,130 B |
