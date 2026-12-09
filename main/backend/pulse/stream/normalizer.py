from __future__ import annotations

import bisect
import logging
from collections import OrderedDict
from datetime import datetime
from hashlib import blake2b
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

    # Dedup is per (session instance, run): a bounded number of live sessions, a few closed ones kept
    # so late redeliveries are still recognised, and a hard cap per session (phase 14 memory bounds).
    MAX_LIVE_SESSIONS = 4
    N_CLOSED_SESSIONS = 2
    MAX_EVENTS_PER_SESSION = 250_000

    def __init__(self, *, max_live_sessions: int = MAX_LIVE_SESSIONS, closed_sessions: int = N_CLOSED_SESSIONS,
                 events_per_session: int = MAX_EVENTS_PER_SESSION) -> None:
        if max_live_sessions < 1 or closed_sessions < 0 or events_per_session < 1:
            raise ValueError("Invalid normalizer retention limits")
        self.max_live_sessions = max_live_sessions
        self.closed_sessions = closed_sessions
        self.events_per_session = events_per_session
        self._live: OrderedDict[tuple[str, str], set[bytes]] = OrderedDict()
        self._closed: OrderedDict[tuple[str, str], set[bytes]] = OrderedDict()
        # (run_id, session) -> sorted event times and the state from each time on (K5)
        self._state_times: dict[tuple[str, str], list[datetime]] = {}
        self._state_values: dict[tuple[str, str], list[str]] = {}
        self.processed_count = 0
        self.duplicate_count = 0
        self.invalid_count = 0
        self.capacity_exceeded_count = 0

    def _retain(self, key: tuple[str, str]) -> None:
        bucket = self._live.pop(key)
        if self.closed_sessions == 0:
            return
        self._closed[key] = bucket
        if len(self._closed) > self.closed_sessions:
            self._closed.popitem(last=False)

    def close_session(self, session_id: str) -> None:
        for key in tuple(self._live):
            if key[0] == session_id:
                self._retain(key)

    def _check_dedupe(self, envelope: EventEnvelope, digest: bytes) -> bool:
        """Record digest if unseen; return True when duplicate without reactivating closed keys."""
        key = (envelope.run.session_instance_id, envelope.run.run_id)
        if key in self._live:
            self._live.move_to_end(key)
            seen = self._live[key]
        elif key in self._closed:
            seen = self._closed[key]
            if digest in seen:
                self._closed.move_to_end(key)
                return True
            if len(seen) >= self.events_per_session:
                self.capacity_exceeded_count += 1
                raise RuntimeError("DEDUP_CAPACITY_EXCEEDED")
            if len(self._live) == self.max_live_sessions:
                self._retain(next(iter(self._live)))
            self._live[key] = self._closed.pop(key)
        else:
            if len(self._live) == self.max_live_sessions:
                self._retain(next(iter(self._live)))
            seen = self._live[key] = set()
        if digest in seen:
            return True
        if len(seen) >= self.events_per_session:
            self.capacity_exceeded_count += 1
            raise RuntimeError("DEDUP_CAPACITY_EXCEEDED")
        seen.add(digest)
        return False

    def reset(self) -> None:
        """Clear every generation for an explicit full normalizer reset."""
        self._live.clear()
        self._closed.clear()
        self._state_times.clear()
        self._state_values.clear()
        self.processed_count = self.duplicate_count = self.invalid_count = self.capacity_exceeded_count = 0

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
            if isinstance(raw_data, EventEnvelope):
                envelope = raw_data
            else:
                envelope = EventEnvelope.model_validate(raw_data)
            digest = blake2b(envelope.event_id.encode("utf-8"), digest_size=16).digest()
        except Exception as e:
            self.invalid_count += 1
            logger.warning("Normalizer rejected invalid event payload: %s", e)
            return None, f"INVALID_SCHEMA: {e}"

        # Deduplication
        if self._check_dedupe(envelope, digest):
            self.duplicate_count += 1
            return None, "DUPLICATE_EVENT"
        self.processed_count += 1

        new_state = RACE_STATE_TRANSITIONS.get(envelope.event_type.upper())
        if new_state is not None:
            self._record_state(envelope, new_state)
        stamped = envelope.model_copy(update={"race_state": self.race_state_at(
            envelope.run.run_id, envelope.run.session_instance_id, envelope.time.event_time_utc)})
        return stamped, norm_topic_for_event(envelope.event_type)
