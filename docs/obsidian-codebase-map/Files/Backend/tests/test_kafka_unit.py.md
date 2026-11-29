---
file_id: F0095
path: main/backend/tests/test_kafka_unit.py
pre_move_path: backend/tests/test_kafka_unit.py
classification: MAIN
subsystem: Verification & Testing
category: Test
sha256: 9e7e9f5c4e624d57327217f4d41585f9388dfa7262f55031747d32caa8988b63
git_status: tracked
size_bytes: 5277
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/test
---

# `main/backend/tests/test_kafka_unit.py`

> **Summary:** Phase 9: Kafka Unit Test Suite (No Broker Required).

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0095` | VERIFIED |
| **Current Path** | `main/backend/tests/test_kafka_unit.py` | VERIFIED |
| **Pre-Move Path** | `backend/tests/test_kafka_unit.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Verification & Testing]] (Verification & Testing) | VERIFIED |
| **Size** | 5,277 bytes | VERIFIED |
| **SHA-256** | `9e7e9f5c4e624d57327217f4d41585f9388dfa7262f55031747d32caa8988b63` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active backend application, package config, tests, or contract ledger

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `test_driver_slots_dense_and_deterministic`, `test_driver_slots_late_driver_gets_next_slot`, `test_driver_slots_thread_safety`, `test_driver_partition_distribution`, `test_topic_spec_configs_delete_and_compact`, `test_producer_bytes_pass_through_hash_parity`
- **External / Stdlib Packages:** `__future__`, `concurrent`, `hashlib`, `json`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- **IMPORTS** -> [[Files/Backend/pulse/stream/kafka_io.py|main/backend/pulse/stream/kafka_io.py]] (`VERIFIED` — from pulse.stream.kafka_io import ...)

## Incoming Dependents & Callers

- **VERIFIED_BY** <- [[Files/Backend/pulse/stream/kafka_io.py|main/backend/pulse/stream/kafka_io.py]] (`VERIFIED` — Test module main/backend/tests/test_kafka_unit.py imports module)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
