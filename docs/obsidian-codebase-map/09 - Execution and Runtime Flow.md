# 09 — Execution & Runtime Flow

See [[Canvas/Runtime Pipeline Flow.canvas]].

1. **Backend Initialization:** `uvicorn pulse.main:app` with `PYTHONPATH=E:\Caliberv2\main;E:\Caliberv2\main\backend;E:\Caliberv2\main\sia_core_v3` creates FastAPI app (61 routes verified post-migration).
2. **Replay & State:** [[Files/Backend/pulse/sessions/registry.py|registry.py]] -> [[Files/Backend/pulse/replay/controller.py|controller.py]] reads `captures/<session_id>/envelopes.jsonl` -> emits into `PulseEventBus` or Kafka.
3. **Stream Normalization:** `docker-compose.kafka.yml` mounts `./main/docker/flink/lib/flink-sql-connector-kafka-3.1.0-1.18.jar`; [[Files/Backend/pulse/stream/flink/manager.py|manager.py]] deploys [[Files/Backend/pulse/stream/flink/jobs/normalizer_job.sql|normalizer_job.sql]].
4. **6-Agent Reasoning + SIA WAL:** [[Files/Backend/pulse/agents/fusion.py|ConsequenceFusionEngine]] fuses Agents 01-04 & [[Files/Backend/pulse/integrity/agent.py|IntegrityAgent 06]] -> persists hash-chained assessments via [[Files/SIA/sia_core/wal.py|SIAWALStore]] into `data/sia_ledger.sqlite`.
5. **Frontend Cockpit:** [[Files/Frontend/src/App.tsx|App.tsx]] connects via [[Files/Frontend/src/api.ts|api.ts]] + SSE `/api/stream` (Vite production bundle: `60 modules transformed` cleanly post-migration).
