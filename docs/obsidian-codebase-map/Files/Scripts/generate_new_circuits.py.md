---
file_id: F0654
path: main/scripts/generate_new_circuits.py
pre_move_path: scripts/generate_new_circuits.py
classification: MAIN
subsystem: Operational Scripts
category: Script
sha256: 882feebff3660e4985c13510f1913d52cf9b3485791918614495aa7619aefa46
git_status: tracked
size_bytes: 16416
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/script
---

# `main/scripts/generate_new_circuits.py`

> **Summary:** Generates high-precision 2D SVG Circuit Geometries for the 7 new F1 tracks.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0654` | VERIFIED |
| **Current Path** | `main/scripts/generate_new_circuits.py` | VERIFIED |
| **Pre-Move Path** | `scripts/generate_new_circuits.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`) | VERIFIED |
| **Subsystem** | [[Subsystems/Verification & Testing]] (Operational Scripts) | VERIFIED |
| **Size** | 16,416 bytes | VERIFIED |
| **SHA-256** | `882feebff3660e4985c13510f1913d52cf9b3485791918614495aa7619aefa46` | VERIFIED |
| **Git Status** | `tracked` | VERIFIED |
| **Sensitive** | `No` (never exposed in vault) | VERIFIED |

## Classification Basis

- Active benchmark, acquisition, documentation guard, or validation script

## Code Surface & Environment

- **Classes / Types:** None
- **Top-Level Functions / Exports:** `catmull_rom_spline`, `build_circuit_spec`
- **External / Stdlib Packages:** `hashlib`, `json`, `math`, `pathlib`
- **Environment Variable Keys:** None

## Outgoing Dependencies

- None recorded by static/runtime verification.

## Incoming Dependents & Callers

- None recorded within indexed project-owned files.

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
