---
title: Streaming, Kafka and Flink
tags: [caliber, kafka, flink, replay, live]
status: current
related: ["[[05 PULSE Backend]]", "[[02 System Architecture]]", "[[11 Data and Lineage]]", "[[14 Runtime and Configuration]]"]
---

# Streaming, Kafka and Flink

**TL;DR** — Sources call `process_replay_event`; in `KAFKA` mode events go to 9 raw topics, Flink de-duplicates and routes them to 5 normalised topics, and a consumer loop with manual commits and an SQLite offset table feeds the agents. Seeks rebuild locally without Kafka. Canvases: `Canvas/07 Kafka and Flink Topology.canvas`, `Canvas/04 Runtime and Replay Flow.canvas`. Narrative: [05-streaming-pipeline](../05-streaming-pipeline.md).

## Files

| Path | Role | Key symbols |
|---|---|---|
| `main/backend/pulse/topics.py` | topic constants | `RAW_TOPICS`(9), `NORMALISED_TOPICS`(5), `AGENT_TOPICS`(6), `INTELLIGENCE_TOPICS`(4), `raw_topic_for_event` |
| `main/backend/pulse/stream/bus.py` | bus | `publish` (Kafka then local), `local_only` |
| `main/backend/pulse/stream/kafka_client.py` | runtime transport | `KafkaBroker` (confluent producer, aiokafka consumer) |
| `main/backend/pulse/stream/kafka_io.py` | catalogue (70 specs), slots, producer, DLQ, sink, CLI | `build_topic_catalogue`, `ensure_topics`, `verify_topics`, `DriverSlots`, `CalibreProducer.publish_dlq`, `IdempotentVerdictSink` |
| `main/backend/pulse/stream/normalizer.py` | Python normaliser | `StreamNormalizer` |
| `main/backend/pulse/stream/flink/jobs/normalizer_job.sql` | Flink SQL v3 | 9 `kafka` sources, 5 `upsert-kafka` sinks, `ROW_NUMBER` dedup |
| `main/backend/pulse/stream/flink/client.py` | Flink REST + `docker exec sql-client.sh` | `FlinkClient` |
| `main/backend/pulse/stream/flink/manager.py` | job lifecycle | `ensure_normalizer_job_running`, `get_metrics` |
| `main/backend/pulse/main.py` | consumer loop, routing | `kafka_consumer_loop`, `_route_normalized`, `process_replay_event` |
| `main/backend/pulse/replay/controller.py` | replay, seek, checkpoints | `ReplayController` |
| `main/backend/pulse/replay/processor.py` | shared processing path | `ReplayEventProcessor.process` |
| `main/backend/pulse/stream/live_timing.py` | SignalR client + translator | `negotiate`, `run_signalr_session`, `stream_signalr_forever`, `F1LiveStateHub`, `F1LiveEnvelopeTranslator` |
| `main/backend/pulse/stream/live_service.py` | live service | `LiveTimingService.start/stop/ingest_raw_frame` |
| `f1_live.py`, `f1_ui.py`, `main/scripts/f1_live_cli.py` | standalone live tools | CLI |
| `docker-compose.kafka.yml` | brokers, UI, Flink | — |

## Raw → normalised routing

| Raw topic | Normalised topic |
|---|---|
| `race_control`, `session_status` | `race_events` |
| `track_status`, `weather` | `track_segments` |
| `timing.laps` | `driver_laps` |
| `timing.positions`, `telemetry.car` | `driver_state` |
| `tyres.stints`, `pit.events` | `tyre_stints` |

Same routing in Flink SQL and (by event type) in `StreamNormalizer` [Code].

## Consumer loop checklist

1. `getmany(100 ms, 250)`; 2. skip tombstones, retired runs, `bench-`/`diag-` runs, `e2e-session-`/`sess-ph-` sessions, other sessions; 3. skip offsets already in `data/pulse_verdicts.sqlite`; 4. buffer (≤ 5000) while paused; 5. route to handler; 6. insert offset row; 7. on exception publish to `calibre.dlq`; 8. commit batch offsets [Code: `main.py`].

## Replay controller quick facts

| Item | Value |
|---|---|
| Speeds | menu 0.25/0.5/1/2/5×; accepts 0.1–20 |
| Pacing | Δ`session_elapsed_ms` capped at 2.5 s ÷ speed; 25 ms sleep slices |
| Checkpoints | every 2,000 events during seek; ≤ 35 per session; pickled `StateStore.export_checkpoint` |
| Run isolation | new `run_id` per reset/seek/switch; event id suffix `-{run_id}`; old run retired |
| Provenance | legacy `FIA_*` provider claims rewritten at load (`_legacy_source_claim` kept) |
| Failure | processing error → `FAILED`, cursor not advanced |

## Live translator mapping

`SessionInfo`→`SESSION_STARTED`; `DriverList`→`SESSION_ENTRY_LIST`; `TimingData`→`LAP_COMPLETED`/`POSITION_UPDATE`/`PIT_ENTRY`/`PIT_EXIT`/`DRIVER_RETIRED`; `TimingAppData`→`TYRE_FITTED`; `TrackStatus` 1/2/4/5/6/7 → green/yellow/SC/red/VSC/VSC ending; `WeatherData`→`WEATHER_OBSERVATION`; `RaceControlMessages`→`RACE_CONTROL_MESSAGE` [Code].

## Watch-outs

- Normalised topics keyed by `event_id` → driver order not preserved after Flink (DEF-08).
- Integrity findings topic not in catalogue (DEF-02).
- Flink connector JAR is git-ignored → [[14 Runtime and Configuration]].
- Transactions/EOS classes unused at runtime.

Related: [[07 Agents and Fusion]] · [[13 Tests and Validation]]
