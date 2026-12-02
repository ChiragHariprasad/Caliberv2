"""Phase 3 unit tests for the Kafka layer (no broker needed).

1. Topic catalogue: exactly the topics in pulse.topics; driver-keyed topics get the driver partitions.
2. Replication follows the cluster size (1 broker: RF 1; 3+: RF 3, min ISR 2).
3. SequenceTracker: duplicates dropped, reordering tolerated, losses declared (D7).
4. Producer bytes pass through untouched (verdict-hash parity).
5. One routing table: the Python normalizer and the generated Flink SQL route every event type alike.
6. Race-state stamping by event time (K5).

The old DriverSlots tests were removed with DriverSlots itself (CH-11/K4: the key decides the partition).
"""
from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime, timedelta

from pulse.contracts import EventEnvelope
from pulse.routing import NORM_ROUTES, RACE_STATE_TRANSITIONS, flink_route_case, flink_state_case, norm_topic_for_event
from pulse.stream.kafka_io import SequenceTracker, TopicSpec, build_topic_catalogue, replication_for
from pulse.stream.normalizer import StreamNormalizer
from pulse.topics import ALL_TOPICS, DLQ_TOPIC, DRIVER_KEYED_TOPICS, NORMALISED_TOPICS


def test_catalogue_is_exactly_the_runtime_topics():
    cat = build_topic_catalogue(driver_partitions=3)
    names = [s.name for s in cat]
    assert names == ALL_TOPICS and len(set(names)) == len(names)
    assert DLQ_TOPIC in names
    assert not [n for n in names if n.startswith(("calibre.", "pulse.features.", "pulse.ops."))]
    for s in cat:
        assert s.partitions == (3 if s.name in DRIVER_KEYED_TOPICS else 1)


def test_replication_follows_cluster_size():
    assert replication_for(1) == (1, 1)
    assert replication_for(2) == (2, 1)
    assert replication_for(3) == (3, 2)
    assert replication_for(5) == (3, 2)
    cfg = TopicSpec("t", 3).configs(min_isr=2)
    assert cfg["min.insync.replicas"] == "2" and cfg["retention.ms"] == str(7 * 86_400_000)
    assert cfg["unclean.leader.election.enable"] == "false"


def test_sequence_tracker_in_order_has_no_gaps():
    t2 = SequenceTracker(reorder_window=4)
    for n in range(1, 50):
        v = t2.observe("s", n)
        assert not v.lost and not v.duplicate
    assert t2.gaps_total == 0


def test_sequence_tracker_drops_duplicates():
    t = SequenceTracker()
    t.observe("s", 1)
    t.observe("s", 2)
    assert t.observe("s", 2).duplicate and t.observe("s", 1).duplicate
    assert t.duplicates_total == 2


def test_sequence_tracker_tolerates_reordering_within_window():
    t = SequenceTracker(reorder_window=4)
    for n in (1, 3, 4, 2, 5, 6):
        assert not t.observe("s", n).lost
    assert t.gaps_total == 0


def test_sequence_tracker_declares_loss_beyond_window_and_on_flush():
    t = SequenceTracker(reorder_window=3)
    for n in (1, 2, 4, 5, 6):
        assert not t.observe("s", n).lost  # 3 may still be in flight
    assert t.observe("s", 7).lost == [3]   # 3 is now 4 behind the newest arrival
    assert t.gaps_total == 1 and t.lost_total == 1
    t.observe("s", 10)
    assert t.flush("s") == [8, 9]
    assert t.lost_total == 3
    assert t.observe("other", 1).lost == []  # streams are independent


def test_producer_bytes_pass_through_hash_parity():
    """Raw bytes pass through untouched, preserving bit-for-bit verdict-hash parity."""
    from pulse.stream.kafka_client import _encode

    raw = b'{"driver_number":44,"lap":33,"verdict":"PIT_WINDOW_OPEN","time_utc":"2023-07-09T14:35:12Z"}'
    assert _encode(raw) == raw
    assert hashlib.sha256(_encode(raw)).hexdigest() == hashlib.sha256(raw).hexdigest()
    assert json.loads(_encode({"a": 1})) == {"a": 1}


def test_python_and_flink_route_every_event_type_alike():
    case = flink_route_case()
    for et, topic in NORM_ROUTES.items():
        assert norm_topic_for_event(et) == topic
        assert f"'{et}'" in case
    assert f"ELSE '{NORMALISED_TOPICS['race_events']}'" in case
    state_case = flink_state_case()
    for et, state in RACE_STATE_TRANSITIONS.items():
        assert f"'{et}'" in state_case and f"'{state}'" in state_case


def _env(eid: str, etype: str, t_s: float, dn: int | None = None) -> EventEnvelope:
    t = datetime(2023, 7, 9, 14, 0, tzinfo=UTC) + timedelta(seconds=t_s)
    return EventEnvelope.model_validate({
        "event_id": eid, "event_type": etype,
        "source": {"provider": "OPENF1", "adapter": "a", "source_record_id": eid, "capture_id": "c"},
        "run": {"run_id": "r1", "session_instance_id": "s", "mode": "REPLAY"},
        "session": {"season": 2023, "meeting_id": "m", "session_id": "s"},
        "time": {"event_time_utc": t.isoformat(), "session_elapsed_ms": int(t_s * 1000)},
        "subject": {"driver_number": dn}, "payload": {}, "quality": {"interpretation": "OBSERVED"},
    })


def test_normalizer_stamps_race_state_valid_at_event_time():
    n = StreamNormalizer()
    seq = [
        ("p0", "POSITION_UPDATE", 0.5, 1, "UNKNOWN"),     # before the start: no state known
        ("start", "SESSION_STARTED", 1.0, None, "GREEN"),
        ("l1", "LAP_COMPLETED", 5.0, 1, "GREEN"),
        ("vsc", "VSC_DEPLOYED", 10.0, None, "VSC"),
        ("l2", "LAP_COMPLETED", 10.0, 1, "VSC"),          # tie: the race-control change applies
        ("sc", "SAFETY_CAR_DEPLOYED", 20.0, None, "SC"),
        ("l3", "LAP_COMPLETED", 25.0, 4, "SC"),
        ("grn", "TRACK_STATUS_GREEN", 30.0, None, "GREEN"),
        ("l4", "LAP_COMPLETED", 31.0, 4, "GREEN"),
    ]
    for eid, et, t, dn, want in seq:
        env, topic = n.process(_env(eid, et, t, dn))
        assert env is not None and env.race_state == want, (eid, env.race_state if env else None)
        assert topic == norm_topic_for_event(et)
    # an event that arrives late is still stamped by its own event time
    late, _ = n.process(_env("late", "LAP_COMPLETED", 22.0, 16))
    assert late.race_state == "SC"


def test_sequence_tracker_processes_a_record_that_arrives_after_being_declared_lost():
    """A record declared lost (reordering beyond the window) that then arrives is LATE: processed, not
    dropped as a duplicate. A second copy of it is a duplicate."""
    t = SequenceTracker(reorder_window=3)
    for n in (1, 2, 4, 5, 6, 7):
        t.observe("s", n)
    assert t.lost_total == 1
    v = t.observe("s", 3)
    assert v.late and not v.duplicate
    assert t.late_total == 1 and t.lost_total == 0
    assert t.observe("s", 3).duplicate
