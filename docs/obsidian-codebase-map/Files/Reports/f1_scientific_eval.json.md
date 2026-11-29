---
file_id: F0386
path: reports/f1_scientific_eval.json
pre_move_path: reports/f1_scientific_eval.json
classification: MAIN
subsystem: Verification & Benchmarking
category: Report & Evidence
sha256: 152858fad6b4ba18cb7cfacd3f2d880ab745bb40c5cddcb1cd1fe0f9790e8c58
git_status: tracked
size_bytes: 5374
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/report-evidence
---

# `reports/f1_scientific_eval.json`

> **Summary:** Active E2E, benchmark, browser validation, or Phase K audit evidence

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0386` | VERIFIED |
| **Current Path** | `reports/f1_scientific_eval.json` | VERIFIED |
| **Pre-Move Path** | `reports/f1_scientific_eval.json` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Verification & Testing]] (Verification & Benchmarking) | VERIFIED |
| **Size** | 5,374 bytes | VERIFIED |
| **SHA-256** | `152858fad6b4ba18cb7cfacd3f2d880ab745bb40c5cddcb1cd1fe0f9790e8c58` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active E2E, benchmark, browser validation, or Phase K audit evidence

## Outgoing Dependencies

- None recorded by static/runtime verification.

## Incoming Dependents & Callers

- **WRITES_REPORT** <- [[Files/Backend/pulse/testing/orchestrator.py|main/backend/pulse/testing/orchestrator.py]] (`VERIFIED` — Path reference matching reports/f1_scientific_eval\.json)
- **WRITES_REPORT** <- [[Files/Scripts/run_f1_scientific_eval.py|main/scripts/run_f1_scientific_eval.py]] (`VERIFIED` — Path reference matching reports/f1_scientific_eval\.json)

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
