---
file_id: F0675
path: main/sia_core_v3/sia_core/__init__.py
pre_move_path: sia_core_v3/sia_core/__init__.py
classification: MAIN
subsystem: SIA Core v3
category: Source
sha256: 54ca648c04742a0e5841199e2a8bb53cd437eb3089d85075d71e627342ae3285
git_status: tracked
size_bytes: 1527
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/source
---

# `main/sia_core_v3/sia_core/__init__.py`

> **Summary:** CALIBRE SIA Core v3 - deterministic decision-scoped integrity engine.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0675` | VERIFIED |
| **Current Path** | `main/sia_core_v3/sia_core/__init__.py` | VERIFIED |
| **Pre-Move Path** | `sia_core_v3/sia_core/__init__.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/SIA Core]] (SIA Core v3) | VERIFIED |
| **Size** | 1,527 bytes | VERIFIED |
| **SHA-256** | `54ca648c04742a0e5841199e2a8bb53cd437eb3089d85075d71e627342ae3285` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Authoritative stdlib Scoped Integrity Algebra kernel & formal verification suite

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** None
- **External / Stdlib Packages:** None
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/SIA/sia_core/algebra.py|main/sia_core_v3/sia_core/algebra.py]] (`VERIFIED` — from sia_core.algebra import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/calibration.py|main/sia_core_v3/sia_core/calibration.py]] (`VERIFIED` — from sia_core.calibration import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/canon.py|main/sia_core_v3/sia_core/canon.py]] (`VERIFIED` — from sia_core.canon import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/contract.py|main/sia_core_v3/sia_core/contract.py]] (`VERIFIED` — from sia_core.contract import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/engine.py|main/sia_core_v3/sia_core/engine.py]] (`VERIFIED` — from sia_core.engine import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/evaluator.py|main/sia_core_v3/sia_core/evaluator.py]] (`VERIFIED` — from sia_core.evaluator import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/model.py|main/sia_core_v3/sia_core/model.py]] (`VERIFIED` — from sia_core.model import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/timeclass.py|main/sia_core_v3/sia_core/timeclass.py]] (`VERIFIED` — from sia_core.timeclass import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/verdict.py|main/sia_core_v3/sia_core/verdict.py]] (`VERIFIED` — from sia_core.verdict import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/wal.py|main/sia_core_v3/sia_core/wal.py]] (`VERIFIED` — from sia_core.wal import ...)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_integrity.py|main/backend/tests/test_integrity.py]] (`VERIFIED` — Test module main/backend/tests/test_integrity.py imports module)
- **VERIFIED_BY** -> [[Files/Backend/tests/test_kafka_integration_t1_t10.py|main/backend/tests/test_kafka_integration_t1_t10.py]] (`VERIFIED` — Test module main/backend/tests/test_kafka_integration_t1_t10.py imports module)
- **VERIFIED_BY** -> [[Files/SIA/tests/helpers.py|main/sia_core_v3/tests/helpers.py]] (`VERIFIED` — Test module main/sia_core_v3/tests/helpers.py imports module)
- **VERIFIED_BY** -> [[Files/SIA/tests/test_core.py|main/sia_core_v3/tests/test_core.py]] (`VERIFIED` — Test module main/sia_core_v3/tests/test_core.py imports module)
- **VERIFIED_BY** -> [[Files/SIA/tests/test_formal_invariants.py|main/sia_core_v3/tests/test_formal_invariants.py]] (`VERIFIED` — Test module main/sia_core_v3/tests/test_formal_invariants.py imports module)
- **VERIFIED_BY** -> [[Files/SIA/tests/test_phase_j_sia_semantics.py|main/sia_core_v3/tests/test_phase_j_sia_semantics.py]] (`VERIFIED` — Test module main/sia_core_v3/tests/test_phase_j_sia_semantics.py imports module)
- **VERIFIED_BY** -> [[Files/SIA/tests/test_properties.py|main/sia_core_v3/tests/test_properties.py]] (`VERIFIED` — Test module main/sia_core_v3/tests/test_properties.py imports module)
- **VERIFIED_BY** -> [[Files/SIA/tests/test_sia_domain_independence.py|main/sia_core_v3/tests/test_sia_domain_independence.py]] (`VERIFIED` — Test module main/sia_core_v3/tests/test_sia_domain_independence.py imports module)
- **VERIFIED_BY** -> [[Files/SIA/tests/test_sia_durability_and_hardening.py|main/sia_core_v3/tests/test_sia_durability_and_hardening.py]] (`VERIFIED` — Test module main/sia_core_v3/tests/test_sia_durability_and_hardening.py imports module)

