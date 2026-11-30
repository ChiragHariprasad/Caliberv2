"""Async live F1 SignalR ingestion service bridging public timing into PULSE's 6-agent pipeline."""
from __future__ import annotations

import asyncio
import logging
import time
from collections.abc import Awaitable, Callable
from pathlib import Path
from typing import Any
from uuid import uuid4

from pulse.contracts import EventEnvelope
from pulse.stream.live_timing import (
    PUBLIC_STREAMS,
    TELEMETRY_STREAMS,
    F1LiveEnvelopeTranslator,
    F1LiveStateHub,
    stream_signalr_forever,
)

logger = logging.getLogger("pulse.stream.live_service")


class LiveTimingService:
    """Manages the active F1 SignalR connection, merged F1 Hub state, and EventEnvelope emission."""

    def __init__(self) -> None:
        self.hub = F1LiveStateHub()
        self.translator = F1LiveEnvelopeTranslator(session_id="f1-live-current")
        self.status: str = "IDLE"
        self.host: str = "livetiming.formula1.com"
        self.protocol: str = "auto"
        self.active_protocol: str | None = None
        self.session_id: str = "f1-live-current"
        self.run_id: str = f"live-{uuid4().hex[:8]}"
        self.envelopes_emitted: int = 0
        self.last_error: str | None = None
        self._task: asyncio.Task[None] | None = None
        self._emitter: Callable[[EventEnvelope], Awaitable[None]] | None = None
        self._capture_file: Path | None = None
        self._last_sse_push: float = 0.0
        self._lock = asyncio.Lock()

    @property
    def is_running(self) -> bool:
        return self._task is not None and not self._task.done()

    def set_emitter(self, emitter: Callable[[EventEnvelope], Awaitable[None]] | None) -> None:
        self._emitter = emitter

    def get_status(self) -> dict[str, Any]:
        meta = self.hub.snapshot_copy().get("_meta", {})
        si = self.hub.state.get("SessionInfo") or {}
        meeting = si.get("Meeting") or {}
        lc = self.hub.state.get("LapCount") or {}
        ts = self.hub.state.get("TrackStatus") or {}
        ss = self.hub.state.get("SessionStatus") or {}
        return {
            "status": self.status,
            "running": self.is_running,
            "host": self.host,
            "protocol": self.active_protocol or self.protocol,
            "sessionId": self.session_id,
            "runId": self.run_id,
            "circuitId": self.translator.circuit_id,
            "meetingName": meeting.get("OfficialName") or meeting.get("Name"),
            "sessionName": si.get("Name"),
            "sessionStatus": ss.get("Status"),
            "trackStatus": ts.get("Message") or ts.get("Status"),
            "currentLap": lc.get("CurrentLap") or self.translator.current_lap,
            "totalLaps": lc.get("TotalLaps") or self.translator.total_laps,
            "framesReceived": meta.get("frames", 0),
            "lastFrameAgeSec": meta.get("age_sec"),
            "envelopesEmitted": self.envelopes_emitted,
            "lastError": self.last_error,
        }

    def get_state_payload(self) -> dict[str, Any]:
        snap = self.hub.snapshot_copy()
        rc = snap.get("RaceControlMessages") or {}
        raw_msgs = rc.get("Messages") if isinstance(rc, dict) else []
        if isinstance(raw_msgs, dict):
            msgs_list = [raw_msgs[k] for k in sorted(raw_msgs.keys(), key=lambda x: int(x) if str(x).isdigit() else 0)]
        elif isinstance(raw_msgs, list):
            msgs_list = list(raw_msgs)
        else:
            msgs_list = []

        return {
            "status": self.get_status(),
            "sessionInfo": snap.get("SessionInfo") or {},
            "sessionStatus": snap.get("SessionStatus") or {},
            "trackStatus": snap.get("TrackStatus") or {},
            "lapCount": snap.get("LapCount") or {},
            "extrapolatedClock": snap.get("ExtrapolatedClock") or {},
            "weather": snap.get("WeatherData") or {},
            "timingRows": self.hub.build_timing_rows(),
            "raceControl": msgs_list[-20:][::-1],
            "rawStreams": {k: v for k, v in snap.items() if k != "_meta"},
            "meta": snap.get("_meta") or {},
        }

    async def start(
        self,
        *,
        host: str | None = None,
        protocol: str | None = None,
        include_telemetry: bool = False,
        session_id: str = "f1-live-current",
        run_id: str | None = None,
        capture_jsonl_path: str | Path | None = None,
    ) -> dict[str, Any]:
        async with self._lock:
            if self._task and not self._task.done():
                await self._stop_internal()

            self.host = host or "livetiming.formula1.com"
            self.protocol = protocol or "auto"
            self.session_id = session_id
            self.run_id = run_id or f"live-{uuid4().hex[:8]}"
            self.hub.reset()
            self.translator.reset(session_id=self.session_id, run_id=self.run_id)
            self.envelopes_emitted = 0
            self.last_error = None
            self.status = "CONNECTING"
            self._capture_file = Path(capture_jsonl_path) if capture_jsonl_path else None
            streams = list(PUBLIC_STREAMS)
            if include_telemetry:
                streams.extend(s for s in TELEMETRY_STREAMS if s not in streams)

            self._task = asyncio.create_task(self._run_loop(streams))
            return self.get_status()

    async def _stop_internal(self) -> None:
        if self._task and not self._task.done():
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        self._task = None
        self.status = "IDLE"

    async def stop(self) -> dict[str, Any]:
        async with self._lock:
            await self._stop_internal()
            return self.get_status()

    async def ingest_raw_frame(self, kind: str, stream: str, data: Any, ts: str | None = None) -> list[EventEnvelope]:
        """Apply one decoded SignalR frame, emit canonical EventEnvelopes, and push SSE live update."""
        if stream == "Heartbeat":
            self.hub.frames_received += 1
            self.hub.last_wall_time = time.time()
            return []

        frame = self.hub.apply(kind, stream, data)
        frame["ts"] = ts
        hub_state = self.hub.state
        envelopes = self.translator.translate(frame, hub_state)

        from pulse.state.store import get_state_store
        store = get_state_store()

        # Keep live projector session metadata synchronized dynamically
        if stream == "SessionInfo" and isinstance(frame["merged"], dict):
            si = frame["merged"]
            mtg = si.get("Meeting") or {}
            store.projector.circuit_id = self.translator.circuit_id
            store.projector.session_name = mtg.get("OfficialName") or mtg.get("Name") or "Live F1 Timing"
            store.projector.session_type = str(si.get("Type") or "RACE")
            store.projector.total_laps = self.translator.total_laps
            store.projector.data_mode = "LIVE"
            store.notify_session_state()

        if stream == "LapCount":
            store.projector.current_lap = self.translator.current_lap
            store.projector.total_laps = self.translator.total_laps

        for env in envelopes:
            self.envelopes_emitted += 1
            if self._emitter is not None:
                await self._emitter(env)
            else:
                store.record_canonical_event(env)

        now = time.monotonic()
        if envelopes or (now - self._last_sse_push >= 0.25):
            self._last_sse_push = now
            store.notify_live_timing(self.get_state_payload())

        return envelopes

    async def _run_loop(self, streams: list[str]) -> None:
        def _on_status(st: str, proto: str | None) -> None:
            self.status = st
            if proto:
                self.active_protocol = proto
                self.hub.protocol = proto
            if "RECONNECTING" in st:
                self.last_error = st

        async def _on_frame(kind: str, stream: str, data: Any, ts: str | None) -> None:
            self.status = "STREAMING"
            self.last_error = None
            await self.ingest_raw_frame(kind, stream, data, ts)

        await stream_signalr_forever(
            _on_frame,
            host=self.host,
            streams=streams,
            protocol=self.protocol,
            on_status=_on_status,
        )


_live_service: LiveTimingService | None = None


def get_live_timing_service() -> LiveTimingService:
    global _live_service
    if _live_service is None:
        _live_service = LiveTimingService()
    return _live_service
