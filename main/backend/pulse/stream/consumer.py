"""Kafka consumer for the canonical (normalised) topics.

Semantics (decision D7, CH-13, CH-14):
- AT-MOST-ONCE: each fetched batch's offsets are committed *before* its records are processed.
- Sequence numbers: per stream (`run|session:driver`), a repeated number is dropped and a missing
  one is reported through `on_gap` (MISSING_DATA evidence for SIA) and the `gaps_total` metric.
- Startup rebuild: on start the consumer reads the canonical topics from offset 0 up to their
  current end and rebuilds agent state for the newest run in the log (by broker timestamp), with
  publishing suppressed, then continues live. A fresh consumer group starts at `earliest`.
- Handler errors follow one explicit policy, SKIP_AND_DLQ: counted per topic, logged with the
  record's coordinates, the raw record sent to the DLQ topic, and consumption continues.
- Pause: while replay is paused the consumer pauses its partitions (records stay in Kafka).
"""
from __future__ import annotations

import asyncio
import json
import logging
import time
from collections.abc import Awaitable, Callable
from typing import Any

from pulse.contracts import EventEnvelope
from pulse.metrics import get_metrics
from pulse.stream.kafka_io import SequenceTracker

logger = logging.getLogger("pulse.consumer")

Route = Callable[[str, str, EventEnvelope], Awaitable[None]]
OnGap = Callable[[EventEnvelope, list[int], int | None], Awaitable[None]]
OnNewRun = Callable[[str, str, str | None], None]  # (session, new run, previous run)

HANDLER_ERROR_POLICY = "SKIP_AND_DLQ"


