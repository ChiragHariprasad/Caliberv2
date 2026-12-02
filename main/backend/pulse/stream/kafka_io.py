"""Kafka IO for PULSE: topic catalogue, asynchronous producer, sequence numbers and gap detection.

Delivery guarantee (decision D7): AT-MOST-ONCE, with losses detected and never silent.
- The producer is idempotent (`enable.idempotence`), so the client's own retries never duplicate
  a record. Producing is asynchronous with a bounded in-flight window: callers never wait for a
  broker acknowledgement; a failed delivery is counted and logged.
- Consumers commit offsets *before* processing a batch, so a crash can lose that batch but never
  process it twice.
- Every produced event carries a per-(session, driver) sequence number (`EventEnvelope.stream_seq`).
  Consumers run `SequenceTracker`: a missing number becomes a MISSING_DATA atom for SIA and the
  `gaps_total` metric; a repeated number (e.g. a Flink restart replaying from a checkpoint) is dropped.
There are no Kafka transactions and no exactly-once processing anywhere in the runtime.
"""
from __future__ import annotations

import logging
import threading
import time
from collections import deque
from dataclasses import dataclass, field
from typing import Any

from confluent_kafka import KafkaError, KafkaException, Producer
from confluent_kafka.admin import AdminClient, NewTopic

from pulse.topics import ALL_TOPICS, DRIVER_KEYED_TOPICS

logger = logging.getLogger("pulse.kafka.io")

DAY_MS = 86_400_000

# Partitions for driver-keyed topics. Measured load (see docs/REMEDIATION_LOG.md, P3 "partition
# count") is far below one partition's capacity, so the count is about parallelism, not throughput:
# 3 lets up to three consumers share a driver-keyed topic and puts one leader on each broker of
# the 3-broker resilience cluster. Per-driver order holds because the key is `session:driver`.
DRIVER_PARTITIONS = 3


@dataclass(frozen=True)
class TopicSpec:
    name: str
    partitions: int
    retention_ms: int | None = 7 * DAY_MS
    cleanup_policy: str = "delete"

    def configs(self, min_isr: int) -> dict[str, str]:
        c = {
            "cleanup.policy": self.cleanup_policy,
            "min.insync.replicas": str(min_isr),
            "unclean.leader.election.enable": "false",
        }
        if self.retention_ms is not None and self.cleanup_policy == "delete":
            c["retention.ms"] = str(self.retention_ms)
        return c


def build_topic_catalogue(driver_partitions: int = DRIVER_PARTITIONS) -> list[TopicSpec]:
    """Every topic in `pulse.topics.ALL_TOPICS`, and nothing else."""
    return [TopicSpec(t, driver_partitions if t in DRIVER_KEYED_TOPICS else 1) for t in ALL_TOPICS]


def replication_for(n_brokers: int) -> tuple[int, int]:
    """(replication factor, min in-sync replicas) for a cluster of `n_brokers`: RF 3 / ISR 2 at 3+."""
    rf = max(1, min(3, n_brokers))
    return rf, (2 if rf >= 3 else 1)


def ensure_topics(admin: AdminClient, specs: list[TopicSpec], timeout_s: float = 15.0) -> list[str]:
    """Create missing topics (never alters existing ones). Returns the names created; raises on failure."""
    md = admin.list_topics(timeout=timeout_s)
    rf, min_isr = replication_for(len(md.brokers))
    missing = [s for s in specs if s.name not in md.topics]
    if not missing:
        return []
    futs = admin.create_topics(
        [NewTopic(s.name, num_partitions=s.partitions, replication_factor=rf, config=s.configs(min_isr)) for s in missing],
        operation_timeout=30,
    )
    created = []
    for name, fut in futs.items():
        try:
            fut.result()
            created.append(name)
        except KafkaException as e:
            if e.args[0].code() != KafkaError.TOPIC_ALREADY_EXISTS:
                raise
    logger.info("Created %d Kafka topics (RF=%d, min ISR=%d): %s", len(created), rf, min_isr, created)
    return created


def verify_topics(admin: AdminClient, specs: list[TopicSpec], timeout_s: float = 15.0) -> list[str]:
    """Problems between the live cluster and the catalogue (empty list = clean)."""
    md = admin.list_topics(timeout=timeout_s)
    rf, min_isr = replication_for(len(md.brokers))
    problems = []
    for s in specs:
        t = md.topics.get(s.name)
        if t is None or t.error is not None:
            problems.append(f"{s.name}: MISSING")
            continue
        if len(t.partitions) != s.partitions:
            problems.append(f"{s.name}: partitions {len(t.partitions)} != {s.partitions}")
        for pid, p in t.partitions.items():
            if p.leader < 0:
                problems.append(f"{s.name}[{pid}]: OFFLINE")
            if len(p.replicas) < rf:
                problems.append(f"{s.name}[{pid}]: RF {len(p.replicas)} < {rf}")
            if len(p.isrs) < min_isr:
                problems.append(f"{s.name}[{pid}]: ISR {len(p.isrs)} < {min_isr}")
    return problems


