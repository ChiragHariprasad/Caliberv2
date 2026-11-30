---
title: Decisions
tags: [caliber, decisions, adr]
status: current
related: ["[[03 History Timeline]]", "[[02 System Architecture]]", "[[16 Gaps and Open Questions]]"]
---

# Decisions

**TL;DR** — Index of the 30 decisions documented in [04-decision-log](../04-decision-log.md), each mapped to the code that embodies it and to the strength of its recorded rationale. "Recorded" = rationale exists in a project document ([Doc]); "Inferred" = this documentation's reasoning.

| ID | Decision | Embodied in | Rationale |
|---|---|---|---|
| D01 | Kafka backbone | `pulse/stream/*`, `topics.py` | Recorded (ADR-003) |
| D02 | 3-broker KRaft, RF 3, ISR 2 | `docker-compose.kafka.yml`, `kafka_io.TopicSpec` | Recorded (`badc07f:docs/kafka/DECISIONS.md`) |
| D03 | Hybrid client, central `kafka_io` | `kafka_client.KafkaBroker`, `kafka_io` | Recorded (EOS motive) |
| D04 | Driver-affine 11 partitions | `kafka_io.DriverSlots`, `driver_partition` | Recorded |
| D05 | Flink SQL normaliser + Python fallback | `stream/flink/*`, `normalizer.py` | Original intent recorded; current role **unexplained** |
| D06 | KAFKA / MEMORY / SIMULATOR | `config.transport_mode`, `main.py` | Recorded |
| D07 | Canonical JSON `EventEnvelope` | `contracts.py` | Recorded (ADR-007/008/009/015) |
| D08 | Simulator-first, capture replay | `simulator/`, `replay/controller.py` | Recorded (ADR-014) |
| D09 | 4 specialists + deterministic fusion | `agents/*` | Recorded (ADR-005/006) |
| D10 | Strict confirmation policy | `fusion._classify_v2_status` | Recorded (PULSE-ADR-012) |
| D11 | Tri-state clean air | `pace_and_tyre.resolve_clean_air_status` | Recorded |
| D12 | Causal statistical models, not ML | `analytics/pace_and_tyre.py` | Partly recorded; inferred |
| D13 | Scalar 4-state lattice | `sia_core/algebra.py` | Recorded (PULSE-ADR-010) |
| D14 | Contracts + origin lineage | `sia_core/contract.py`, `model.OriginRegistry` | Recorded in code docstrings |
| D15 | Content hash + record hash | `sia_core/verdict.make_record` | Recorded in docstrings |
| D16 | Bitemporal index | `verdict.BitemporalIndex` | Recorded in docstrings |
| D17 | Pre-admission finality quarantine | `engine.admit_atom/admit_fact` | Recorded (PULSE-ADR-011) |
| D18 | SQLite WAL + manual commits + offset dedup | `wal.py`, `main.kafka_consumer_loop`, `IdempotentVerdictSink` | Recorded (PULSE-ADR-009) |
| D19 | Checkpoint seek, local rebuild, run IDs | `replay/controller.seek`, `bus.local_only` | Recorded (history doc) |
| D20 | SSE | `api/router.event_stream` | **Not recorded** |
| D21 | OSM centrelines, progress positions | `circuits/data/README.md` | Recorded |
| D22 | Data regimes + load-time relabel | `sessions/registry.py`, `replay/controller.py` | Recorded (ROADMAP) |
| D23 | Fail-closed security, shared key | `config.py`, `api/security.py` | Recorded (PULSE-ADR-014) |
| D24 | LLM optional and unused | `intelligence/groq_client.py` | Why unused: **unknown** |
| D25 | Public live timing feed | `stream/live_timing.py` | Recorded (PULSE-ADR-019); licensing open |
| D26 | OpenF1 for evaluation | `analytics/generalization_phase_j.py` | Reversal of ADR-011 unexplained |
| D27 | CALIBRE v4 library | `calibre_core/*` | Recorded in docstrings and plan doc |
| D28 | `main/`, `legacy/`, `redundant/` layout | repository | Recorded (PULSE-ADR-018) |
| D29 | No patents | — | Recorded (PULSE-ADR-016) |
| D30 | Template explanations | `verdict.explain` | Inferred |

## Where the original decisions are

- Original 20 ADRs: `git show 8404aee:docs/09-decision-log.md`.
- Kafka decisions: `git show badc07f:docs/kafka/DECISIONS.md`.
- Later PULSE-ADR-009…019: `git show 22acdd6:docs/decisions/DECISION_LOG.md`.

Related: [[03 History Timeline]] · [[16 Gaps and Open Questions]]
