-- PULSE canonical normalizer (Flink SQL). TEMPLATE: rendered by pulse/stream/flink/manager.py.
-- {{...}} placeholders come from pulse.routing, the same table the Python fallback normalizer uses,
-- so routing and race-state semantics cannot drift between the two (P-11).
--
-- What it does (K5):
--   1. reads every raw topic as one stream, with event-time watermarks on the record timestamp,
--      which the producer sets to the run's event clock (ReplayController._run_clock_ms);
--   2. derives the race-wide state per (run, session): GREEN / VSC / SC / RED / ... from
--      race-control events;
--   3. stamps each event, in event-time order, with the race state valid AT ITS EVENT TIME;
--   4. routes it to its canonical topic, keyed `session:driver` exactly as the producer keyed it,
--      with the stamp in the `race_state` Kafka header.
-- Repeated records (e.g. replay of a checkpoint after a restart) keep their stream_seq and are
-- dropped by the consumer's sequence tracker; there is no exactly-once machinery (D7).

SET 'execution.runtime-mode' = 'streaming';
SET 'pipeline.name' = '{{JOB_NAME}}';
SET 'table.local-time-zone' = 'UTC';
-- No idle timeout: excluding an idle partition made its next records "late" (8,745 of 71,950 were
-- dropped in a test); the producer's per-partition heartbeats keep every watermark moving instead.
SET 'execution.checkpointing.interval' = '10 s';
-- Bounds dedup state (a race is under 2 h of event time); the race-state accumulator is touched by
-- every row, so it does not expire while a run is active.
SET 'table.exec.state.ttl' = '2 h';

CREATE TABLE raw_events (
    raw_payload STRING,
    -- Event time. The producer sets each record's Kafka timestamp (CreateTime) to the event's run
    -- clock (time.replay_clock_ms: event_time_utc + a per-run offset, 0 for live data), so this is
    -- event time, not broker time. (A watermark over JSON_VALUE hits a Flink 1.18 codegen bug:
    -- "Cannot determine simple type name org".)
    event_ts TIMESTAMP_LTZ(3) METADATA FROM 'timestamp',
    proc_time AS PROCTIME(),
    -- No out-of-orderness allowance: the producer sends each partition in event-time order. It also
    -- sends HEARTBEAT records (no event_id, filtered out below) to every partition, so all partition
    -- watermarks advance and the tail is emitted when traffic pauses.
    -- 1 ms behind the newest timestamp: many events share a timestamp (all cars' channels at one
    -- instant), and with no allowance every later record at that instant was dropped as late.
    WATERMARK FOR event_ts AS event_ts - INTERVAL '0.001' SECOND
) WITH (
    'connector' = 'kafka',
    'topic' = '{{RAW_TOPICS}}',
    'properties.bootstrap.servers' = '{{BOOTSTRAP}}',
    -- one group per job version: a changed job starts at the latest offset instead of replaying a
    -- backlog left by an older version (restarts of the same version restore from checkpoints)
    'properties.group.id' = '{{JOB_NAME}}',
    -- A new deployment reads from the moment it was submitted, so nothing produced while the job is
    -- still starting is skipped ('latest' resolved only when the reader began, ~10 s later, and lost
    -- the first events of a run). Restarts of the same job restore their offsets from checkpoints.
    'scan.startup.mode' = 'timestamp',
    'scan.startup.timestamp-millis' = '{{START_MS}}',
    'format' = 'raw'
);

CREATE VIEW events AS
SELECT
    raw_payload,
    event_ts,
    proc_time,
    JSON_VALUE(raw_payload, '$.event_id') AS event_id,
    UPPER(JSON_VALUE(raw_payload, '$.event_type')) AS event_type,
    JSON_VALUE(raw_payload, '$.run.run_id') || '|' || JSON_VALUE(raw_payload, '$.run.session_instance_id') AS run_key,
    -- the producer's key (pulse.routing.event_key): session:driver, session:segment, or session
    CASE
        WHEN JSON_VALUE(raw_payload, '$.subject.driver_number') IS NOT NULL
            THEN JSON_VALUE(raw_payload, '$.run.session_instance_id') || ':' || JSON_VALUE(raw_payload, '$.subject.driver_number')
        WHEN JSON_VALUE(raw_payload, '$.subject.segment_id') IS NOT NULL
            THEN JSON_VALUE(raw_payload, '$.run.session_instance_id') || ':' || JSON_VALUE(raw_payload, '$.subject.segment_id')
        ELSE JSON_VALUE(raw_payload, '$.run.session_instance_id')
    END AS k
FROM raw_events
WHERE JSON_VALUE(raw_payload, '$.event_id') IS NOT NULL AND JSON_VALUE(raw_payload, '$.event_type') IS NOT NULL;

-- Event-time race-state stamping: an OVER window ordered by event time per (run, session).
-- Flink buffers each row until the watermark passes it and then evaluates the window in event-time
-- order, so LAST_VALUE (which skips NULLs) is the state set by the latest race-control change at or
-- before the row's event time. RANGE ... CURRENT ROW includes rows with an equal timestamp, so a
-- race-control change applies to events at the same instant (same rule as the Python normalizer).
-- (A temporal join against a ROW_NUMBER-deduplicated versioned view was tried first; on Flink 1.18
-- it stamped every later event with the first version only, see docs/REMEDIATION_LOG.md.)
CREATE VIEW stamped_all AS
SELECT
    k,
    raw_payload,
    event_id,
    proc_time,
    MAP['race_state', ENCODE(COALESCE(
        LAST_VALUE(state_change) OVER (
            PARTITION BY run_key ORDER BY event_ts
            RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW),
        'UNKNOWN'), 'UTF-8')] AS headers,
    target
FROM (
    SELECT k, raw_payload, run_key, event_ts, event_id, proc_time,
           {{STATE_CASE}} AS state_change,
           {{ROUTE_CASE}} AS target
    FROM events
);

-- Deduplicate by event_id after stamping (copies share an event time, hence the same stamp),
-- keeping the first copy seen: insert-only output, state bounded by table.exec.state.ttl.
CREATE VIEW stamped AS
SELECT k, raw_payload, headers, target FROM (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY event_id ORDER BY proc_time ASC) AS rn FROM stamped_all
) WHERE rn = 1;

{{SINK_TABLES}}

EXECUTE STATEMENT SET
BEGIN
{{INSERTS}}
END;
