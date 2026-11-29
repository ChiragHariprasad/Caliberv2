---
file_id: F0167
path: captures/f1-2023-silverstone-race/envelopes.jsonl
pre_move_path: captures/f1-2023-silverstone-race/envelopes.jsonl
classification: MAIN
subsystem: Data & Captures
category: Capture Dataset
sha256: d88dd2b68b0f31e2658fbbfb203922e8f57c3ce9a9ecdb30a62af7fc2f5496c7
git_status: tracked
size_bytes: 83087369
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/capture-dataset
---

# `captures/f1-2023-silverstone-race/envelopes.jsonl`

> **Summary:** Canonical F1 session capture dataset referenced by SESSION_REGISTRY

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0167` | VERIFIED |
| **Current Path** | `captures/f1-2023-silverstone-race/envelopes.jsonl` | VERIFIED |
| **Pre-Move Path** | `captures/f1-2023-silverstone-race/envelopes.jsonl` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Data Acquisition & Captures]] (Data & Captures) | VERIFIED |
| **Size** | 83,087,369 bytes | VERIFIED |
| **SHA-256** | `d88dd2b68b0f31e2658fbbfb203922e8f57c3ce9a9ecdb30a62af7fc2f5496c7` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Canonical F1 session capture dataset referenced by SESSION_REGISTRY

## Outgoing Dependencies

- None recorded by static/runtime verification.

## Incoming Dependents & Callers

- **EXACT_DUPLICATE_OF** <- [[Files/Redundant/verified_duplicate_assets/captures/pulse-capture-f1-2023-silverstone-race-v1/envelopes.jsonl|redundant/verified_duplicate_assets/captures/pulse-capture-f1-2023-silverstone-race-v1/envelopes.jsonl]] (`VERIFIED` — SHA-256=d88dd2b68b0f31e2...)
- **READS_CAPTURE** <- [[Files/Backend/pulse/testing/orchestrator.py|main/backend/pulse/testing/orchestrator.py]] (`VERIFIED` — Path reference matching captures/f1-2023-silverstone-race)
- **READS_CAPTURE** <- [[Files/Scripts/benchmark_kafka_production.py|main/scripts/benchmark_kafka_production.py]] (`VERIFIED` — Path reference matching captures/f1-2023-silverstone-race)
- **READS_CAPTURE** <- [[Files/Scripts/benchmark_kafka_sustained.py|main/scripts/benchmark_kafka_sustained.py]] (`VERIFIED` — Path reference matching captures/f1-2023-silverstone-race)
- **READS_CAPTURE** <- [[Files/Scripts/benchmark_pipeline_latency.py|main/scripts/benchmark_pipeline_latency.py]] (`VERIFIED` — Path reference matching captures/f1-2023-silverstone-race)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