class NormalisedStreamConsumer:
    def __init__(
        self,
        broker: Any,
        topics: list[str],
        route: Route,
        *,
        group_id: str,
        current_session: Callable[[], str | None],
        is_run_retired: Callable[[str], bool],
        is_paused: Callable[[], bool],
        on_gap: OnGap,
        on_new_run: OnNewRun,
        local_only: Callable[[], Any],
        reorder_window: int = 64,
        rebuild_on_start: bool = True,
    ) -> None:
        self.broker = broker
        self.topics = topics
        self.route = route
        self.group_id = group_id
        self.current_session = current_session
        self.is_run_retired = is_run_retired
        self.is_paused = is_paused
        self.on_gap = on_gap
        self.on_new_run = on_new_run
        self.local_only = local_only
        self.tracker = SequenceTracker(reorder_window=reorder_window)
        self.rebuild_on_start = rebuild_on_start
        self.metrics = get_metrics()
        self.ready = asyncio.Event()
        self.alive = False
        self.error: str | None = None
        self.rebuilt_records = 0
        self.rebuild_seconds: float | None = None
        self._last_lap: dict[str, int] = {}
        self._run_seen: str | None = None
        self._run_first_ts: dict[str, int] = {}
        self._consumer: Any = None

    # ------------------------------------------------------------------ helpers
    def _lag_gauges(self):
        c = self._consumer
        if c is None:
            return
        for tp in c.assignment():
            hw = c.highwater(tp)
            try:
                pos = c._fetcher._subscriptions.assignment[tp].position  # noqa: SLF001 - aiokafka has no sync position()
            except Exception:
                pos = None
            if hw is not None and pos is not None:
                yield "pulse_consumer_lag", {"topic": tp.topic, "partition": str(tp.partition)}, float(max(0, hw - pos))

    async def _handle(self, msg: Any, *, rebuilding: bool) -> None:
        topic = msg.topic
        self.metrics.inc("pulse_records_consumed_total", topic=topic)
        try:
            val = msg.value
            if val is None:
                return
            if isinstance(val, (bytes, bytearray)):
                val = json.loads(val)
            env = EventEnvelope.model_validate(val)
            if env.race_state is None:  # the Flink job carries its stamp in a header (raw payload untouched)
                hdr = dict(msg.headers or ()).get("race_state")
                if hdr is not None:
                    env = env.model_copy(update={"race_state": hdr.decode("utf-8") if isinstance(hdr, bytes) else str(hdr)})
            sid, rid = env.run.session_instance_id, env.run.run_id
            if self.is_run_retired(rid):
                return
            # The rebuild restores the newest run in the log, whatever session it belongs to (the process
            # that produced it may have been replaying another session than this one's default).
            cur = None if rebuilding else self.current_session()
            if cur and sid != cur:
                return
            if rebuilding and rid != self._run_seen:
                # Several runs of this session may be in the log, interleaved across partitions.
                # Rebuild only the newest (by broker timestamp of its first record); older runs are skipped.
                first = self._run_first_ts.setdefault(rid, msg.timestamp or 0)
                if self._run_seen is not None and first < self._run_first_ts.get(self._run_seen, 0):
                    return
                prev, self._run_seen = self._run_seen, rid
                self.on_new_run(sid, rid, prev)  # resets state (and retires `prev`), as replay reset does
                self.tracker.reset()
            key = msg.key.decode("utf-8") if isinstance(msg.key, (bytes, bytearray)) else str(msg.key or "")
            stream = f"{rid}|{key}|{topic}"
            lap = env.payload.get("lap") if isinstance(env.payload, dict) else None
            if isinstance(lap, int):
                self._last_lap[stream] = lap
            if env.stream_seq is not None:
                verdict = self.tracker.observe(stream, env.stream_seq)
                if verdict.duplicate:
                    self.metrics.inc("pulse_duplicates_dropped_total")
                    return
                if verdict.late:
                    self.metrics.inc("pulse_late_after_gap_total")
                if verdict.lost:
                    self.metrics.inc("pulse_gaps_total")
                    self.metrics.inc("pulse_lost_events_total", len(verdict.lost))
                    await self.on_gap(env, verdict.lost, self._last_lap.get(stream))
            t0 = time.perf_counter()
            await self.route(topic, key, env)
            self.metrics.observe(f"handler:{topic}", time.perf_counter() - t0)
            if not rebuilding:  # end to end: raw publish (ingest_time_utc) -> normaliser -> Kafka -> agents done
                self.metrics.observe("ingest_to_handled", max(0.0, time.time() - env.time.ingest_time_utc.timestamp()))
        except Exception as err:  # SKIP_AND_DLQ: never swallowed silently
            self.metrics.inc("pulse_handler_errors_total", topic=topic)
            logger.error("Handler error (%s) on %s[%s]@%s: %s", HANDLER_ERROR_POLICY, topic, msg.partition, msg.offset, err,
                         exc_info=True)
            raw = msg.value if isinstance(msg.value, (bytes, bytearray)) else json.dumps(msg.value, default=str).encode()
            self.broker.publish_dlq(topic, msg.partition, msg.offset, msg.key, raw, err)
            self.metrics.inc("pulse_dlq_total")

    async def _process_batch(self, consumer: Any, batches: dict, *, rebuilding: bool) -> None:
        offsets = {tp: recs[-1].offset + 1 for tp, recs in batches.items() if recs}
        if offsets:
            await consumer.commit(offsets)  # at-most-once: commit first, then process
        for recs in batches.values():
            for msg in recs:
                await self._handle(msg, rebuilding=rebuilding)

    # ------------------------------------------------------------------ main loop
    async def run(self) -> None:
        self.metrics.add_gauge_source(self._lag_gauges)
        try:
            consumer = await self.broker.create_consumer(self.topics, group_id=self.group_id, auto_offset_reset="earliest")
            self._consumer = consumer
            self.alive = True
            self.metrics.set("pulse_consumer_up", 1)
            # ---- rebuild: from offset 0 up to the end offsets seen now, publishing suppressed (CH-13)
            t0 = time.perf_counter()
            parts = list(consumer.assignment())
            if parts and self.rebuild_on_start:
                await consumer.seek_to_beginning(*parts)
                end = await consumer.end_offsets(parts)
                remaining = {tp for tp in parts if end.get(tp, 0) > 0}
                async with self.local_only():
                    while remaining:
                        batches = await consumer.getmany(*remaining, timeout_ms=500, max_records=500)
                        if not batches:
                            remaining = {tp for tp in remaining if await consumer.position(tp) < end[tp]}
                            continue
                        clipped = {tp: [m for m in recs if m.offset < end[tp]] for tp, recs in batches.items()}
                        self.rebuilt_records += sum(len(r) for r in clipped.values())
                        await self._process_batch(consumer, clipped, rebuilding=True)
                        remaining = {tp for tp in remaining if await consumer.position(tp) < end[tp]}
                        for tp, recs in batches.items():  # records past the snapshot end are live: re-read them
                            if any(m.offset >= end[tp] for m in recs):
                                consumer.seek(tp, end[tp])
            self.rebuild_seconds = round(time.perf_counter() - t0, 3)
            logger.info("Kafka consumer rebuilt %d records in %.1fs; now live on %s",
                        self.rebuilt_records, self.rebuild_seconds, self.topics)
            self.ready.set()
            # ---- live
            paused = False
            while True:
                if self.is_paused():
                    if not paused:
                        consumer.pause(*consumer.assignment())
                        paused = True
                    await asyncio.sleep(0.1)
                    continue
                if paused:
                    consumer.resume(*consumer.assignment())
                    paused = False
                batches = await consumer.getmany(timeout_ms=100, max_records=250)
                if batches:
                    await self._process_batch(consumer, batches, rebuilding=False)
        except asyncio.CancelledError:
            raise
        except Exception as e:
            self.error = f"{type(e).__name__}: {e}"
            logger.error("Kafka consumer task died: %s", self.error, exc_info=True)
            raise
        finally:
            self.alive = False
            self.metrics.set("pulse_consumer_up", 0)
            self.ready.set()
