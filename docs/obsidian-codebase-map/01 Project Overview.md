---
title: Project Overview
tags: [caliber, overview]
status: current
related: ["[[00 Start Here]]", "[[02 System Architecture]]", "[[03 History Timeline]]"]
---

# Project Overview

**TL;DR** — Caliberv2 replays or ingests Formula 1 race events, analyses them with six deterministic agents, fuses their findings into versioned driver assessments, and gates every "confirmed" conclusion on an evidence-integrity engine (SIA) that keeps hash-chained, bitemporal verdicts. Full narrative: [01-project-overview](../01-project-overview.md).

## Products in the repository

| Product | Folder | Entry point | Runs live? |
|---|---|---|---|
| PULSE | `main/backend/pulse/`, `main/frontend/` | `pulse.main:app` ([[05 PULSE Backend]]) | yes |
| SIA (`sia_core_v3`) | `main/sia_core_v3/sia_core/` | `IntegrityEngine` ([[08 SIA Engine]]) | yes, inside Agent 06 |
| CALIBRE core | `main/calibre_core/` | `create_bundle`, `verify` ([[09 CALIBRE Core]]) | no |

## Two problems it addresses

1. **Consequence** — how a VSC, safety car, pit cycle or traffic changes each driver's situation (charter's four questions) → [[07 Agents and Fusion]].
2. **Integrity** — whether evidence for each decision is present, fresh, consistent, independently sourced, and provably unchanged → [[08 SIA Engine]].

## Objectives → where implemented

| Objective | Implemented in | Note |
|---|---|---|
| Canonical provenance-carrying events | `pulse/contracts.py::EventEnvelope` | [[06 Streaming Kafka and Flink]] |
| Separate event / ingest / replay time | `EventTime`, `IntegrityAgent._event_knowledge_time` | [[08 SIA Engine]] |
| Specialist analysis + revisable fusion | `pulse/agents/*` | [[07 Agents and Fusion]] |
| No guesses presented as facts | `Interpretation`, `FindingStatus`, `CleanAirStatus`, registry regimes | [[11 Data and Lineage]] |
| Verifiable integrity | `sia_core/*` | [[08 SIA Engine]] |
| Replay and recovery | `replay/controller.py`, `sia_core/wal.py` | [[06 Streaming Kafka and Flink]] |
| Fault-tolerant transport | `docker-compose.kafka.yml`, `stream/kafka_io.py` | [[14 Runtime and Configuration]] |
| Scientific evidence | `analytics/baseline_comparison.py`, `generalization_phase_j.py` | [[13 Tests and Validation]] |
| Cockpit | `main/frontend/src/` | [[10 Frontend]] |
| Portable archives | `calibre_core/archive.py` | [[09 CALIBRE Core]] |

## Honest status in three lines

- Data: live public feed + offline FastF1/OpenF1 evaluation are real; the ten replay captures are synthetic or lab-composed [Code].
- Analytics: calibrated intervals are the strength; point error is not better than previous-lap on identical laps [Code: benchmark JSON].
- Runtime: Agent 04 lap learning is unreachable through `main.py` routing [Code + Inferred].

See also: [[16 Gaps and Open Questions]], [16-viva-faq](../16-viva-faq.md).
