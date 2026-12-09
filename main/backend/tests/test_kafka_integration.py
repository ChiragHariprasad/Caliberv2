"""Phase 3 Kafka integration tests (migrated from the old T1-T10 suite to the runtime topics and D7 semantics).

Default (1-broker demo, `localhost:9092`):
- T1  key affinity: every `session:driver` key stays on one partition, in order.
- T7  a handler error goes to the DLQ with its coordinates, and consumption continues (CH-14).
- AMO at-most-once: offsets are committed before processing, so a crash loses that batch, never repeats it.
- GAP a lost record is reported as a gap; a repeated one is dropped (D7).

Resilience profile (3 brokers, `RESILIENCE_BOOTSTRAP`, `docker compose --profile resilience`):
- T2  one broker stopped during ingest: no failed deliveries (RF 3, min ISR 2).
- T3  two brokers stopped: produce fails rather than commit an under-replicated record.

Removed with the code they tested (see docs/REMEDIATION_LOG.md, Phase 3): T4 cooperative
rebalance and T9 static membership (CalibreConsumer deleted), T5 exactly-once transactions (D7),
T6 SQLite dedup sink (deleted; duplicates are now dropped by sequence number), T8 the
`calibre.guard.clock` topic (never used by the runtime), T10 DriverSlots hash parity (DriverSlots deleted).
"""
from __future__ import annotations

import asyncio
import json
import os
import socket
import subprocess
import time
from uuid import uuid4

import pytest
from confluent_kafka import Consumer, Producer, TopicPartition
from confluent_kafka.admin import AdminClient

from pulse.config import get_settings
from pulse.stream.kafka_io import AsyncProducer, build_topic_catalogue, ensure_topics
from pulse.topics import DLQ_TOPIC, NORMALISED_TOPICS, RAW_TOPICS

BOOTSTRAP = get_settings().kafka_bootstrap_servers
# Match Compose even when an isolated project coexists with stopped development containers.
BROKER_2 = f"{get_settings().container_prefix}kafka-2"
BROKER_3 = f"{get_settings().container_prefix}kafka-3"
RESILIENCE_BOOTSTRAP = os.environ.get("RESILIENCE_BOOTSTRAP", "localhost:19092,localhost:19093,localhost:19094")


def _reachable(bootstrap: str) -> int:
    n = 0
    for ep in bootstrap.split(","):
        h, p = ep.strip().rsplit(":", 1)
        try:
            with socket.create_connection((h, int(p)), timeout=0.3):
                n += 1
        except OSError:
            pass
    return n


needs_kafka = pytest.mark.skipif(not _reachable(BOOTSTRAP), reason=f"no Kafka broker at {BOOTSTRAP}")
needs_resilience = pytest.mark.skipif(_reachable(RESILIENCE_BOOTSTRAP) < 3,
                                      reason="3-broker resilience profile not running")


@pytest.fixture(scope="module")
def admin():
    a = AdminClient({"bootstrap.servers": BOOTSTRAP})
    ensure_topics(a, build_topic_catalogue())
    return a


def _consume_all(topic: str, group: str, timeout_s: float = 8.0) -> list:
    c = Consumer({"bootstrap.servers": BOOTSTRAP, "group.id": group, "auto.offset.reset": "earliest",
                  "enable.auto.commit": False})
    c.subscribe([topic])
    out, deadline = [], time.time() + timeout_s
    while time.time() < deadline:
        m = c.poll(0.3)
        if m is not None and not m.error():
            out.append(m)
            deadline = max(deadline, time.time() + 1.0)
    c.close()
    return out


# ------------------------------------------------------------------ T1
@needs_kafka
def test_t1_key_affinity_and_per_key_order(admin):
    topic = NORMALISED_TOPICS["driver_laps"]  # a driver-keyed topic with 3 partitions (the raw topic has 1, on purpose)
    tag = uuid4().hex[:8]
    prod = AsyncProducer(BOOTSTRAP)
    drivers = [1, 4, 10, 11, 14, 16, 18, 22, 23, 24, 27, 31, 44, 55, 63, 77, 81, 2, 20, 3]
    for i in range(10):
        for d in drivers:
            prod.produce(topic, json.dumps({"tag": tag, "d": d, "i": i}).encode(), key=f"sess-{tag}:{d}".encode())
    assert prod.flush(15.0) == 0 and prod.stats.failed == 0
    msgs = [m for m in _consume_all(topic, f"t1-{tag}") if json.loads(m.value()).get("tag") == tag]
    assert len(msgs) == 10 * len(drivers)
    parts: dict[int, set[int]] = {}
    order: dict[int, list[int]] = {}
    for m in msgs:
        v = json.loads(m.value())
        parts.setdefault(v["d"], set()).add(m.partition())
        order.setdefault(v["d"], []).append(v["i"])
    assert all(len(p) == 1 for p in parts.values()), parts
    assert all(seq == sorted(seq) for seq in order.values())
    assert len({next(iter(p)) for p in parts.values()}) > 1, "all keys on one partition: partitioner not keyed"


