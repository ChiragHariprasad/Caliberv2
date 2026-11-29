---
file_id: F0699
path: main/scripts/f1_live_cli.py
pre_move_path: null
classification: MAIN
subsystem: Live SignalR CLI Script
category: Script
sha256: 951a78413e8d63ede78332f1cbb854e65b79f11949e1f3a22babe1e13da6089112
git_status: tracked
size_bytes: 2817
sensitive: No
confidence: VERIFIED
tags:
  - class/main
  - category/script
---

# `main/scripts/f1_live_cli.py`

> **Summary:** Operational CLI entrypoint wrapping `pulse.stream.live_timing.stream_signalr_forever` to emit JSON lines.

## Identity & Provenance

| Field | Value | Confidence |
|---|---|---|
| **File ID** | `F0699` | VERIFIED |
| **Current Path** | `main/scripts/f1_live_cli.py` | VERIFIED |
| **Classification** | [[Classification/Main Needed]] (`MAIN`, added commit `d418732`) | VERIFIED |
| **Subsystem** | [[Subsystems/Kafka Pipeline]] / [[Subsystems/Configuration & Infra]] | VERIFIED |
| **Size** | 2,817 bytes | VERIFIED |

## Purpose & Responsibilities

- Exposes the backend `pulse.stream.live_timing` SignalR client directly on the CLI with options for `--streams`, `--telemetry` (opt-in `.z`), `--pretty`, `--out`, `--no-heartbeat`, `--seconds`, `--protocol` (`auto|core|legacy`), `--host`, and `--plain`.
- Decompresses `.z` payloads on the fly via `_decompress_z_payload` and writes UTC-stamped JSONL records to stdout and optional capture output files.

## Dependencies & Dependents

- **IMPORTS** -> [[Files/Backend/pulse/stream/live_timing.py|main/backend/pulse/stream/live_timing.py]]

## Related Diagrams

- [[Canvas/Infrastructure and Execution.canvas]] · [[Canvas/Dataset Lineage Graph.canvas]]

## Importance

Bridges backend `live_timing.py` parsing logic into standalone CLI capture recording.

---
Navigation: [[00 - Start Here]] · [[03 - Complete File Index]] · [[04 - File Dependency Map]]
