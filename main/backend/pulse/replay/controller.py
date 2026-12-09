from __future__ import annotations

import asyncio
import json
import logging
import time
from datetime import datetime
from enum import Enum
from pathlib import Path
from collections.abc import Awaitable, Callable
from typing import Any
from uuid import uuid4

from pulse.contracts import EventEnvelope, RunMode
from pulse.sessions.registry import get_session_by_id
from pulse.replay.provenance import validate_capture_provenance
from pulse.state.store import get_state_store
from pulse.stream.bus import PulseEventBus, get_event_bus
from pulse.topics import raw_topic_for_event, routing_key

logger = logging.getLogger("pulse.replay.controller")



def _capture_search_roots() -> list[Path]:
    """Candidate captures/ directories (repo root, backend dir, test runners)."""
    repo_root = Path(__file__).resolve().parents[4]
    return [repo_root / "captures", Path("captures"), Path("../captures"), Path("../../captures")]


class ReplayStatus(str, Enum):
    READY = "READY"
    RUNNING = "RUNNING"
    PAUSED = "PAUSED"
    COMPLETED = "COMPLETED"
    STOPPED = "STOPPED"
    RESETTING = "RESETTING"
    FAILED = "FAILED"


class ReplayController:
    """Backend-driven Formula 1 race replay controller.
    
    Owns replay cursor, run identity, scheduling, and publication to the streaming backbone.
    """

    ALLOWED_SPEEDS: list[float] = [0.25, 0.5, 1.0, 2.0, 5.0]
    CHECKPOINT_INTERVAL: int = 2000
    MAX_CHECKPOINTS_PER_SESSION: int = 35
    MAX_CHECKPOINT_SESSIONS: int = 4
    # P-12: gaps between consecutive events longer than this are compressed in wall time
    # (long SC periods and red flags). None replays real event-time gaps. Reported in status.
    MAX_GAP_MS: int | None = 2500

    def __init__(self, bus: PulseEventBus | None = None) -> None:
        self.bus = bus or get_event_bus()
        self.session_id: str = "f1-2026-monaco-sim"
        self.capture_id: str = "pulse-sim-monaco-v1"
        self._session_close_hooks: list[Callable[[str], Any]] = []
        self.run_id: str = f"run-sim-{uuid4().hex[:8]}"
        self.mode: str = "SIMULATED"
        self.status: ReplayStatus = ReplayStatus.READY
        self.speed: float = 1.0
        self.current_index: int = 0
        self.published_count: int = 0
        self.drop_count: int = 0
        self.elapsed_ms: int = 0
        self.max_gap_ms: int | None = self.MAX_GAP_MS
        # Per-run event clock for Flink watermarks (see _run_clock_ms).
        self._clock_run: str | None = None
        self._clock_offset_ms = 0
        self._clock_high_ms = 0
        self.compressed_gaps: int = 0
        self.event_time_skipped_ms: int = 0
        self.last_event_time_utc: datetime | None = None
        self.envelopes: list[EventEnvelope] = []
        self._task: asyncio.Task[None] | None = None
        self._lock = asyncio.Lock()
        self._event_processor: Callable[..., Awaitable[None]] | None = None
        self._reset_hook: Callable[[], None] | None = None
        self._checkpoints: dict[str, dict[int, bytes]] = {}

        # Load initial default session envelopes
        self._load_session_envelopes(self.session_id)

    def set_event_processor(self, processor: Callable[..., Awaitable[None]] | None) -> None:
        """Install the canonical processing path used by playback and seek rebuilds.

        A processor receives an envelope and a ``publish`` keyword.  Normal
        playback uses ``publish=True``; seek reconstruction uses
        ``publish=False`` so rebuilding a run cannot duplicate source events
        on the transport.
        """
        self._event_processor = processor

    def add_session_close_hook(self, hook: Callable[[str], Any]) -> None:
        self._session_close_hooks.append(hook)

    def remove_session_close_hook(self, hook: Callable[[str], Any]) -> None:
        if hook in self._session_close_hooks:
            self._session_close_hooks.remove(hook)

    def close_session(self) -> None:
        """Release per-session memory in subscribers (Fusion) when a session stops, finishes or is switched away."""
        for hook in list(self._session_close_hooks):
            try:
                hook(self.session_id)
            except Exception as e:  # a failing hook must not block stop/switch
                logger.error("Session close hook failed for %s: %s", self.session_id, e)

    def set_reset_hook(self, hook: Callable[[], None] | None) -> None:
        """Register a callback to be invoked whenever replay state is reset or seeked."""
        self._reset_hook = hook

    def _run_clock_ms(self, envelope: EventEnvelope) -> int:
        """The run's event time in epoch ms: event_time_utc shifted by a constant per-run offset.

        Every replay re-sends the same historical timestamps, which would put a second run behind the
        Flink watermark of the first. Shifting each run so it starts after the previous run's last
        event keeps event time monotone across runs while gaps between events stay exactly the
        event_time_utc gaps. Live data needs no shift (offset 0, set in main.publish_raw).
        """
        ev_ms = int(envelope.time.event_time_utc.timestamp() * 1000)
        if self._clock_run != self.run_id:
            from pulse.stream.kafka_client import get_kafka_broker

            floor = get_kafka_broker().clock_floor_ms  # newest record already in Kafka (e.g. a previous process)
            self._clock_run = self.run_id
            self._clock_offset_ms = max(int(time.time() * 1000), self._clock_high_ms + 1000, floor + 1000) - ev_ms
        clock = ev_ms + self._clock_offset_ms
        self._clock_high_ms = max(self._clock_high_ms, clock)
        return clock

    def _for_current_run(self, envelope: EventEnvelope) -> EventEnvelope:
        """Shallow-clone source envelope into the active replay-run namespace (avoids deepcopy overhead)."""
        new_run = envelope.run.model_copy(
            update={
                "run_id": self.run_id,
                "session_instance_id": self.session_id,
                "mode": RunMode.REPLAY if self.mode == "REPLAY" else RunMode.SIMULATED,
            }
        )
        return envelope.model_copy(
            update={
                "event_id": f"{envelope.event_id}-{self.run_id}",
                "run": new_run,
                "time": envelope.time.model_copy(update={"replay_clock_ms": self._run_clock_ms(envelope)}),
            }
        )

    async def _process(self, envelope: EventEnvelope, *, publish: bool) -> None:
        if self._event_processor is not None:
            await self._event_processor(envelope, publish=publish)
            return

        # Standalone controller path (no external processor wired)
        get_state_store().record_canonical_event(envelope)

        if publish:
            topic = raw_topic_for_event(envelope.event_type)
            key = routing_key(self.session_id, envelope.subject.driver_number, envelope.subject.segment_id)
            await self.bus.publish(topic, key, envelope)

    def _load_session_envelopes(self, session_id: str) -> bool:
        """Loads canonical envelopes for the chosen session into memory."""
        meta = get_session_by_id(session_id)
        self.envelopes.clear()
        self.current_index = 0
        self.published_count = 0
        self.drop_count = 0
        self.elapsed_ms = 0
        self.compressed_gaps = 0
        self.event_time_skipped_ms = 0
        self.last_event_time_utc = None

        if not meta or meta.availability_status == "NO_SESSION_DATA":
            self.session_id = session_id
            self.capture_id = ""
            self.mode = "NO_DATA"
            self.status = ReplayStatus.READY
            return False

        if meta.availability_status == "AVAILABLE_LIVE":
            self.session_id = session_id
            self.capture_id = ""
            self.mode = "LIVE"
            self.status = ReplayStatus.READY
            return True

        self.session_id = session_id
        self.capture_id = meta.capture_id or session_id
        self.mode = "REPLAY" if meta.availability_status == "AVAILABLE_HISTORICAL" else "SIMULATED"

        env_file: Path | None = None
        for root in _capture_search_roots():
            for name in (self.capture_id, self.session_id):
                candidate_file = root / name / "envelopes.jsonl"
                if candidate_file.exists():
                    env_file = candidate_file
                    break
            if env_file is not None:
                break

        if env_file is not None:
            with open(env_file, "r", encoding="utf-8") as f:
                raw_rows = [json.loads(line) for line in f if line.strip()]
            # CH-01: refuse dishonest provenance instead of silently relabelling it.
            validate_capture_provenance(raw_rows, data_regime=meta.data_regime)
            self.envelopes.extend(EventEnvelope.model_validate(r) for r in raw_rows)
        elif meta.availability_status == "AVAILABLE_SIMULATION":
            from pulse.simulator.scenarios import build_vsc_scenario
            self.envelopes = build_vsc_scenario()

        self.status = ReplayStatus.READY
        logger.info(
            "ReplayController loaded %d envelopes for session [%s] (mode: %s, file: %s)",
            len(self.envelopes),
            self.session_id,
            self.mode,
            str(env_file) if env_file else "none",
        )
        return len(self.envelopes) > 0

    def _paced_delay_ms(self, t_cur: int, t_nxt: int) -> int:
        """Event-time gap to wait before the next event; counts any compression it applies (P-12)."""
        gap = max(0, t_nxt - t_cur)
        if self.max_gap_ms is not None and gap > self.max_gap_ms:
            self.compressed_gaps += 1
            self.event_time_skipped_ms += gap - self.max_gap_ms
            return self.max_gap_ms
        return gap

    def get_status(self) -> dict[str, Any]:
        """Provides current playback state and progress metrics."""
        store = get_state_store()
        sess = store.get_session()
        cur_lap = sess.get("lap", 1)
        tot_laps = sess.get("totalLaps", 52)
        elapsed_str = sess.get("elapsed", "00:00:00")
        total_events = len(self.envelopes)
        published_count = self.published_count
        if self.mode == "LIVE":
            from pulse.stream.live_service import get_live_timing_service
            ls = get_live_timing_service()
            published_count = ls.envelopes_emitted
            total_events = max(ls.hub.frames_received, published_count)

        return {
            "sessionId": self.session_id,
            "captureId": self.capture_id,
            "runId": self.run_id,
            "status": self.status.value,
            "runner_status": self.status.value,
            "mode": self.mode,
            "speed": self.speed,
            "allowedSpeeds": self.ALLOWED_SPEEDS,
            "currentIndex": published_count if self.mode == "LIVE" else self.current_index,
            "totalEvents": total_events,
            "publishedCount": published_count,
            "dropCount": self.drop_count,
            "timeCompression": {
                "maxGapMs": self.max_gap_ms,
                "compressedGaps": self.compressed_gaps,
                "eventTimeSkippedMs": self.event_time_skipped_ms,
            },
            "currentLap": cur_lap,
            "totalLaps": tot_laps,
            "elapsed": elapsed_str,
            "elapsedMs": self.elapsed_ms,
            "lastEventTimeUtc": self.last_event_time_utc.isoformat() if self.last_event_time_utc else None,
            "progressPercent": 100.0 if (self.mode == "LIVE" and self.status == ReplayStatus.RUNNING) else round((self.current_index / max(1, len(self.envelopes))) * 100, 1),
        }

    async def _switch_session_internal(self, session_id: str) -> dict[str, Any]:
        """Internal session switch helper without acquiring lock (caller must hold lock or be un-locked)."""
        from pulse.stream.live_service import get_live_timing_service
        live_svc = get_live_timing_service()
        if live_svc.is_running:
            await live_svc.stop()

        if self._task and not self._task.done():
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass

        self.status = ReplayStatus.RESETTING
        self.close_session()
        if self._reset_hook is not None:
            self._reset_hook()
        store = get_state_store()
        store.retire_run(self.run_id)
        store.switch_session(session_id)
        self._load_session_envelopes(session_id)
        self.run_id = f"run-{session_id}-{uuid4().hex[:6]}"
        store.begin_run(self.run_id)
        self.status = ReplayStatus.READY

        status_payload = self.get_status()
        store.notify_replay_status(status_payload)
        return status_payload

    async def switch_session(self, session_id: str) -> dict[str, Any]:
        """Switches active playback session and reinitializes state."""
        async with self._lock:
            return await self._switch_session_internal(session_id)

    async def _reset_internal(self) -> dict[str, Any]:
        """Internal reset helper without acquiring lock (caller must hold lock or be un-locked)."""
        from pulse.stream.live_service import get_live_timing_service
        live_svc = get_live_timing_service()
        if live_svc.is_running:
            await live_svc.stop()

        if self._task and not self._task.done():
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass

        self.status = ReplayStatus.RESETTING
        if self._reset_hook is not None:
            self._reset_hook()
        self.current_index = 0
        self.published_count = 0
        self.elapsed_ms = 0
        self.last_event_time_utc = None
        self.drop_count = 0
        self.compressed_gaps = 0
        self.event_time_skipped_ms = 0
        old_run_id = self.run_id
        self.run_id = f"run-{uuid4().hex[:8]}"

        store = get_state_store()
        store.retire_run(old_run_id)
        store.switch_session(self.session_id)
        store.begin_run(self.run_id)
        self.status = ReplayStatus.READY

        status_payload = self.get_status()
        store.notify_replay_status(status_payload)
        logger.info("Replay reset completed: new run_id=%s", self.run_id)
        return status_payload

    async def reset(self) -> dict[str, Any]:
        """Resets replay cursor to beginning under a fresh run ID."""
        async with self._lock:
            return await self._reset_internal()

    async def start(self, session_id: str | None = None, speed: float | None = None) -> dict[str, Any]:
        """Starts or unpauses replay playback."""
        async with self._lock:
            if session_id and session_id != self.session_id:
                await self._switch_session_internal(session_id)

            if speed is not None:
                self.set_speed(speed)

            if self.status == ReplayStatus.PAUSED:
                return self.resume()

            if self.status == ReplayStatus.COMPLETED or (len(self.envelopes) > 0 and self.current_index >= len(self.envelopes)):
                await self._reset_internal()

            if self.mode == "LIVE":
                from pulse.stream.live_service import get_live_timing_service
                live_svc = get_live_timing_service()
                self.status = ReplayStatus.RUNNING
                await live_svc.start(session_id=self.session_id, run_id=self.run_id)
                status_payload = self.get_status()
                get_state_store().notify_replay_status(status_payload)
                logger.info("Live SignalR ingestion started via ReplayController: session=%s, run=%s", self.session_id, self.run_id)
                return status_payload

            if len(self.envelopes) == 0:
                logger.warning("Replay start requested but 0 envelopes available for session [%s]", self.session_id)
                self.status = ReplayStatus.READY
                status_payload = self.get_status()
                get_state_store().notify_replay_status(status_payload)
                return status_payload

            self.status = ReplayStatus.RUNNING
            if self._task is None or self._task.done():
                self._task = asyncio.create_task(self._replay_loop())

            status_payload = self.get_status()
            get_state_store().notify_replay_status(status_payload)
            logger.info("Replay started: session=%s, run=%s, speed=%.2fx", self.session_id, self.run_id, self.speed)
            return status_payload

    def pause(self) -> dict[str, Any]:
        """Pauses replay event scheduling while preserving cursor."""
        if self.status != ReplayStatus.RUNNING:
            return self.get_status()
        if self.mode == "LIVE":
            from pulse.stream.live_service import get_live_timing_service
            live_svc = get_live_timing_service()
            if live_svc.is_running:
                try:
                    loop = asyncio.get_running_loop()
                    loop.create_task(live_svc.stop())
                except RuntimeError:
                    pass
        self.status = ReplayStatus.PAUSED
        status_payload = self.get_status()
        get_state_store().notify_replay_status(status_payload)
        logger.info("Replay paused at index %d / %d", self.current_index, len(self.envelopes))
        return status_payload

    def resume(self) -> dict[str, Any]:
        """Resumes playback from the current cursor."""
        if self.status in {ReplayStatus.PAUSED, ReplayStatus.READY}:
            if self.mode != "LIVE" and not self.envelopes:
                return self.get_status()
            self.status = ReplayStatus.RUNNING
            if self.mode == "LIVE":
                from pulse.stream.live_service import get_live_timing_service
                live_svc = get_live_timing_service()
                try:
                    loop = asyncio.get_running_loop()
                    loop.create_task(live_svc.start(session_id=self.session_id, run_id=self.run_id))
                except RuntimeError:
                    pass
            elif self._task is None or self._task.done():
                self._task = asyncio.create_task(self._replay_loop())
            status_payload = self.get_status()
            get_state_store().notify_replay_status(status_payload)
            logger.info("Replay resumed from index %d", self.current_index)
            return status_payload
        return self.get_status()

    async def stop(self) -> dict[str, Any]:
        """Finish any in-flight event and stop without marking the run completed."""
        async with self._lock:
            if self.status not in {ReplayStatus.RUNNING, ReplayStatus.PAUSED}:
                return self.get_status()
            if self.mode == "LIVE":
                from pulse.stream.live_service import get_live_timing_service
                await get_live_timing_service().stop()
            self.status = ReplayStatus.STOPPED
            if self._task and not self._task.done():
                await self._task
            # No close_session(): start() resumes a STOPPED run from its cursor. Reset, switch and completion close it.
            state = self.get_status()
            get_state_store().notify_replay_status(state)
            return state

    def set_speed(self, speed: float) -> dict[str, Any]:
        """Adjusts playback acceleration factor."""
        if speed in self.ALLOWED_SPEEDS or 0.1 <= speed <= 20.0:
            self.speed = speed
        else:
            self.speed = 1.0
        status_payload = self.get_status()
        get_state_store().notify_replay_status(status_payload)
        logger.info("Replay speed set to %.2fx", self.speed)
        return status_payload

    async def seek(
        self,
        target_lap: int | None = None,
        target_index: int | None = None,
        target_elapsed_ms: int | None = None,
    ) -> dict[str, Any]:
        """Fast-forwards or rewinds state to exact seek target by fast-replaying history."""
        async with self._lock:
            was_running = (self.status == ReplayStatus.RUNNING)
            if self._task and not self._task.done():
                self._task.cancel()
                try:
                    await self._task
                except asyncio.CancelledError:
                    pass

            # Determine target index
            target_idx = 0
            if target_index is not None:
                target_idx = max(0, min(len(self.envelopes), target_index))
            elif target_lap is not None:
                # Find index where lap completes or starts
                for idx, env in enumerate(self.envelopes):
                    raw_lap = env.payload.get("lap") or env.payload.get("lap_number") or 1
                    try:
                        cur_lap = int(raw_lap)
                    except (TypeError, ValueError):
                        cur_lap = 1
                    if cur_lap >= target_lap:
                        target_idx = idx
                        break
                else:
                    target_idx = len(self.envelopes)
            elif target_elapsed_ms is not None:
                for idx, env in enumerate(self.envelopes):
                    if (env.time.session_elapsed_ms or 0) >= target_elapsed_ms:
                        target_idx = idx
                        break
                else:
                    target_idx = len(self.envelopes)

            # Check if a keyframe checkpoint <= target_idx is cached for this session
            store = get_state_store()
            old_run_id = self.run_id
            self.run_id = f"run-{self.session_id}-{uuid4().hex[:6]}"
            store.retire_run(old_run_id)
            if self._reset_hook is not None:
                self._reset_hook()

            if self.session_id not in self._checkpoints:
                while len(self._checkpoints) >= self.MAX_CHECKPOINT_SESSIONS:
                    oldest_sid = next(iter(self._checkpoints))
                    del self._checkpoints[oldest_sid]
            sess_ckpts = self._checkpoints.setdefault(self.session_id, {})
            start_idx = 0
            restored = False
            for ckpt_idx in sorted((idx for idx in sess_ckpts if idx <= target_idx), reverse=True):
                try:
                    store.restore_checkpoint(sess_ckpts[ckpt_idx])
                    store.begin_run(self.run_id)
                    start_idx = ckpt_idx
                    restored = True
                    break
                except Exception as exc:
                    logger.warning("Corrupted replay checkpoint at idx=%d popped; falling back (%s)", ckpt_idx, exc)
                    sess_ckpts.pop(ckpt_idx, None)
            if not restored:
                store.switch_session(self.session_id)
                store.begin_run(self.run_id)
                start_idx = 0

            self.last_event_time_utc = (
                self.envelopes[start_idx - 1].time.event_time_utc if start_idx > 0 else None
            )
            self.elapsed_ms = (
                (self.envelopes[start_idx - 1].time.session_elapsed_ms or 0) if start_idx > 0 else 0
            )
            self.drop_count = 0

            ia = store.agents.get("agent-06-integrity")
            if ia and hasattr(ia, "set_wal_paused"):
                ia.set_wal_paused(True)

            interval = max(1, int(self.CHECKPOINT_INTERVAL))
            i = start_idx
            try:
                for i in range(start_idx, target_idx):
                    await self._process(self._for_current_run(self.envelopes[i]), publish=False)
                    done_idx = i + 1
                    if done_idx % interval == 0 and done_idx not in sess_ckpts:
                        if len(sess_ckpts) >= self.MAX_CHECKPOINTS_PER_SESSION:
                            oldest_key = min(sess_ckpts.keys())
                            sess_ckpts.pop(oldest_key, None)
                        sess_ckpts[done_idx] = store.export_checkpoint()
                    if (i - start_idx) % 200 == 199:
                        await asyncio.sleep(0)
            except Exception:
                self.status = ReplayStatus.FAILED
                store.notify_replay_status(self.get_status())
                logger.exception("Replay seek reconstruction failed at index %d (target %d)", i, target_idx)
                raise
            finally:
                if ia and hasattr(ia, "set_wal_paused"):
                    ia.set_wal_paused(False)

            self.current_index = target_idx
            self.published_count = target_idx
            if target_idx > 0:
                last_env = self.envelopes[target_idx - 1]
                self.last_event_time_utc = last_env.time.event_time_utc
                self.elapsed_ms = last_env.time.session_elapsed_ms or 0

            should_resume = was_running and self.status != ReplayStatus.PAUSED
            self.status = ReplayStatus.RUNNING if should_resume else ReplayStatus.PAUSED
            if should_resume:
                self._task = asyncio.create_task(self._replay_loop())

            status_payload = self.get_status()
            store.notify_replay_status(status_payload)
            store.notify_session_state()
            store.notify_driver_state()
            logger.info("Replay seek completed: target_index=%d / %d", self.current_index, len(self.envelopes))
            return status_payload

    async def _replay_loop(self) -> None:
        """Asynchronous playback loop publishing timestamped events."""
        store = get_state_store()
        logger.info("Entering replay loop for session [%s] at index %d", self.session_id, self.current_index)

        try:
            while self.current_index < len(self.envelopes):
                if self.status == ReplayStatus.PAUSED:
                    await asyncio.sleep(0.1)
                    continue

                if self.status in {ReplayStatus.RESETTING, ReplayStatus.FAILED, ReplayStatus.COMPLETED, ReplayStatus.STOPPED}:
                    break

                env = self._for_current_run(self.envelopes[self.current_index])

                # Send normal playback through the shared processor. A
                # processing failure is terminal for this run: advancing the
                # cursor would silently skip evidence and corrupt replay
                # state.
                try:
                    await self._process(env, publish=True)
                    self.published_count += 1
                except Exception as e:
                    self.drop_count += 1
                    raise RuntimeError(f"Replay failed to process event {env.event_id}") from e

                self.last_event_time_utc = env.time.event_time_utc
                self.elapsed_ms = env.time.session_elapsed_ms or 0

                self.current_index += 1

                # Every 10 events (~0.5s at 20Hz) or on significant events, broadcast replay status
                if self.current_index % 10 == 0 or env.event_type in {"VSC_DEPLOYED", "SAFETY_CAR_DEPLOYED", "PIT_STOP", "DRIVER_RETIRED"}:
                    store.notify_replay_status(self.get_status())

                # Event-time scheduling: wall_clock_delay = delta / speed
                if self.current_index < len(self.envelopes):
                    next_env = self.envelopes[self.current_index]
                    t_cur = env.time.session_elapsed_ms or 0
                    t_nxt = next_env.time.session_elapsed_ms or t_cur
                    delta_ms = self._paced_delay_ms(t_cur, t_nxt)
                    if delta_ms > 0:
                        wall_clock_sec = (delta_ms / 1000.0) / max(0.1, self.speed)
                        # Chunked responsive sleep to allow immediate pause/reset/seek reaction
                        end_sleep = asyncio.get_running_loop().time() + wall_clock_sec
                        while asyncio.get_running_loop().time() < end_sleep:
                            if self.status != ReplayStatus.RUNNING:
                                break
                            rem = end_sleep - asyncio.get_running_loop().time()
                            await asyncio.sleep(min(0.025, max(0.001, rem)))
                    else:
                        # Same timestamp as the previous event: no wait, just yield to the event loop.
                        # (A 2 ms sleep here took ~15 ms on Windows' timer and, with ~20 events per
                        # instant, capped a requested 5x replay at a real-time factor of ~3.2.)
                        await asyncio.sleep(0)

            if self.status == ReplayStatus.STOPPED:
                return
            self.status = ReplayStatus.COMPLETED
            self.close_session()
            store.notify_replay_status(self.get_status())
            logger.info("Replay completed for session [%s] (published: %d events)", self.session_id, self.published_count)

        except asyncio.CancelledError:
            logger.info("Replay loop task cancelled.")
        except Exception as e:
            self.status = ReplayStatus.FAILED
            store.notify_replay_status(self.get_status())
            logger.error("Replay loop error: %s", e, exc_info=True)


_controller: ReplayController | None = None


def get_replay_controller() -> ReplayController:
    """Singleton provider for backend ReplayController."""
    global _controller
    if _controller is None:
        _controller = ReplayController()
    return _controller