# ------------------------------------------------------------------ T7 / AMO / GAP via the runtime consumer
class _FakeBus:
    def local_only(self):
        class _Ctx:
            async def __aenter__(self):
                return None

            async def __aexit__(self, *a):
                return False

        return _Ctx()


def _envelope(run: str, seq: int, dn: int = 44, etype: str = "LAP_COMPLETED") -> bytes:
    return json.dumps({
        "event_id": f"e-{run}-{seq}", "event_type": etype,
        "source": {"provider": "OPENF1", "adapter": "a", "source_record_id": str(seq), "capture_id": "c"},
        "run": {"run_id": run, "session_instance_id": f"sess-{run}", "mode": "REPLAY"},
        "session": {"season": 2023, "meeting_id": "m", "session_id": f"sess-{run}"},
        "time": {"event_time_utc": "2023-07-09T14:00:00+00:00", "session_elapsed_ms": seq * 1000},
        "subject": {"driver_number": dn}, "payload": {"lap": seq}, "quality": {"interpretation": "OBSERVED"},
        "stream_seq": seq,
    }).encode()


async def _run_consumer(run: str, topic: str, route, stop_after_s: float = 6.0, group: str | None = None):
    from pulse.stream.consumer import NormalisedStreamConsumer
    from pulse.stream.kafka_client import KafkaBroker

    broker = KafkaBroker(BOOTSTRAP)
    await broker.start()
    gaps: list[list[int]] = []

    async def on_gap(env, lost, lap):
        gaps.append(lost)

    cons = NormalisedStreamConsumer(
        broker, [topic], route, group_id=group or f"it-{run}",
        current_session=lambda: f"sess-{run}", is_run_retired=lambda r: False, is_paused=lambda: False,
        on_gap=on_gap, on_new_run=lambda *a: None, local_only=_FakeBus().local_only, reorder_window=2,
        rebuild_on_start=False,  # these tests check live delivery; the startup rebuild is tested in test_restart_rebuild
    )
    task = asyncio.create_task(cons.run())
    await asyncio.sleep(stop_after_s)
    task.cancel()
    try:
        await task
    except BaseException:  # cancelled, or the simulated crash in the at-most-once test
        pass
    await broker.stop()
    return cons, gaps


@needs_kafka
def test_t7_handler_error_goes_to_dlq_with_coordinates_and_consumption_continues(admin):
    run = uuid4().hex[:8]
    topic = NORMALISED_TOPICS["driver_laps"]
    p = Producer({"bootstrap.servers": BOOTSTRAP})
    p.produce(topic, b"MALFORMED, NOT JSON", key=f"sess-{run}:44")  # must not kill the consumer
    for seq in (1, 2, 3):
        p.produce(topic, _envelope(run, seq), key=f"sess-{run}:44")
    p.flush(10)
    handled: list[int] = []

    async def route(t, k, env):
        if env.stream_seq == 2:
            raise ValueError("poison for test")
        handled.append(env.stream_seq)

    cons, _ = asyncio.run(_run_consumer(run, topic, route))
    assert handled == [1, 3]
    dlq = [m for m in _consume_all(DLQ_TOPIC, f"dlq-{run}") if m.key() == f"sess-{run}:44".encode()]
    assert len(dlq) == 2
    assert dlq[0].value() == b"MALFORMED, NOT JSON"
    hdrs = {k: v.decode() for k, v in dlq[1].headers()}
    assert hdrs["dlq.source.topic"] == topic and hdrs["dlq.error.type"] == "ValueError"
    assert int(hdrs["dlq.source.offset"]) >= 0


