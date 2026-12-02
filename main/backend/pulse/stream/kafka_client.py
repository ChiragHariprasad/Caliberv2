"""Async Kafka transport for the PULSE runtime (at-most-once with gap detection; see kafka_io)."""

from __future__ import annotations

import asyncio
import json
import logging
import threading
import time
from datetime import datetime
from typing import Any

from aiokafka import AIOKafkaConsumer
from confluent_kafka.admin import AdminClient
from pydantic import BaseModel

from pulse.config import get_settings
from pulse.stream.kafka_io import (
    AsyncProducer,
    build_topic_catalogue,
    ensure_topics,
    latest_record_timestamp_ms,
    replication_for,
    require_topics,
)
from pulse.topics import DLQ_TOPIC, RAW_TOPIC

logger = logging.getLogger("pulse.kafka")


def json_serializer(obj: Any) -> str:
    if isinstance(obj, datetime):
        return obj.isoformat()
    if isinstance(obj, BaseModel):
        return obj.model_dump_json()
    raise TypeError(f"Type {type(obj)} not serializable")


def _encode(value: Any) -> bytes:
    if isinstance(value, (bytes, bytearray)):
        return bytes(value)
    if isinstance(value, BaseModel):
        return value.model_dump_json().encode("utf-8")
    if isinstance(value, dict):
        return json.dumps(value, default=json_serializer).encode("utf-8")
    return json.dumps({"data": value}, default=json_serializer).encode("utf-8")


def _safe_json(v: bytes | None) -> Any:
    """JSON-decode a record value; a malformed one is returned as raw bytes so the handler's
    error policy (DLQ) sees it, instead of the deserializer killing the consumer task."""
    if v is None:
        return None
    try:
        return json.loads(v.decode("utf-8"))
    except (UnicodeDecodeError, ValueError):
        return v