## Incoming Dependents & Callers

- **IMPORTS** <- [[Files/Backend/pulse/integrity/agent.py|main/backend/pulse/integrity/agent.py]] (`VERIFIED` — from sia_core import ...)
- **IMPORTS** <- [[Files/Backend/pulse/integrity/bridge.py|main/backend/pulse/integrity/bridge.py]] (`VERIFIED` — from sia_core import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_integrity.py|main/backend/tests/test_integrity.py]] (`VERIFIED` — from sia_core import ...)
- **IMPORTS** <- [[Files/Backend/tests/test_kafka_integration_t1_t10.py|main/backend/tests/test_kafka_integration_t1_t10.py]] (`VERIFIED` — from sia_core import ...)
- **IMPORTS** <- [[Files/CALIBRE/agents/base.py|main/calibre_core/agents/base.py]] (`VERIFIED` — from sia_core import ...)
- **IMPORTS** <- [[Files/CALIBRE/agents/context.py|main/calibre_core/agents/context.py]] (`VERIFIED` — from sia_core import ...)
- **IMPORTS** <- [[Files/CALIBRE/agents/spatial.py|main/calibre_core/agents/spatial.py]] (`VERIFIED` — from sia_core import ...)
- **IMPORTS** <- [[Files/CALIBRE/agents/supervisor.py|main/calibre_core/agents/supervisor.py]] (`VERIFIED` — from sia_core import ...)
- **IMPORTS** <- [[Files/CALIBRE/agents/telemetry.py|main/calibre_core/agents/telemetry.py]] (`VERIFIED` — from sia_core import ...)
- **IMPORTS** <- [[Files/CALIBRE/agents/timing.py|main/calibre_core/agents/timing.py]] (`VERIFIED` — from sia_core import ...)
- **IMPORTS** <- [[Files/SIA/demo_scenarios.py|main/sia_core_v3/demo_scenarios.py]] (`VERIFIED` — from sia_core import ...)
- **IMPORTS** <- [[Files/SIA/tests/helpers.py|main/sia_core_v3/tests/helpers.py]] (`VERIFIED` — from sia_core import ...)
- **IMPORTS** <- [[Files/SIA/tests/test_core.py|main/sia_core_v3/tests/test_core.py]] (`VERIFIED` — from sia_core import ...)
- **IMPORTS** <- [[Files/SIA/tests/test_formal_invariants.py|main/sia_core_v3/tests/test_formal_invariants.py]] (`VERIFIED` — from sia_core import ...)
- **IMPORTS** <- [[Files/SIA/tests/test_phase_j_sia_semantics.py|main/sia_core_v3/tests/test_phase_j_sia_semantics.py]] (`VERIFIED` — from sia_core import ...)
- **IMPORTS** <- [[Files/SIA/tests/test_properties.py|main/sia_core_v3/tests/test_properties.py]] (`VERIFIED` — from sia_core import ...)
- **IMPORTS** <- [[Files/SIA/tests/test_sia_domain_independence.py|main/sia_core_v3/tests/test_sia_domain_independence.py]] (`VERIFIED` — from sia_core import ...)
- **IMPORTS** <- [[Files/SIA/tests/test_sia_durability_and_hardening.py|main/sia_core_v3/tests/test_sia_durability_and_hardening.py]] (`VERIFIED` — from sia_core import ...)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
