from __future__ import annotations

import logging
from collections import deque
from typing import Any

from pulse.contracts import EventEnvelope
from pulse.topics import NORMALISED_TOPICS

logger = logging.getLogger("pulse.normalizer")


class StreamNormalizer:
    """Validates, deduplicates, and normalises raw F1 events into canonical streams."""

    # P-10: duplicates are redeliveries that arrive close together, so remembering the most
    # recent IDs is enough; the window keeps memory flat over a full race (~100k events).
    DEDUP_WINDOW = 50_000

    def __init__(self, dedup_window: int = DEDUP_WINDOW) -> None:
        self._seen_events: set[str] = set()
        self._seen_order: deque[str] = deque()
        self._dedup_window = dedup_window
        self.processed_count = 0
        self.duplicate_count = 0
        self.invalid_count = 0

    def reset(self) -> None:
        """Clears seen events and resets processing counters for fresh playback/seek."""
        self._seen_events.clear()
        self._seen_order.clear()
        self.processed_count = 0
        self.duplicate_count = 0
        self.invalid_count = 0

    def process(self, raw_data: dict[str, Any] | EventEnvelope) -> tuple[EventEnvelope | None, str | None]:
        """Validates envelope and returns (canonical_envelope, target_topic).

        Returns (None, reason) if invalid or duplicate.
        """
        try:
            if isinstance(raw_data, EventEnvelope):
                envelope = raw_data
            else:
                envelope = EventEnvelope.model_validate(raw_data)
        except Exception as e:
            self.invalid_count += 1
            logger.warning("Normalizer rejected invalid event payload: %s", e)
            return None, f"INVALID_SCHEMA: {e}"

        # Deduplication
        if envelope.event_id in self._seen_events:
            self.duplicate_count += 1
            logger.debug("Deduplicated event %s", envelope.event_id)
            return None, "DUPLICATE_EVENT"

        self._seen_events.add(envelope.event_id)
        self._seen_order.append(envelope.event_id)
        if len(self._seen_order) > self._dedup_window:
            self._seen_events.discard(self._seen_order.popleft())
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

