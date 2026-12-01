"""Phase 3 (P-11, K5): the Flink job and the Python fallback normalizer route, key and stamp identically.

The same raw events go through both paths:
- Python: `StreamNormalizer.process` in event-time order (race control first at equal times);
- Flink: produced to the raw topics, normalised by the running `pulse-canonical-normalizer-v4` job.
For every event: canonical topic, Kafka key and race-state stamp must match.

Known, documented difference: the Python fallback stamps on arrival, Flink waits for the watermark.
They agree whenever a race-control event is not delivered after driver events with later event times,
which holds for replay (captures are sorted). Duplicates are removed by both (Python by event_id;
Flink's repeats keep their stream_seq and the consumer drops them).
"""
from __future__ import annotations

import asyncio
import socket
import time
from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest

from pulse.config import get_settings
from pulse.contracts import EventEnvelope
from pulse.routing import event_key, raw_topic_for_event
from pulse.stream.normalizer import StreamNormalizer
from pulse.topics import NORMALISED_TOPICS, RAW_TOPIC

BOOTSTRAP = get_settings().kafka_bootstrap_servers


def _up() -> bool:
    try:
        h, p = BOOTSTRAP.split(",")[0].rsplit(":", 1)
        with socket.create_connection((h, int(p)), timeout=0.3):
            pass
        from pulse.stream.flink.client import FlinkClient

        return FlinkClient().is_cluster_online()
    except OSError:
        return False


pytestmark = pytest.mark.skipif(not _up(), reason="Kafka and Flink must both be running")

# (seconds into the race, event type, driver or None, segment or None)
SCRIPT = [
    (0.0, "SESSION_STARTED", None, None),
    (0.5, "POSITION_UPDATE", 1, None),
    (2.0, "LAP_COMPLETED", 1, None),
    (2.0, "LAP_COMPLETED", 44, None),
    (3.0, "WEATHER_OBSERVATION", None, None),
    (10.0, "VSC_DEPLOYED", None, None),
    (10.0, "LAP_COMPLETED", 16, None),          # tie with the VSC: stamped VSC in both
    (11.0, "PIT_ENTRY", 16, None),
    (12.0, "TRACK_STATUS_UPDATE", None, "s2"),
    (15.0, "DRIVER_TELEMETRY", 44, None),
    (20.0, "SAFETY_CAR_DEPLOYED", None, None),
    (21.0, "TYRE_FITTED", 16, None),
    (22.0, "DRIVER_RETIRED", 31, None),
    (25.0, "SAFETY_CAR_ENDING", None, None),
    (30.0, "TRACK_STATUS_GREEN", None, None),
    (31.0, "LAP_COMPLETED", 1, None),
    (33.0, "STEWARD_DECISION", None, None),
]


def _env(run: str, sess: str, i: int, t_s: float, et: str, dn: int | None, seg: str | None, base_ms: int) -> EventEnvelope:
    t = datetime(2023, 7, 9, 14, 0, tzinfo=UTC) + timedelta(seconds=t_s)
    return EventEnvelope.model_validate({
        "event_id": f"par-{run}-{i}", "event_type": et,
        "source": {"provider": "OPENF1", "adapter": "parity", "source_record_id": str(i), "capture_id": "parity"},
        "run": {"run_id": run, "session_instance_id": sess, "mode": "REPLAY"},
        "session": {"season": 2023, "meeting_id": "m", "session_id": sess},
        "time": {"event_time_utc": t.isoformat(), "session_elapsed_ms": int(t_s * 1000),
                 "replay_clock_ms": base_ms + int(t_s * 1000)},
        "subject": {"driver_number": dn, "segment_id": seg}, "payload": {"lap": 1},
        "quality": {"interpretation": "OBSERVED"}, "stream_seq": i + 1,
    })


def test_flink_and_python_normalizers_agree() -> None:
    from confluent_kafka import Consumer, TopicPartition

    from pulse.stream.flink.manager import get_flink_manager
    from pulse.stream.kafka_client import KafkaBroker
    from pulse.stream.kafka_io import latest_record_timestamp_ms

    from confluent_kafka.admin import AdminClient

    from pulse.stream.kafka_io import build_topic_catalogue, ensure_topics

    ensure_topics(AdminClient({"bootstrap.servers": BOOTSTRAP}), build_topic_catalogue())  # as the app does first
    get_flink_manager().ensure_normalizer_job_running()
    run, sess = f"par-{uuid4().hex[:8]}", f"parity-{uuid4().hex[:6]}"
    base = max(int(time.time() * 1000), latest_record_timestamp_ms(BOOTSTRAP, [RAW_TOPIC])) + 10_000
    envs = [_env(run, sess, i, t, et, dn, seg, base) for i, (t, et, dn, seg) in enumerate(SCRIPT)]

    # Python path
    norm = StreamNormalizer()
    py = {}
    for e in envs:
        out, topic = norm.process(e)
        py[e.event_id] = (topic, event_key(sess, e.subject.driver_number, e.subject.segment_id), out.race_state)

    # Flink path: snapshot the canonical topics' ends, then produce the raw events
    probe = Consumer({"bootstrap.servers": BOOTSTRAP, "group.id": f"parity-{run}", "enable.auto.commit": False})
    md = probe.list_topics(timeout=10)
    start = []
    for topic in NORMALISED_TOPICS.values():
        for pid in md.topics[topic].partitions:
            start.append(TopicPartition(topic, pid, probe.get_watermark_offsets(TopicPartition(topic, pid), timeout=5)[1]))
    probe.assign(start)

    async def produce() -> None:
        broker = KafkaBroker(BOOTSTRAP)
        await broker.start()
        for e in envs:
            await broker.publish(raw_topic_for_event(e.event_type), event_key(sess, e.subject.driver_number, e.subject.segment_id), e)
        # advance the watermark past the script on every raw partition (keys for 30 drivers cover all three)
        for j, (et, dn) in enumerate([("POSITION_UPDATE", d) for d in range(1, 31)] + [("RACE_CONTROL_NOTICE", None)]):
            tail = _env(run, sess, 1000 + j, 120.0, et, dn, None, base)
            await broker.publish(raw_topic_for_event(et), event_key(sess, dn), tail)
        await broker.stop()

    asyncio.run(produce())

    flink: dict[str, tuple[str, str, str]] = {}
    deadline = time.time() + 60
    want = {e.event_id for e in envs}
    import json

    while time.time() < deadline and not want <= set(flink):
        for m in probe.consume(num_messages=500, timeout=0.5):
            if m.error() or m.value() is None:
                continue
            v = json.loads(m.value())
            if v.get("event_id") in want:
                hdr = dict(m.headers() or []).get("race_state", b"").decode()
                flink[v["event_id"]] = (m.topic(), m.key().decode(), hdr)
    probe.close()

    missing = sorted(want - set(flink))
    assert not missing, f"Flink did not emit {missing}"
    diffs = {
        f"{SCRIPT[int(eid.rsplit('-', 1)[1])][:2]}": {"python": py[eid], "flink": flink[eid]}
        for eid in want if py[eid] != flink[eid]
    }
    assert not diffs, "\n".join(f"{k}: {v}" for k, v in sorted(diffs.items()))
    # and the stamps are the expected ones, not just equal
    stamps = [py[e.event_id][2] for e in envs]
    assert stamps[1] == "GREEN" and stamps[6] == "VSC" and stamps[11] == "SC" and stamps[15] == "GREEN"