@needs_kafka
def test_amo_commit_happens_before_processing(admin):
    """A crash in the middle of a batch must not cause that batch to be processed again."""
    run = uuid4().hex[:8]
    topic = NORMALISED_TOPICS["driver_laps"]
    group = f"amo-{run}"
    p = Producer({"bootstrap.servers": BOOTSTRAP})
    for seq in range(1, 6):
        p.produce(topic, _envelope(run, seq), key=f"sess-{run}:44")
    p.flush(10)
    seen: list[int] = []

    class _Crash(BaseException):
        """Not an Exception: bypasses the handler-error policy and kills the task, like a process crash."""

    async def crashing_route(t, k, env):
        seen.append(env.stream_seq)
        if env.stream_seq == 3:
            raise _Crash

    asyncio.run(_run_consumer(run, topic, crashing_route, stop_after_s=6.0, group=group))
    # committed offsets cover the whole fetched batch, even though processing stopped at seq 3
    c = Consumer({"bootstrap.servers": BOOTSTRAP, "group.id": group})
    parts = [TopicPartition(topic, pid) for pid in c.list_topics(topic, timeout=5).topics[topic].partitions]
    committed = c.committed(parts, timeout=10)
    c.close()
    assert seen[:3] == [1, 2, 3]
    hi = 0
    for tp in committed:
        lo_, hi_ = Consumer({"bootstrap.servers": BOOTSTRAP, "group.id": group}).get_watermark_offsets(tp, timeout=5)
        if tp.offset == hi_ and hi_ > 0:
            hi += 1
    assert hi >= 1, f"no partition committed to its end: {committed}"


@needs_kafka
def test_gap_is_reported_and_duplicate_dropped(admin):
    run = uuid4().hex[:8]
    topic = NORMALISED_TOPICS["driver_laps"]
    p = Producer({"bootstrap.servers": BOOTSTRAP})
    for seq in (1, 2, 2, 4, 5, 6, 7, 8):  # 3 lost, 2 repeated
        p.produce(topic, _envelope(run, seq), key=f"sess-{run}:44")
    p.flush(10)
    handled: list[int] = []

    async def route(t, k, env):
        handled.append(env.stream_seq)

    cons, gaps = asyncio.run(_run_consumer(run, topic, route))
    assert handled == [1, 2, 4, 5, 6, 7, 8]
    assert gaps == [[3]]
    assert cons.tracker.duplicates_total == 1


# ------------------------------------------------------------------ T2 / T3 (resilience profile)
@needs_resilience
def test_t2_single_broker_failure_no_failed_deliveries():
    a = AdminClient({"bootstrap.servers": RESILIENCE_BOOTSTRAP})
    ensure_topics(a, build_topic_catalogue())
    topic = RAW_TOPICS["timing_positions"]
    prod = AsyncProducer(RESILIENCE_BOOTSTRAP)
    try:
        for i in range(50):
            prod.produce(topic, json.dumps({"i": i}).encode(), key=f"t2:{i % 10}".encode())
        prod.flush(10)
        subprocess.run(["docker", "stop", BROKER_2], check=True, timeout=30)
        time.sleep(2.0)
        for i in range(50, 100):
            prod.produce(topic, json.dumps({"i": i}).encode(), key=f"t2:{i % 10}".encode())
        prod.flush(20)
    finally:
        subprocess.run(["docker", "start", BROKER_2], check=True, timeout=30)
        time.sleep(5.0)
    assert prod.stats.failed == 0 and prod.stats.delivered == 100


@needs_resilience
def test_t3_two_broker_failure_refuses_unreplicated_writes():
    a = AdminClient({"bootstrap.servers": RESILIENCE_BOOTSTRAP})
    ensure_topics(a, build_topic_catalogue())
    topic = RAW_TOPICS["timing_positions"]
    prod = AsyncProducer(RESILIENCE_BOOTSTRAP, extra={"message.timeout.ms": 4000, "request.timeout.ms": 2000})
    try:
        subprocess.run(["docker", "stop", BROKER_2, BROKER_3], check=True, timeout=30)
        time.sleep(2.0)
        for i in range(3):
            prod.produce(topic, json.dumps({"t3": i}).encode(), key=f"t3:{i}".encode())
        prod.flush(8)
        assert prod.stats.delivered == 0 and prod.stats.failed == 3
    finally:
        subprocess.run(["docker", "start", BROKER_2, BROKER_3], check=True, timeout=30)
        deadline = time.time() + 45
        while time.time() < deadline and len(a.list_topics(timeout=3).brokers) < 3:
            time.sleep(1.0)
