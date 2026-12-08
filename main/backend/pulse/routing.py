"""One routing table for both normalizers (Python fallback and the Flink SQL job).

- `raw_topic_for_event`: where an event is first produced.
- `norm_topic_for_event`: which canonical topic it goes to after normalisation.
- `RACE_STATE_TRANSITIONS`: race-control events that change the race-wide state
  (green / VSC / SC / red / chequered). Every canonical event is stamped with the state
  valid at its *event time* (K5): the Flink job does it with an event-time temporal join,
  the Python normalizer with the same table and a per-session timeline.
- `event_key`: the Kafka key, `session:driver` (or `session:segment`, or `session`).

The Flink SQL is generated from these tables (`flink_route_case`, `flink_state_case`), so the
two paths cannot drift apart; `tests/test_normalizer_parity.py` checks both.
"""
from __future__ import annotations

from pulse.topics import NORMALISED_TOPICS, RAW_TOPIC, RAW_TOPICS

# Event types by their former raw category; all go to the single raw topic (see pulse.topics).
_RAW: dict[str, tuple[str, ...]] = {
    "race_control": (
        "VSC_DEPLOYED", "VSC_ENDING", "VSC_ENDED",
        "SAFETY_CAR_DEPLOYED", "SAFETY_CAR_ENDING", "SAFETY_CAR_ENDED",
        "RED_FLAG", "YELLOW_FLAG", "INCIDENT_NOTICE", "TRACK_STATUS_GREEN",
        "RACE_CONTROL_NOTICE", "RACE_CONTROL_MESSAGE", "CHEQUERED_FLAG",
        "GREEN_FLAG", "STEWARD_DECISION", "DRIVER_RETIRED", "DRIVER_DNS",
        "SESSION_STARTED", "SESSION_ENTRY_LIST", "SESSION_CHEQUERED",
    ),
    "session_status": ("SESSION_STATUS", "SESSION_STATUS_UPDATE"),
    "track_status": ("TRACK_STATUS_UPDATE", "SEGMENT_STATUS_UPDATE"),
    "timing_laps": ("LAP_COMPLETED", "SECTOR_COMPLETED"),
    "timing_positions": ("POSITION_UPDATE", "INTERVAL_UPDATE", "DRIVER_TELEMETRY"),
    "telemetry_car": ("CAR_TELEMETRY", "CAR_TELEMETRY_SAMPLE"),
    "weather": ("WEATHER_OBSERVATION",),
    "tyres_stints": ("TYRE_FITTED", "STINT_UPDATE"),
    "pit_events": ("PIT_ENTRY", "PIT_STOP", "PIT_STOP_RECORDED", "PIT_EXIT"),
}
RAW_ROUTES: dict[str, str] = {et: RAW_TOPICS[name] for name, ets in _RAW.items() for et in ets}
RAW_DEFAULT = RAW_TOPIC

_NORM: dict[str, tuple[str, ...]] = {
    "driver_laps": ("LAP_COMPLETED", "SECTOR_COMPLETED"),
    "driver_state": (
        "POSITION_UPDATE", "DRIVER_TELEMETRY", "CAR_TELEMETRY", "CAR_TELEMETRY_SAMPLE",
        "INTERVAL_UPDATE", "PIT_SPEED", "SPEED_TRAP",
    ),
    "tyre_stints": ("TYRE_FITTED", "STINT_UPDATE", "PIT_ENTRY", "PIT_STOP", "PIT_STOP_RECORDED", "PIT_EXIT"),
    "track_segments": ("TRACK_STATUS_UPDATE", "SEGMENT_STATUS_UPDATE", "WEATHER_OBSERVATION"),
}
NORM_ROUTES: dict[str, str] = {et: NORMALISED_TOPICS[name] for name, ets in _NORM.items() for et in ets}
NORM_DEFAULT = NORMALISED_TOPICS["race_events"]  # race control, session status, stewards, retirements

# Race-wide state after each state-changing race-control event. Before the first one the state is UNKNOWN.
RACE_STATE_TRANSITIONS: dict[str, str] = {
    "SESSION_STARTED": "GREEN", "GREEN_FLAG": "GREEN", "TRACK_STATUS_GREEN": "GREEN",
    "VSC_DEPLOYED": "VSC", "VSC_ENDING": "VSC_ENDING", "VSC_ENDED": "GREEN",
    "SAFETY_CAR_DEPLOYED": "SC", "SAFETY_CAR_ENDING": "SC_ENDING", "SAFETY_CAR_ENDED": "GREEN",
    "RED_FLAG": "RED",
    "CHEQUERED_FLAG": "CHEQUERED", "SESSION_CHEQUERED": "CHEQUERED",
}
RACE_STATE_UNKNOWN = "UNKNOWN"


def raw_topic_for_event(event_type: str) -> str:
    return RAW_ROUTES.get(event_type.upper(), RAW_DEFAULT)


def norm_topic_for_event(event_type: str) -> str:
    return NORM_ROUTES.get(event_type.upper(), NORM_DEFAULT)


def event_key(session_instance_id: str, driver_number: int | None = None, segment_id: str | None = None) -> str:
    if driver_number is not None:
        return f"{session_instance_id}:{driver_number}"
    if segment_id:
        return f"{session_instance_id}:{segment_id}"
    return session_instance_id


def _sql_case(column: str, mapping: dict[str, str], default: str) -> str:
    by_value: dict[str, list[str]] = {}
    for k, v in sorted(mapping.items()):
        by_value.setdefault(v, []).append(k)
    whens = "\n".join(
        f"        WHEN {column} IN ({', '.join(repr(k) for k in keys)}) THEN {v!r}"
        for v, keys in sorted(by_value.items())
    )
    return f"CASE\n{whens}\n        ELSE {default}\n    END"


def flink_route_case(column: str = "event_type") -> str:
    """SQL CASE giving the canonical topic for an event type (same table as `norm_topic_for_event`)."""
    return _sql_case(f"UPPER({column})", NORM_ROUTES, repr(NORM_DEFAULT))


def flink_state_case(column: str = "event_type") -> str:
    """SQL CASE giving the race state after a race-control event, NULL if it changes nothing."""
    return _sql_case(f"UPPER({column})", RACE_STATE_TRANSITIONS, "CAST(NULL AS STRING)")
