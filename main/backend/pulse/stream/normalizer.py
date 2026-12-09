from __future__ import annotations

from collections import OrderedDict
from hashlib import blake2b
import logging
from typing import Any

from pulse.contracts import EventEnvelope
from pulse.topics import NORMALISED_TOPICS

logger = logging.getLogger("pulse.normalizer")


class StreamNormalizer:
    """Validates, deduplicates, and normalises raw F1 events into canonical streams."""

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
        self.processed_count = self.duplicate_count = self.invalid_count = self.capacity_exceeded_count = 0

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
            logger.debug("Deduplicated event %s", envelope.event_id)
            return None, "DUPLICATE_EVENT"

        self.processed_count += 1

        # Determine target canonical topic
        event_type = envelope.event_type.upper()
        if event_type in {
            "VSC_DEPLOYED", "VSC_ENDING", "VSC_ENDED",
            "SAFETY_CAR_DEPLOYED", "SAFETY_CAR_ENDING", "SAFETY_CAR_ENDED",
            "RED_FLAG", "YELLOW_FLAG", "INCIDENT_NOTICE", "SESSION_STARTED"
        }:
            target_topic = NORMALISED_TOPICS["race_events"]
        elif event_type in {"LAP_COMPLETED", "SECTOR_COMPLETED"}:
            target_topic = NORMALISED_TOPICS["driver_laps"]
        elif event_type in {
            "POSITION_UPDATE", "DRIVER_TELEMETRY", "CAR_TELEMETRY",
            "CAR_TELEMETRY_SAMPLE", "INTERVAL_UPDATE",
            "PIT_SPEED", "SPEED_TRAP",
        }:
            target_topic = NORMALISED_TOPICS["driver_state"]
        elif event_type in {
            "TYRE_FITTED", "STINT_UPDATE",
            "PIT_ENTRY", "PIT_STOP", "PIT_STOP_RECORDED", "PIT_EXIT",
        }:
            target_topic = NORMALISED_TOPICS["tyre_stints"]
        elif event_type in {"TRACK_STATUS_UPDATE", "SEGMENT_STATUS_UPDATE", "WEATHER_OBSERVATION"}:
            target_topic = NORMALISED_TOPICS["track_segments"]
        else:
            target_topic = NORMALISED_TOPICS["race_events"]

        return envelope, target_topic

