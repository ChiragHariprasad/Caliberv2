"""Kafka topic catalogue: the single source of truth for every topic PULSE produces or consumes.

Every topic here is created by `pulse.stream.kafka_io.ensure_topics`, and startup fails if one
is missing (CH-04/K11). A topic that nothing produces or consumes does not belong here.

Keys are `session:driver` for driver events and `session` for session-wide ones; the default
(murmur2) partitioner places them, identically from Python and from Flink (CH-11/K4).
"""

# Raw events as they arrive from replay / live ingestion: ONE topic with ONE partition.
# Nothing ever consumed the old per-type raw topics separately (both normalizers read all of them).
# One partition because Flink's event-time stage needs the raw stream in event-time order: across
# several partitions, records of a partition Flink read later were dropped as late (359 of ~2,800
# in a 40 s run at 5x, measured with 3 partitions). Kafka orders a single partition, the producer
# writes in event-time order, and the measured load (max 31 events/s at 1x) is a tiny fraction of
# one partition's capacity.
RAW_TOPIC = "pulse.raw.events.v1"
# The former per-type names, kept so existing callers still resolve; they all mean RAW_TOPIC.
RAW_TOPICS = dict.fromkeys(
    ("race_control", "track_status", "timing_laps", "timing_positions", "telemetry_car",
     "weather", "tyres_stints", "pit_events", "session_status"),
    RAW_TOPIC,
)

# Canonical events (normalised, deduplicated, stamped with the race-control state; Flink or Python).
NORMALISED_TOPICS = {
    "race_events": "pulse.norm.race_events.v1",
    "driver_laps": "pulse.norm.driver_laps.v1",
    "driver_state": "pulse.norm.driver_state.v1",
    "track_segments": "pulse.norm.track_segments.v1",
    "tyre_stints": "pulse.norm.tyre_stints.v1",
}

# Findings published by each specialist agent.
AGENT_TOPICS = {
    "event_context": "pulse.agent.event_context.findings.v1",
    "track_state": "pulse.agent.track_state.findings.v1",
    "vehicle_response": "pulse.agent.vehicle_response.findings.v1",
    "tyre_strategy": "pulse.agent.tyre_strategy.findings.v1",
    "integrity": "pulse.agent.integrity.findings.v1",
}

# Fused assessments.
INTELLIGENCE_TOPICS = {
    "driver_impact": "pulse.intelligence.driver_impact.v1",
}

# Records a handler could not process (poison messages), with their coordinates.
DLQ_TOPIC = "pulse.dlq.v1"

# Topics carrying per-driver events: these get `driver_partitions` partitions; the rest get 1.
DRIVER_KEYED_TOPICS = frozenset({
    NORMALISED_TOPICS["driver_laps"], NORMALISED_TOPICS["driver_state"], NORMALISED_TOPICS["tyre_stints"],
    AGENT_TOPICS["vehicle_response"], AGENT_TOPICS["tyre_strategy"], AGENT_TOPICS["integrity"],
    INTELLIGENCE_TOPICS["driver_impact"],
})

ALL_TOPICS = [
    RAW_TOPIC, *NORMALISED_TOPICS.values(), *AGENT_TOPICS.values(),
    *INTELLIGENCE_TOPICS.values(), DLQ_TOPIC,
]



# Routing helpers live with the routing table (pulse.routing, which imports this module);
# these thin wrappers keep the existing `from pulse.topics import ...` callers working.
def raw_topic_for_event(event_type: str) -> str:
    from pulse.routing import raw_topic_for_event as _f

    return _f(event_type)


def routing_key(session_instance_id: str, driver_number: int | None = None, segment_id: str | None = None) -> str:
    from pulse.routing import event_key

    return event_key(session_instance_id, driver_number, segment_id)

__all__ = [
    "AGENT_TOPICS", "ALL_TOPICS", "DLQ_TOPIC", "DRIVER_KEYED_TOPICS", "INTELLIGENCE_TOPICS",
    "NORMALISED_TOPICS", "RAW_TOPIC", "RAW_TOPICS", "raw_topic_for_event", "routing_key",
]