def latest_record_timestamp_ms(bootstrap_servers: str, topics: list[str], timeout_s: float = 5.0) -> int:
    """Newest record timestamp (ms) across `topics`, 0 if empty.

    Replays run ahead of the wall clock (speed > 1, seeks), so a new run's event clock must start
    after the newest record already in Kafka or the Flink watermark would treat it as late.
    """
    from confluent_kafka import Consumer, TopicPartition

    c = Consumer({"bootstrap.servers": bootstrap_servers, "group.id": "pulse-clock-probe", "enable.auto.commit": False})
    newest = 0
    try:
        md = c.list_topics(timeout=timeout_s)
        tps = []
        for t in topics:
            meta = md.topics.get(t)
            for pid in (meta.partitions if meta is not None and meta.error is None else {}):
                for attempt in range(5):
                    try:
                        lo, hi = c.get_watermark_offsets(TopicPartition(t, pid), timeout=timeout_s)
                        break
                    except KafkaException:  # e.g. NOT_LEADER right after the topic was created
                        time.sleep(0.5)
                else:
                    continue  # still no leader: a just-created partition, which holds no records
                if hi > lo:
                    tps.append(TopicPartition(t, pid, hi - 1))
        if tps:
            c.assign(tps)
            pending = {(tp.topic, tp.partition) for tp in tps}
            deadline = time.time() + timeout_s
            while pending and time.time() < deadline:
                m = c.poll(0.2)
                if m is None or m.error():
                    continue
                pending.discard((m.topic(), m.partition()))
                newest = max(newest, m.timestamp()[1])
    finally:
        c.close()
    return newest


def require_topics(admin: AdminClient, specs: list[TopicSpec]) -> None:
    """Startup gate: fail if any catalogue topic is missing after `ensure_topics`."""
    missing = [p for p in verify_topics(admin, specs) if p.endswith(": MISSING")]
    if missing:
        raise RuntimeError(f"Required Kafka topics missing: {missing}")


# ==============================================================================
# Producer
# ==============================================================================

@dataclass
class ProducerStats:
    enqueued: int = 0
    delivered: int = 0
    failed: int = 0
    latency_ms: deque = field(default_factory=lambda: deque(maxlen=10_000))  # enqueue -> broker ack


class AsyncProducer:
    """Idempotent librdkafka producer; `produce()` never waits for a broker acknowledgement.

    At most `max_in_flight` records may be unacknowledged; beyond that `produce()` blocks while
    polling (bounded backpressure, not unbounded memory). Keys are placed by murmur2, the same
    partitioner Flink's Kafka sink (Java client) uses, so a key lands on the same partition from
    either producer (CH-11/K4).
    """

    def __init__(self, bootstrap_servers: str, *, max_in_flight: int = 10_000, linger_ms: int = 5,
                 compression_type: str = "gzip", extra: dict[str, Any] | None = None) -> None:
        conf: dict[str, Any] = {
            "bootstrap.servers": bootstrap_servers,
            "enable.idempotence": True,
            "acks": "all",
            "linger.ms": linger_ms,
            "compression.type": compression_type,
            "partitioner": "murmur2_random",
            "message.timeout.ms": 30_000,
        }
        conf.update(extra or {})
        self._p = Producer(conf)
        self.max_in_flight = max_in_flight
        self.stats = ProducerStats()
        self._lock = threading.Lock()
        self._in_flight = 0

    @property
    def in_flight(self) -> int:
        return self._in_flight

    def _on_delivery(self, err: KafkaError | None, msg: Any, t0: float) -> None:
        with self._lock:
            self._in_flight -= 1
        if err is not None:
            self.stats.failed += 1
            logger.error("Kafka delivery failed (%s[%s]): %s", msg.topic(), msg.partition(), err)
        else:
            self.stats.delivered += 1
            self.stats.latency_ms.append((time.perf_counter() - t0) * 1000.0)

    def produce(self, topic: str, value: bytes, key: bytes | None = None,
                headers: list[tuple[str, bytes]] | None = None, timestamp_ms: int | None = None,
                partition: int = -1) -> None:
        while self._in_flight >= self.max_in_flight:
            self._p.poll(0.05)
        t0 = time.perf_counter()
        while True:
            try:
                self._p.produce(topic, value=value, key=key, headers=headers, timestamp=timestamp_ms or 0,
                                partition=partition,
                                on_delivery=lambda err, msg, t0=t0: self._on_delivery(err, msg, t0))
                break
            except BufferError:
                self._p.poll(0.05)
        with self._lock:
            self._in_flight += 1
        self.stats.enqueued += 1
        self._p.poll(0)

    def poll(self, timeout_s: float = 0.0) -> int:
        return self._p.poll(timeout_s)

    def partition_count(self, topic: str) -> int:
        md = self._p.list_topics(topic, timeout=5)
        t = md.topics.get(topic)
        return len(t.partitions) if t is not None and t.error is None else 0

    def flush(self, timeout_s: float = 30.0) -> int:
        """Returns the number of records still undelivered after `timeout_s`."""
        return self._p.flush(timeout_s)


