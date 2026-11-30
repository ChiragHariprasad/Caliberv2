---
title: Gaps and Open Questions
tags: [caliber, gaps, risks, questions]
status: current
related: ["[[07 Agents and Fusion]]", "[[08 SIA Engine]]", "[[11 Data and Lineage]]", "[[13 Tests and Validation]]", "[[14 Runtime and Configuration]]"]
---

# Gaps and Open Questions

**TL;DR** — Where the code falls short of its intent, which Phase K defects remain, and what only the owner can answer. Full ledger with old-doc discrepancies: [17-limitations-gaps-and-open-questions](../17-limitations-gaps-and-open-questions.md).

## Code locations of the main gaps

| Gap | File:area | Note |
|---|---|---|
| Agent 04 never gets `LAP_COMPLETED`; Agent 03 never gets race events | `main/backend/pulse/main.py` handlers `normalized_driver_laps_handler`, `normalized_race_events_handler` | [[07 Agents and Fusion#Routing gap]] |
| Fusion uses scalar integrity, one alert per driver (DEF-03) | `agents/fusion.py::on_finding`; `integrity/agent.py::_emit_integrity_finding` | [[08 SIA Engine]] |
| Guard band stays HEALTHY (DEF-04) | `sia_core/evaluator.py::_eval_constraint` (`bounds` with `uncertainty`) | [[08 SIA Engine]] |
| Fact quarantine ignores scope (DEF-01 residual) | `sia_core/engine.py::_has_open_target_for_fact` | [[08 SIA Engine]] |
| Integrity topic not in catalogue (DEF-02) | `stream/kafka_io.py::build_topic_catalogue` | [[06 Streaming Kafka and Flink]] |
| Driver order lost after Flink; paused buffer drop (DEF-08) | `normalizer_job.sql` sinks; `main.py` `paused_replay_buffer` | [[06 Streaming Kafka and Flink]] |
| Wet / red-flag evaluation bugs (DEF-05/06) | `analytics/baseline_comparison.py` ~233; `analytics/generalization_phase_j.py` ~93–101 | [[13 Tests and Validation]] |
| Interval wrapper only in harness (DEF-07) | `baseline_comparison.py::evaluate_all_baselines_on_race` | [[07 Agents and Fusion]] |
| UI copy contradicts regimes (DEF-09) | `ParticipantShelf.tsx`, `DriverTelemetryModal.tsx`, `AppHeader.tsx` | [[10 Frontend]] |
| UI cannot authenticate | `frontend/src/api.ts::postJson` | [[10 Frontend]] |
| Synthetic grid in all captures | `captures/*/entry_list.json`; generator scripts | [[11 Data and Lineage]] |
| Flink JAR git-ignored; Dockerfile lacks SIA | `.gitignore` `lib/`; `main/backend/Dockerfile` | [[14 Runtime and Configuration]] |
| Dead code | `intelligence/groq_client.py`, `kafka_io.TransactionalProcessor/CalibreConsumer/UnifiedKafkaBroker`, `bridge.finding_to_atom`, `sia_core/witnesses.py` | — |

## Owner questions (short form)

1. Pre-git origin of the code (and any `E:\CALIBER` project)?
2. Is the routing gap intended? Should it be fixed?
3. Legal basis for live feed, OpenF1/Jolpica use and committed caches?
4. Regenerate LAB captures honestly, or keep as legacy?
5. Flink's intended role going forward?
6. CALIBRE core: integrate or keep separate?
7. Delete or implement the Groq LLM client?
8. Who performed Phase K; which DEFs will be fixed?
9. Which metrics (own-subset vs common-support) for reports?
10. Target deployment security level?
11. Update or retire `main/scripts/check_docs.py`?
12. Keep or drop the uncommitted README link to the removed docs/handbook folder?

Related: [[03 History Timeline]] · [[04 Decisions]]