class KafkaBroker:
    """Kafka transport: creates and requires the topic catalogue, produces without waiting for acks.

    - Topics: every topic in `pulse.topics`, created on start; start fails if one is missing (CH-04).
    - Producer: idempotent, asynchronous, bounded in-flight window (CH-12/K3); the key alone
      (`session:driver`) decides the partition via murmur2, as in Flink's sink (CH-11/K4).
    - Consumers: plain group consumers (no transactions); offsets are committed by the caller
      before processing (at-most-once, D7).
    """

    def __init__(self, bootstrap_servers: str | None = None) -> None:
        settings = get_settings()
        self.bootstrap_servers = bootstrap_servers or settings.kafka_bootstrap_servers
        self.driver_partitions = settings.driver_partitions
        self._producer: AsyncProducer | None = None
        self._admin: AdminClient | None = None
        self._is_connected = False
        self._consumers: list[AIOKafkaConsumer] = []
        self._poll_stop: threading.Event | None = None
        self._poll_thread: threading.Thread | None = None
        self.n_brokers = 0
        self.dlq_count = 0
        self.clock_floor_ms = 0  # newest raw-record timestamp at start; new replay runs start after it
        self._raw_since_heartbeat = False
        self._last_raw_wall = 0.0
        self._min_next_ts = 0
        self._heartbeat_task: asyncio.Task | None = None
        self.heartbeats_sent = 0

    @property
    def is_connected(self) -> bool:
        return self._is_connected

    @property
    def producer(self) -> AsyncProducer | None:
        return self._producer

    def _start_poller(self) -> None:
        stop_ev = threading.Event()
        self._poll_stop = stop_ev

        def _poll_loop() -> None:  # serves delivery callbacks while the event loop is busy
            while not stop_ev.is_set():
                prod = self._producer
                if prod is None:
                    stop_ev.wait(0.05)
                    continue
                try:
                    prod.poll(0.05)
                except Exception as e:  # a poll error must not kill the poller; it is logged
                    logger.warning("Kafka producer poll failed: %s", e)

        self._poll_thread = threading.Thread(target=_poll_loop, name="pulse-kafka-poller", daemon=True)
        self._poll_thread.start()

    def _stop_poller(self) -> None:
        if self._poll_stop is not None:
            self._poll_stop.set()
        if self._poll_thread is not None and self._poll_thread.is_alive():
            self._poll_thread.join(timeout=2.0)
        self._poll_stop = self._poll_thread = None

    async def start(self) -> None:
        logger.info("Connecting to Kafka at %s ...", self.bootstrap_servers)
        self._admin = AdminClient({"bootstrap.servers": self.bootstrap_servers})
        md = await asyncio.to_thread(self._admin.list_topics, None, 10)
        if not md.brokers:
            raise RuntimeError(f"No Kafka brokers returned from {self.bootstrap_servers}")
        self.n_brokers = len(md.brokers)
        await self.ensure_topics()
        self.clock_floor_ms = await asyncio.to_thread(
            latest_record_timestamp_ms, self.bootstrap_servers, [RAW_TOPIC])
        self._producer = AsyncProducer(self.bootstrap_servers)
        self._start_poller()
        self._heartbeat_task = asyncio.create_task(self._heartbeat_loop())
        self._is_connected = True
        rf, isr = replication_for(self.n_brokers)
        logger.info("Kafka connected: %d broker(s), RF=%d, min ISR=%d, driver partitions=%d.",
                    self.n_brokers, rf, isr, self.driver_partitions)

    async def ensure_topics(self) -> None:
        """Create the catalogue's missing topics, then fail if any is still missing (CH-04/K11)."""
        if self._admin is None:  # `not admin` is always True: AdminClient defines __len__
            raise RuntimeError("Kafka admin client not initialised; call start()")
        catalogue = build_topic_catalogue(self.driver_partitions)
        # Creation takes a moment to show in metadata, and a just-deleted topic still "exists" until
        # its deletion completes; retry for a bounded time, then fail startup if anything is missing.
        deadline = asyncio.get_running_loop().time() + 30.0
        while True:
            await asyncio.to_thread(ensure_topics, self._admin, catalogue)
            try:
                await asyncio.to_thread(require_topics, self._admin, catalogue)
                return
            except RuntimeError:
                if asyncio.get_running_loop().time() > deadline:
                    raise
                await asyncio.sleep(1.0)

    async def publish(self, topic: str, key: str, value: Any, headers: dict[str, Any] | None = None) -> None:
        """Enqueue one record; returns without waiting for the broker (delivery failures are counted)."""
        if not self._producer or not self._is_connected:
            raise RuntimeError("Kafka producer is not running")
        hdrs = [("content-type", b"application/json")]
        for hk, hv in (headers or {}).items():
            if hv is not None:
                hdrs.append((hk, hv if isinstance(hv, bytes) else str(hv).encode("utf-8")))
        key_b = key.encode("utf-8") if isinstance(key, str) else key
        # Record timestamp (CreateTime) = the event's run-clock time: Flink's event-time watermarks use it.
        if topic != RAW_TOPIC:
            # Only the raw topic feeds Flink's event-time stage; other records keep the producer's
            # default timestamp and never move the event clock (they used to push it ahead of the
            # next raw event, which made heartbeats overtake real events: 1,904 dropped as late).
            self._producer.produce(topic, _encode(value), key=key_b, headers=hdrs)
            return
        clock = getattr(getattr(value, "time", None), "replay_clock_ms", None)
        if clock is None:
            # No event clock (a caller outside the replay/live path): never stamp a raw record behind
            # the newest one already sent, or Flink's event-time stage would drop it as late.
            clock = max(int(time.time() * 1000), self.clock_floor_ms + 1)
        # Never below a flush heartbeat already sent (only a tie straddling a pause moves, by 1 ms).
        clock = max(clock, self._min_next_ts)
        self.clock_floor_ms = max(self.clock_floor_ms, clock)
        self._producer.produce(topic, _encode(value), key=key_b, headers=hdrs, timestamp_ms=clock)
        self._raw_since_heartbeat = True
        self._last_raw_wall = time.monotonic()

    def _send_heartbeats(self, *, flush: bool = True) -> None:
        """Flush Flink's event clock when raw traffic pauses or stops.

        Flink's watermark trails the newest raw timestamp by 1 ms, so the last events before a pause
        would wait for the next event. A heartbeat 1 ms after the newest timestamp (no event_id; the
        job drops it) releases them. Later raw records are never stamped below it (`_min_next_ts`),
        so the heartbeat cannot make a real record late.
        """
        prod = self._producer
        if prod is None:
            return
        hb_ts = self.clock_floor_ms + 1  # the watermark trails by 1 ms, so this releases the newest events
        for p in range(prod.partition_count(RAW_TOPIC)):
            prod.produce(RAW_TOPIC, b'{"heartbeat":true}', timestamp_ms=hb_ts, partition=p)
            self.heartbeats_sent += 1
        self._min_next_ts = hb_ts
        self._raw_since_heartbeat = False

    async def _heartbeat_loop(self, idle_s: float = 0.3) -> None:
        while True:
            await asyncio.sleep(0.25)
            if self._producer is None or not self._raw_since_heartbeat:
                continue
            if time.monotonic() - self._last_raw_wall < idle_s:
                continue
            try:
                await asyncio.to_thread(self._send_heartbeats)
            except Exception as e:  # a missed heartbeat only delays output; it is logged
                logger.warning("Kafka heartbeat failed: %s", e)

    def publish_dlq(self, topic: str, partition: int, offset: int, key: bytes | str | None, value: bytes, error: Exception) -> None:
        """Send a record a handler could not process to the DLQ with its source coordinates."""
        self.dlq_count += 1
        if not self._producer:
            return
        key_b = key.encode("utf-8") if isinstance(key, str) else key
        self._producer.produce(DLQ_TOPIC, value, key=key_b, headers=[
            ("dlq.source.topic", topic.encode()), ("dlq.source.partition", str(partition).encode()),
            ("dlq.source.offset", str(offset).encode()),
            ("dlq.error.type", type(error).__name__.encode()), ("dlq.error.message", str(error)[:1000].encode()),
        ])

    async def create_consumer(
        self,
        topics: list[str],
        group_id: str,
        auto_offset_reset: str = "earliest",
        enable_auto_commit: bool = False,
        ready_timeout_s: float = 5.0,
    ) -> AIOKafkaConsumer:
        consumer = AIOKafkaConsumer(
            *topics,
            bootstrap_servers=self.bootstrap_servers,
            group_id=group_id,
            auto_offset_reset=auto_offset_reset,
            enable_auto_commit=enable_auto_commit,
            value_deserializer=_safe_json,
        )
        await consumer.start()
        deadline = asyncio.get_running_loop().time() + max(ready_timeout_s, 0.0)
        while not consumer.assignment() and asyncio.get_running_loop().time() < deadline:
            await asyncio.sleep(0.05)
        # "Ready" means positioned: resolve each partition's start offset now, so a record produced
        # right after this returns is not skipped by a lazy "latest" reset.
        for tp in consumer.assignment():
            await consumer.position(tp)
        self._consumers.append(consumer)
        return consumer

    async def stop(self) -> None:
        if self._heartbeat_task is not None:
            self._heartbeat_task.cancel()
            self._heartbeat_task = None
        if self._raw_since_heartbeat:  # flush the event clock so the last events are emitted
            try:
                await asyncio.to_thread(self._send_heartbeats)
            except Exception as e:
                logger.warning("Final Kafka heartbeat failed: %s", e)
        for c in self._consumers:
            try:
                await c.stop()
            except Exception as e:
                logger.warning("Error stopping Kafka consumer: %s", e)
        self._consumers.clear()
        if self._producer:
            left = await asyncio.to_thread(self._producer.flush, 10.0)
            if left:
                logger.error("Kafka producer stopped with %d undelivered records", left)
            self._producer = None
        self._stop_poller()
        self._admin = None
        self._is_connected = False


_broker: KafkaBroker | None = None


def get_kafka_broker() -> KafkaBroker:
    global _broker
    if _broker is None:
        _broker = KafkaBroker()
    return _broker
