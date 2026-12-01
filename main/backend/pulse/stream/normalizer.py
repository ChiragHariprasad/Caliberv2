from __future__ import annotations

import bisect
import logging
from collections import deque
from datetime import datetime
from typing import Any

from pulse.contracts import EventEnvelope
from pulse.routing import RACE_STATE_TRANSITIONS, RACE_STATE_UNKNOWN, norm_topic_for_event

logger = logging.getLogger("pulse.normalizer")


class StreamNormalizer:
    """Python fallback normalizer, with the same semantics as the Flink job (P-11).

    Validates, deduplicates, routes each event to its canonical topic (`pulse.routing`), and
    stamps it with the race-control state valid at its *event time* (K5): a per-(run, session)
    timeline of state changes, looked up with the event's time. Ties go to the race-control
    event, as in Flink's temporal join (`FOR SYSTEM_TIME AS OF` includes equal timestamps).
    """

    # P-10: duplicates are redeliveries that arrive close together, so remembering the most
    # recent IDs is enough; the window keeps memory flat over a full race (~100k events).
    DEDUP_WINDOW = 50_000

    def __init__(self, dedup_window: int = DEDUP_WINDOW) -> None:
        self._seen_events: set[str] = set()
        self._seen_order: deque[str] = deque()
        self._dedup_window = dedup_window
        # (run_id, session) -> sorted event times and the state from each time on
        self._state_times: dict[tuple[str, str], list[datetime]] = {}
        self._state_values: dict[tuple[str, str], list[str]] = {}
        self.processed_count = 0
        self.duplicate_count = 0
        self.invalid_count = 0

    def reset(self) -> None:
        """Clears seen events, race-state timelines and counters for fresh playback/seek."""
        self._seen_events.clear()
        self._seen_order.clear()
        self._state_times.clear()
        self._state_values.clear()
        self.processed_count = 0
        self.duplicate_count = 0
        self.invalid_count = 0

    def race_state_at(self, run_id: str, session_id: str, at: datetime) -> str:
        times = self._state_times.get((run_id, session_id))
        if not times:
            return RACE_STATE_UNKNOWN
        i = bisect.bisect_right(times, at) - 1
        return self._state_values[(run_id, session_id)][i] if i >= 0 else RACE_STATE_UNKNOWN

    def _record_state(self, env: EventEnvelope, state: str) -> None:
        key = (env.run.run_id, env.run.session_instance_id)
        times = self._state_times.setdefault(key, [])
        values = self._state_values.setdefault(key, [])
        i = bisect.bisect_right(times, env.time.event_time_utc)
        times.insert(i, env.time.event_time_utc)
        values.insert(i, state)

    def process(self, raw_data: dict[str, Any] | EventEnvelope) -> tuple[EventEnvelope | None, str | None]:
        """Validates envelope and returns (canonical_envelope, target_topic).

        Returns (None, reason) if invalid or duplicate.
        """
        try:
            envelope = raw_data if isinstance(raw_data, EventEnvelope) else EventEnvelope.model_validate(raw_data)
        except Exception as e:
            self.invalid_count += 1
            logger.warning("Normalizer rejected invalid event payload: %s", e)
            return None, f"INVALID_SCHEMA: {e}"

        if envelope.event_id in self._seen_events:
            self.duplicate_count += 1
            return None, "DUPLICATE_EVENT"
        self._seen_events.add(envelope.event_id)
        self._seen_order.append(envelope.event_id)
        if len(self._seen_order) > self._dedup_window:
            self._seen_events.discard(self._seen_order.popleft())
        self.processed_count += 1

        new_state = RACE_STATE_TRANSITIONS.get(envelope.event_type.upper())
        if new_state is not None:
            self._record_state(envelope, new_state)
        stamped = envelope.model_copy(update={"race_state": self.race_state_at(
            envelope.run.run_id, envelope.run.session_instance_id, envelope.time.event_time_utc)})
        return stamped, norm_topic_for_event(envelope.event_type)
