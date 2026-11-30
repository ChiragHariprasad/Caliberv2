# 09 — Execution & Runtime Flow

See [[Canvas/Runtime Pipeline Flow.canvas]], [[Canvas/Infrastructure and Execution.canvas]], and [[Canvas/Replay Architecture.canvas]].

For the source-led walkthroughs—including the difference between normal Kafka publication and local-only seek reconstruction—read [Runtime and Data Flow](../handbook/02-runtime-and-data-flow.md). This note is the vault navigation summary; the handbook is the narrative source of truth.

1. **Backend Initialization (`main/backend/pulse/main.py`):** `uvicorn pulse.main:app` with `PYTHONPATH=E:\Caliberv2;E:\Caliberv2\main\backend;E:\Caliberv2\main\sia_core_v3` runs `Settings.validate_security_posture()`, wires the 6 agents + `StateStore`, mounts `/api/*` + `/api/integrity/*` + `/api/live/*`, and connects `LiveTimingService.set_emitter(...)`.
2. **Event Acquisition (`REPLAY`, `LIVE`, `SIMULATED`):**
   - `REPLAY`: [[Files/Backend/pulse/sessions/registry.py|registry.py]] (`13` sessions) -> [[Files/Backend/pulse/replay/controller.py|controller.py]] streams `captures/<session_id>/envelopes.jsonl` with keyframe checkpoints (`CHECKPOINT_INTERVAL=2000`, max `35`) and `publish=False` local seek rebuilds.
   - `LIVE` *(commit `d418732`)*: [[Files/Backend/pulse/stream/live_timing.py|live_timing.py]] connects via SignalR Core/Legacy to `livetiming.formula1.com` (`12` `PUBLIC_STREAMS`, optional `.z`) -> [[Files/Backend/pulse/stream/live_service.py|live_service.py]] emits `RunMode.LIVE` envelopes into `process_replay_event(..., publish=True)` under session `f1-live-current`.
   - `SIMULATED`: `ScenarioRunner` runs deterministic VSC simulation via `/api/runs/{run_id}/controls`.
3. **Stream Normalization (`KAFKA` vs `MEMORY`):** `docker-compose.kafka.yml` runs 3 KRaft brokers (`localhost:19092..19094` / internal `:29092`), Kafka UI (`:8080`), Flink JobManager (`:8081`), and TaskManager (`4` slots) mounting `./main/docker/flink/lib/flink-sql-connector-kafka-3.1.0-1.18.jar`; [[Files/Backend/pulse/stream/flink/manager.py|manager.py]] ensures [[Files/Backend/pulse/stream/flink/jobs/normalizer_job.sql|normalizer_job.sql]] (`5` `upsert-kafka` sinks keyed by `event_id`). Consumer `pulse-backend-normalised-consumer-v2` records coordinates in `IdempotentVerdictSink` ([[Files/Datasets/pulse_verdicts.sqlite|data/pulse_verdicts.sqlite]]).
4. **6-Agent Reasoning + SIA WAL:** Agents `01–04` and [[Files/Backend/pulse/integrity/agent.py|IntegrityAgent 06]] -> [[Files/Backend/pulse/agents/fusion.py|ConsequenceFusionEngine]] (`05`) persist hash-chained SIA assessments via [[Files/SIA/sia_core/wal.py|SIAWALStore]] into [[Files/Datasets/sia_ledger.sqlite|data/sia_ledger.sqlite]].
5. **Frontend Cockpit:** [[Files/Frontend/src/App.tsx|App.tsx]] serves `6` views (incl. [[Files/Frontend/src/components/live/LiveTimingView.tsx|LiveTimingView.tsx]]) via [[Files/Frontend/src/api.ts|api.ts]] + bounded SSE `/api/stream` (`500`-event ring, `64` max listeners).

```mermaid
flowchart TD
    SRC["Live SignalR (f1-live-current) / Captures (10) / ScenarioRunner"] --> PROC["ReplayEventProcessor\n(publish=True live vs False seek)"]
    PROC -->|"KAFKA mode"| K["3-Broker KRaft -> Flink v3 (upsert-kafka) -> Consumer + pulse_verdicts.sqlite"]
    PROC -->|"MEMORY or seek rebuild"| BUS["In-Memory Dispatch"]
    K --> BUS
    BUS --> AG["Agents 01-04 + Agent 06 IntegrityAgent -> SIAWALStore (sia_ledger.sqlite)"]
    AG --> FUS["Agent 05 ConsequenceFusion -> StateStore + SSE (/api/stream)"]
    FUS --> UI["React 19 Cockpit (6 Views)"]
```
