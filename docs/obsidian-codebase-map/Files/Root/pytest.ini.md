---
file_id: F0360
path: pytest.ini
pre_move_path: pytest.ini
classification: MAIN
subsystem: Configuration & Infra
category: Root Config
sha256: a5db99f5205dbddbe31219888466be2a4e4c199cbb1facd8362b858d701a733c
git_status: tracked
size_bytes: 158
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/root-config
---

# `pytest.ini`

> **Summary:** Repository-root toolchain, Docker Compose, test runner, or environment config

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0360` | VERIFIED |
| **Current Path** | `pytest.ini` | VERIFIED |
| **Pre-Move Path** | `pytest.ini` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Configuration & Infra]] (Configuration & Infra) | VERIFIED |
| **Size** | 158 bytes | VERIFIED |
| **SHA-256** | `a5db99f5205dbddbe31219888466be2a4e4c199cbb1facd8362b858d701a733c` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Repository-root toolchain, Docker Compose, test runner, or environment config

## Architectural Role & Verified Behaviour

Root `pytest` configuration anchoring non-T2 test discovery across `main/sia_core_v3`, `main/calibre_core`, and `main/backend` (`464` non-T2 + `10` Kafka `T1–T10` = `474` total collected tests across `36` files).

- **Links:** [[Subsystems/Verification & Testing]], [[10 - Tests and Validation]]

## Outgoing Dependencies

- None recorded by static/runtime verification.

## Incoming Dependents & Callers

- None recorded within indexed project-owned files.

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