# ==============================================================================
# Per-driver sequence numbers and gap detection (D7)
# ==============================================================================

class SequenceStamper:
    """Next sequence number per stream key (`session:driver` or `session`), starting at 1."""

    def __init__(self) -> None:
        self._next: dict[str, int] = {}
        self._lock = threading.Lock()

    def next(self, stream: str) -> int:
        with self._lock:
            n = self._next.get(stream, 0) + 1
            self._next[stream] = n
            return n

    def reset(self) -> None:
        with self._lock:
            self._next.clear()


@dataclass
class SeqVerdict:
    duplicate: bool = False
    late: bool = False   # arrived after it had been declared lost: processed, not dropped
    lost: list[int] = field(default_factory=list)  # sequence numbers now declared lost


class SequenceTracker:
    """Detects lost, late and repeated records per stream from their sequence numbers.

    A stream is (run, key, canonical topic): the producer numbers each one separately, and Kafka
    keeps a partition's order, so records of a stream arrive in order except for events sharing
    a timestamp (re-ordered among themselves by Flink's event-time stage). A missing number is
    therefore declared lost only once a number more than `reorder_window` past it has arrived.
    A number seen before is a duplicate and dropped; a number that arrives after it was declared
    lost is LATE: it is processed (counting it lost was the mistake) and counted.
    """

    LOST_MEMORY = 1024  # declared-lost numbers remembered per stream, to recognise late arrivals

    def __init__(self, reorder_window: int = 64) -> None:
        self.reorder_window = reorder_window
        self._head: dict[str, int] = {}          # every seq <= head has arrived or been declared lost
        self._ahead: dict[str, set[int]] = {}    # arrived, above head
        self._lost: dict[str, deque[int]] = {}   # recently declared lost
        self.gaps_total = 0
        self.lost_total = 0
        self.late_total = 0
        self.duplicates_total = 0

    def observe(self, stream: str, seq: int) -> SeqVerdict:
        head = self._head.get(stream, 0)
        ahead = self._ahead.setdefault(stream, set())
        if seq <= head:
            lost = self._lost.get(stream)
            if lost is not None and seq in lost:
                lost.remove(seq)
                self.late_total += 1
                self.lost_total -= 1
                return SeqVerdict(late=True)
            self.duplicates_total += 1
            return SeqVerdict(duplicate=True)
        if seq in ahead:
            self.duplicates_total += 1
            return SeqVerdict(duplicate=True)
        ahead.add(seq)
        lost: list[int] = []
        while head + 1 in ahead:  # advance over contiguous arrivals
            head += 1
            ahead.discard(head)
        newest = max(ahead) if ahead else head
        while ahead and head + 1 < newest - self.reorder_window:  # too far behind the newest: lost
            head += 1
            if head in ahead:
                ahead.discard(head)
            else:
                lost.append(head)
            while head + 1 in ahead:
                head += 1
                ahead.discard(head)
        self._head[stream] = head
        if lost:
            self.gaps_total += 1
            self.lost_total += len(lost)
            self._lost.setdefault(stream, deque(maxlen=self.LOST_MEMORY)).extend(lost)
        return SeqVerdict(lost=lost)

    def flush(self, stream: str) -> list[int]:
        """End of stream: every number between the head and the newest arrival that never came is lost."""
        ahead = self._ahead.get(stream) or set()
        if not ahead:
            return []
        head = self._head.get(stream, 0)
        lost = [n for n in range(head + 1, max(ahead)) if n not in ahead]
        self._head[stream] = max(ahead)
        ahead.clear()
        if lost:
            self.gaps_total += 1
            self.lost_total += len(lost)
        return lost

    def reset(self) -> None:
        self._head.clear()
        self._ahead.clear()
        self._lost.clear()
