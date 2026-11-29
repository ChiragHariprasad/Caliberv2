---
file_id: F0094
path: main/backend/tests/test_kafka_integration_t1_t10.py
pre_move_path: backend/tests/test_kafka_integration_t1_t10.py
classification: MAIN
subsystem: Verification & Testing
category: Test
sha256: 8b5196d0deeb7e509fbbae7184e9c3b5bc6b08e8e76dc7c4adbb5b067aabd951
git_status: tracked
size_bytes: 27583
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/test
---

# `main/backend/tests/test_kafka_integration_t1_t10.py`

> **Summary:** Phase 9: Comprehensive Integration and Chaos Test Suite (T1 - T10).

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0094` | VERIFIED |
| **Current Path** | `main/backend/tests/test_kafka_integration_t1_t10.py` | VERIFIED |
| **Pre-Move Path** | `backend/tests/test_kafka_integration_t1_t10.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Verification & Testing]] (Verification & Testing) | VERIFIED |
| **Size** | 27,583 bytes | VERIFIED |
| **SHA-256** | `8b5196d0deeb7e509fbbae7184e9c3b5bc6b08e8e76dc7c4adbb5b067aabd951` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active backend application, package config, tests, or contract ledger

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `_cluster_available`, `require_kafka_cluster`, `admin_client`, `test_t1_driver_affine_partitioning_and_ordering`, `test_t2_single_broker_failure_zero_data_loss`, `test_t3_two_broker_failure_not_enough_replicas_safety`, `test_t4_cooperative_rebalance_takeover`, `test_t5_eos_transactional_isolation_read_committed`, `test_t6_idempotent_sqlite_sink_replay_invariance`, `test_t7_dlq_poison_record_routing_with_coordinates`, `test_t8_clock_watermark_and_replay_isolation`, `test_t9_static_membership_no_rebalance_on_quick_restart`, `test_t10_partition_count_invariance`
- **External / Stdlib Packages:** `__future__`, `collections`, `confluent_kafka`, `hashlib`, `json`, `pytest`, `socket`, `subprocess`, `time`, `uuid`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/config.py|main/backend/pulse/config.py]] (`VERIFIED` — from pulse.config import ...)
- **IMPORTS** -> [[Files/Backend/pulse/stream/kafka_io.py|main/backend/pulse/stream/kafka_io.py]] (`VERIFIED` — from pulse.stream.kafka_io import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/__init__.py|main/sia_core_v3/sia_core/__init__.py]] (`VERIFIED` — from sia_core import ...)
- **IMPORTS** -> [[Files/SIA/sia_core/evaluator.py|main/sia_core_v3/sia_core/evaluator.py]] (`VERIFIED` — from sia_core.evaluator import ...)

## Incoming Dependents & Callers

- **VERIFIED_BY** <- [[Files/Backend/pulse/config.py|main/backend/pulse/config.py]] (`VERIFIED` — Test module main/backend/tests/test_kafka_integration_t1_t10.py imports module)
- **VERIFIED_BY** <- [[Files/Backend/pulse/stream/kafka_io.py|main/backend/pulse/stream/kafka_io.py]] (`VERIFIED` — Test module main/backend/tests/test_kafka_integration_t1_t10.py imports module)
- **VERIFIED_BY** <- [[Files/SIA/sia_core/__init__.py|main/sia_core_v3/sia_core/__init__.py]] (`VERIFIED` — Test module main/backend/tests/test_kafka_integration_t1_t10.py imports module)
- **VERIFIED_BY** <- [[Files/SIA/sia_core/evaluator.py|main/sia_core_v3/sia_core/evaluator.py]] (`VERIFIED` — Test module main/backend/tests/test_kafka_integration_t1_t10.py imports module)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
