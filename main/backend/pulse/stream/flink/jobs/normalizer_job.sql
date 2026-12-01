-- PULSE canonical normalizer (Flink SQL). TEMPLATE: rendered by pulse/stream/flink/manager.py.
-- {{...}} placeholders come from pulse.routing, the same table the Python fallback normalizer uses,
-- so routing and race-state semantics cannot drift between the two (P-11).
--
-- What it does (K5):
--   1. reads every raw topic as one stream, with event-time watermarks on the record timestamp,
--      which the producer sets to the run's event clock (ReplayController._run_clock_ms);
--   2. keeps a versioned race-state table per (run, session): GREEN / VSC / SC / RED / ... from
--      race-control events;
--   3. event-time temporal join: stamps each event with the race state valid AT ITS EVENT TIME;
--   4. routes it to its canonical topic, keyed `session:driver` exactly as the producer keyed it,
--      with the stamp in the `race_state` Kafka header.
-- Repeated records (e.g. replay of a checkpoint after a restart) keep their stream_seq and are
-- dropped by the consumer's sequence tracker; there is no exactly-once machinery (D7).

SET 'execution.runtime-mode' = 'streaming';
SET 'pipeline.name' = '{{JOB_NAME}}';
SET 'table.local-time-zone' = 'UTC';
SET 'table.exec.source.idle-timeout' = '2 s';
SET 'execution.checkpointing.interval' = '10 s';

CREATE TABLE raw_events (
    raw_payload STRING,
    -- Event time. The producer sets each record's Kafka timestamp (CreateTime) to the event's run
    -- clock (time.replay_clock_ms: event_time_utc + a per-run offset, 0 for live data), so this is
    -- event time, not broker time. (A watermark over JSON_VALUE hits a Flink 1.18 codegen bug:
    -- "Cannot determine simple type name org".)
    event_ts TIMESTAMP_LTZ(3) METADATA FROM 'timestamp',
    WATERMARK FOR event_ts AS event_ts - INTERVAL '1' SECOND
) WITH (
    'connector' = 'kafka',
    'topic' = '{{RAW_TOPICS}}',
    'properties.bootstrap.servers' = '{{BOOTSTRAP}}',
    'properties.group.id' = 'pulse-flink-normalizer-v4',
    'scan.startup.mode' = 'group-offsets',
    'properties.auto.offset.reset' = 'latest',
    'format' = 'raw'
);

CREATE VIEW events AS
SELECT
    raw_payload,
    event_ts,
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

CREATE VIEW race_state_changes AS
SELECT run_key, race_state, event_ts FROM (
    SELECT run_key, event_ts, {{STATE_CASE}} AS race_state FROM events
) WHERE race_state IS NOT NULL;

-- Versioned view: the latest state per (run, session), versioned by event time.
CREATE VIEW race_state_versioned AS
SELECT run_key, race_state, event_ts FROM (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY run_key ORDER BY event_ts DESC) AS rn
    FROM race_state_changes
) WHERE rn = 1;

CREATE VIEW stamped AS
SELECT
    e.k,
    e.raw_payload,
    MAP['race_state', ENCODE(COALESCE(s.race_state, 'UNKNOWN'), 'UTF-8')] AS headers,
    {{ROUTE_CASE}} AS target
FROM events AS e
LEFT JOIN race_state_versioned FOR SYSTEM_TIME AS OF e.event_ts AS s
ON e.run_key = s.run_key;

{{SINK_TABLES}}

EXECUTE STATEMENT SET
BEGIN
{{INSERTS}}
END;
