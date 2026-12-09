from __future__ import annotations

import asyncio
import logging
from contextlib import asynccontextmanager
from datetime import UTC, datetime
from typing import Any

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from pulse.agents.event_control import EventControlAgent
from pulse.agents.fusion import ConsequenceFusionEngine
from pulse.agents.track_state import TrackStateAgent
from pulse.agents.tyre_strategy import TyreStrategyAgent
from pulse.agents.vehicle_response import VehicleResponseAgent
from pulse.analytics.pace_tyre_model import PaceTyreModel
from pulse.integrity.agent import IntegrityAgent
from pulse.api.router import api_router
from pulse.integrity.router import integrity_router
from pulse.config import get_settings
from pulse.contracts import Assessment, EventEnvelope, Finding, RunStatus
from pulse.replay.controller import ReplayStatus
from pulse.replay.processor import ReplayEventProcessor
from pulse.routing import norm_topic_for_event
from pulse.simulator.runner import get_scenario_runner
from pulse.state.store import get_state_store
from pulse.stream.bus import get_event_bus
from pulse.stream.kafka_client import get_kafka_broker
from pulse.stream.normalizer import StreamNormalizer
from pulse.topics import (
    AGENT_TOPICS,
    INTELLIGENCE_TOPICS,
    NORMALISED_TOPICS,
    RAW_TOPIC,
    raw_topic_for_event,
    routing_key,
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("pulse.main")


def _quantiles(vals: list[float]) -> tuple[float, float]:
    if not vals:
        return float("nan"), float("nan")
    vals = sorted(vals)
    return vals[len(vals) // 2], vals[min(len(vals) - 1, int(0.95 * (len(vals) - 1)))]


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan: manages Kafka broker, stream normalizer, 5 specialist agents, and scenario runner."""
    settings = get_settings()
    settings.validate_security_posture()
    bus = get_event_bus()
    broker = get_kafka_broker()
    normalizer = StreamNormalizer()
    store = get_state_store()
    runner = get_scenario_runner()

    logger.info("Initializing PULSE Race Intelligence Engine...")

    # 1. Connect Kafka broker according to transport_mode
    mode = settings.transport_mode.upper()
    flink_online = False
    if mode == "KAFKA":
        if settings.flink_required and not settings.flink_enabled:
            raise ValueError("PULSE_FLINK_REQUIRED conflicts with disabled Flink")
        try:
            await broker.start()
            logger.info("Kafka cluster online at %s", broker.bootstrap_servers)
        except Exception as e:
            logger.error("FATAL: KAFKA transport mode required but connection failed at %s: %s", broker.bootstrap_servers, e)
            raise RuntimeError(f"KAFKA transport mode required but connection failed at {broker.bootstrap_servers}: {e}") from e

        if settings.flink_enabled:
            from pulse.stream.flink.manager import get_flink_manager
            flink_mgr = get_flink_manager()
            flink_online = flink_mgr.client.is_cluster_online()
            if not flink_online:
                if settings.flink_required:
                    logger.error("FATAL: KAFKA transport mode requires Flink stream normalizer, but Flink cluster is offline at %s", flink_mgr.client.rest_url)
                    raise RuntimeError(f"KAFKA transport mode requires Flink stream normalizer, but Flink cluster is offline at {flink_mgr.client.rest_url}")
                else:
                    logger.warning("Flink cluster is offline at %s. Operating in KAFKA mode with Python in-process stream normalizer fallback.", flink_mgr.client.rest_url)
            else:
                try:
                    job_id = flink_mgr.ensure_normalizer_job_running()
                    logger.info("Flink cluster online at %s. Flink streaming normalizer active (job: %s).", flink_mgr.client.rest_url, job_id)
                except Exception as e:
                    if settings.flink_required:
                        logger.error("FATAL: Failed to ensure Flink normalizer job running: %s", e)
                        raise RuntimeError(f"Failed to ensure Flink normalizer job running: {e}") from e
                    flink_online = False
                    logger.warning("Flink normalizer deployment unavailable (%s). Using Python stream normalizer fallback.", e)
    elif mode == "MEMORY":
        logger.info("Operating in MEMORY transport mode (unit tests). In-memory event bus active.")
    elif mode == "SIMULATOR":
        logger.info("Operating in SIMULATOR transport mode. Local deterministic bus active.")
    else:
        raise ValueError(f"Unsupported transport_mode: {settings.transport_mode}")

    from pulse.replay.controller import get_replay_controller
    replay_controller = get_replay_controller()
    wal_path = (settings.sia_wal_path or "").strip() or None

    # 2. Instantiate all 6 agents and register for execution transparency
    agent_ec = EventControlAgent(bus=bus)
    agent_ts = TrackStateAgent(bus=bus)
    pace_tyre_model = PaceTyreModel()  # one model for both agents (CH-10)
    agent_vr = VehicleResponseAgent(bus=bus, model=pace_tyre_model)
    agent_ty = TyreStrategyAgent(bus=bus, model=pace_tyre_model)
    agent_fu = ConsequenceFusionEngine(bus=bus)
    agent_ia = IntegrityAgent(bus=bus, wal_path=wal_path, session_id=replay_controller.session_id)

    store.register_agent(agent_ec)
    store.register_agent(agent_ts)
    store.register_agent(agent_vr)
    store.register_agent(agent_ty)
    store.register_agent(agent_fu)
    store.register_agent(agent_ia)

    # Agents v2 (Phase 4): LLM-backed proposals and explanations over deterministic tools, off the hot path.
    from pathlib import Path as _Path

    from pulse.agents_v2.runner import AgentsV2Runner
    from pulse.llm.client import get_llm_client

    agents_v2 = AgentsV2Runner(
        store=store, tyre_agent=agent_ty, integrity_agent=agent_ia, fusion=agent_fu,
        llm=get_llm_client(),
        approvals_path=_Path(__file__).resolve().parents[3] / "data" / "agent_approvals.jsonl",
    )
    store.agents_v2 = agents_v2

    # 3. Normalizer subscriber: routes raw telemetry/events to canonical streams
    async def raw_event_handler(topic: str, key: str, value: Any) -> None:
        canonical_env, target_topic = normalizer.process(value)
        if canonical_env and target_topic:
            await bus.publish(target_topic, key, canonical_env)

    if mode != "KAFKA" or not flink_online:
        bus.subscribe(RAW_TOPIC, raw_event_handler)

    # 4. Normalized topic subscribers: route canonical events to agents and StateStore
    async def normalized_race_events_handler(topic: str, key: str, value: Any) -> None:
        try:
            env = value if isinstance(value, EventEnvelope) else EventEnvelope.model_validate(value)
            if not store.record_canonical_event(env):
                return
            await agent_ec.on_event(topic, key, env)
            await agent_ts.on_event(topic, key, env)
            await agent_vr.on_event(topic, key, env)
            await agent_ty.on_event(topic, key, env)
            await agent_ia.on_event(topic, key, env)
        except Exception as e:
            logger.error("Error in normalized race events pipeline: %s", e)

    async def normalized_driver_laps_handler(topic: str, key: str, value: Any) -> None:
        try:
            env = value if isinstance(value, EventEnvelope) else EventEnvelope.model_validate(value)
            if not store.record_canonical_event(env):
                return
            await agent_vr.on_event(topic, key, env)
            await agent_ty.on_event(topic, key, env)  # laps were never routed to the tyre agent
            await agent_ia.on_event(topic, key, env)
        except Exception as e:
            logger.error("Error in normalized driver laps pipeline: %s", e)

    async def normalized_driver_state_handler(topic: str, key: str, value: Any) -> None:
        try:
            env = value if isinstance(value, EventEnvelope) else EventEnvelope.model_validate(value)
            if not store.record_canonical_event(env):
                return
            await agent_vr.on_event(topic, key, env)
            await agent_ty.on_event(topic, key, env)
            await agent_ia.on_event(topic, key, env)
        except Exception as e:
            logger.error("Error in normalized driver state pipeline: %s", e)

    async def normalized_track_handler(topic: str, key: str, value: Any) -> None:
        try:
            env = value if isinstance(value, EventEnvelope) else EventEnvelope.model_validate(value)
            if not store.record_canonical_event(env):
                return
            await agent_ts.on_event(topic, key, env)
            await agent_ia.on_event(topic, key, env)
        except Exception as e:
            logger.error("Error in normalized track pipeline: %s", e)

    async def normalized_tyre_stints_handler(topic: str, key: str, value: Any) -> None:
        try:
            env = value if isinstance(value, EventEnvelope) else EventEnvelope.model_validate(value)
            if not store.record_canonical_event(env):
                return
            await agent_ty.on_event(topic, key, env)
            await agent_ia.on_event(topic, key, env)
        except Exception as e:
            logger.error("Error in normalized tyre stints pipeline: %s", e)

    async def dispatch_normalized(topic: str, key: str, envelope: EventEnvelope) -> None:
        """Send a canonical envelope through the same handlers used at runtime."""
        handlers = {
            NORMALISED_TOPICS["race_events"]: normalized_race_events_handler,
            NORMALISED_TOPICS["driver_laps"]: normalized_driver_laps_handler,
            NORMALISED_TOPICS["driver_state"]: normalized_driver_state_handler,
            NORMALISED_TOPICS["track_segments"]: normalized_track_handler,
            NORMALISED_TOPICS["tyre_stints"]: normalized_tyre_stints_handler,
        }
        handler = handlers.get(topic)
        if handler is None:
            raise ValueError(f"No normalized handler registered for topic {topic}")
        await handler(topic, key, envelope)

    if mode != "KAFKA":
        bus.subscribe(NORMALISED_TOPICS["race_events"], normalized_race_events_handler)
        bus.subscribe(NORMALISED_TOPICS["driver_laps"], normalized_driver_laps_handler)
        bus.subscribe(NORMALISED_TOPICS["driver_state"], normalized_driver_state_handler)
        bus.subscribe(NORMALISED_TOPICS["track_segments"], normalized_track_handler)
        bus.subscribe(NORMALISED_TOPICS["tyre_stints"], normalized_tyre_stints_handler)

    # 5. Agent findings subscribers: route findings to Fusion Engine (Agent 5) and StateStore
    async def agent_finding_handler(topic: str, key: str, value: Any) -> None:
        try:
            finding = value if isinstance(value, Finding) else Finding.model_validate(value)
            store.record_finding(finding)
            await agent_fu.on_finding(topic, key, finding)
            await agents_v2.on_finding(finding)  # schedules a run; never waits for an LLM
        except Exception as e:
            logger.error("Error processing agent finding: %s", e)

    for agent_topic in AGENT_TOPICS.values():
        bus.subscribe(agent_topic, agent_finding_handler)

    # 6. Intelligence subscribers: route fused assessments to StateStore
    async def intelligence_handler(topic: str, key: str, value: Any) -> None:
        try:
            assessment = value if isinstance(value, Assessment) else Assessment.model_validate(value)
            store.record_assessment(assessment)
        except Exception as e:
            logger.error("Error recording intelligence assessment: %s", e)

    bus.subscribe(INTELLIGENCE_TOPICS["driver_impact"], intelligence_handler)

    from pulse.stream.kafka_io import SequenceStamper

    stamper = SequenceStamper()

    async def publish_raw(topic: str, key: str, envelope: EventEnvelope) -> None:
        # D7: every produced event carries a per-(run, stream key) sequence number for gap detection.
        if mode == "KAFKA" and envelope.stream_seq is None:
            # numbered per (run, key, canonical topic): Kafka keeps that stream's order (see SequenceTracker)
            stream = f"{envelope.run.run_id}|{key}|{norm_topic_for_event(envelope.event_type)}"
            envelope = envelope.model_copy(update={"stream_seq": stamper.next(stream)})
        if mode == "KAFKA":
            # ingest_time_utc = when the event entered the pipeline (end-to-end latency is measured from it);
            # live data has no run offset, so its event clock is its own event time.
            clock = envelope.time.replay_clock_ms
            envelope = envelope.model_copy(update={"time": envelope.time.model_copy(update={
                "ingest_time_utc": datetime.now(UTC),
                "replay_clock_ms": clock if clock is not None else int(envelope.time.event_time_utc.timestamp() * 1000),
            })})
        await bus.publish(topic, key, envelope)

    processor = ReplayEventProcessor(normalizer, dispatch_normalized, publish_raw if mode == "KAFKA" else None)

    async def process_replay_event(envelope: EventEnvelope, *, publish: bool) -> None:
        # KAFKA playback goes raw -> Kafka -> normaliser (Flink, or the Python fallback) -> canonical
        # topics -> consumer. A seek rebuild is local-only so agent/fusion state is reconstructed
        # without producing duplicate raw or finding records.
        if mode == "KAFKA" and publish:
            await publish_raw(
                raw_topic_for_event(envelope.event_type),
                routing_key(
                    envelope.run.session_instance_id,
                    envelope.subject.driver_number,
                    envelope.subject.segment_id,
                ),
                envelope,
            )
            return
        if not publish:
            async with bus.local_only():
                await processor.process(envelope, publish=False)
            return
        await processor.process(envelope, publish=True)

    # Initial session state; in KAFKA mode the consumer's startup rebuild may then replace it with
    # the newest run found in Kafka (so this must happen first, not after the rebuild).
    store.switch_session(replay_controller.session_id, preserve_wal=bool(wal_path))

    # 7. In KAFKA mode, consume the canonical topics (at-most-once, gap detection, startup rebuild).
    from pulse.metrics import get_metrics

    metrics = get_metrics()
    kafka_consumer = None
    kafka_consumer_task: asyncio.Task | None = None
    if mode == "KAFKA":
        from pulse.contracts import Interpretation, Quality, SourceRef
        from pulse.stream.consumer import NormalisedStreamConsumer

        def _on_new_run(session_id: str, run_id: str, previous: str | None) -> None:
            if previous:
                store.retire_run(previous)
            if replay_controller.session_id != session_id:  # restore the session the log was recording
                replay_controller.session_id = session_id
                replay_controller._load_session_envelopes(session_id)
            store.switch_session(session_id)
            store.begin_run(run_id)
            normalizer.reset()

        async def _on_gap(env: EventEnvelope, lost: list[int], lap: int | None) -> None:
            """Lost events become MISSING_DATA evidence for SIA (never silent)."""
            dn = env.subject.driver_number
            logger.warning("Sequence gap: %d event(s) lost for %s driver %s (seq %s..%s)",
                           len(lost), env.run.session_instance_id, dn, lost[0], lost[-1])
            gap = EventEnvelope(
                event_id=f"gap-{env.run.run_id}-{dn if dn is not None else 'session'}-{lost[0]}-{lost[-1]}",
                event_type="MISSING_DATA",
                source=SourceRef(provider="PULSE_PIPELINE", adapter="kafka_sequence_tracker",
                                 source_record_id=f"seq-{lost[0]}-{lost[-1]}", capture_id=env.source.capture_id),
                run=env.run,
                session=env.session,
                time=env.time,
                subject=env.subject,
                payload={"missing_events": len(lost), "lost_seq": lost[:50], "lap": lap if lap is not None else 0},
                quality=Quality(interpretation=Interpretation.DERIVED),
            )
            await agent_ia.on_event(NORMALISED_TOPICS["race_events"], routing_key(env.run.session_instance_id, dn), gap)

        kafka_consumer = NormalisedStreamConsumer(
            broker,
            list(NORMALISED_TOPICS.values()),
            dispatch_normalized,
            group_id="pulse-backend-normalised-v3",
            current_session=lambda: replay_controller.session_id,
            is_run_retired=store.is_run_retired,
            is_paused=lambda: replay_controller.status == ReplayStatus.PAUSED,
            on_gap=_on_gap,
            on_new_run=_on_new_run,
            local_only=bus.local_only,
        )
        store.kafka_consumer = kafka_consumer

        def _producer_gauges():
            prod = broker.producer
            if prod is None:
                return
            yield "pulse_producer_in_flight", {}, float(prod.in_flight)
            for outcome in ("enqueued", "delivered", "failed"):
                yield "pulse_producer_records_total", {"outcome": outcome}, float(getattr(prod.stats, outcome))
            for q, v in zip(("0.5", "0.95"), _quantiles(list(prod.stats.latency_ms))):
                yield "pulse_producer_ack_latency_ms", {"quantile": q}, v

        metrics.add_gauge_source(_producer_gauges)
        kafka_consumer_task = asyncio.create_task(kafka_consumer.run())
        try:
            await asyncio.wait_for(kafka_consumer.ready.wait(), timeout=120.0)  # startup rebuild may take a while
        except asyncio.TimeoutError:
            logger.warning("Kafka consumer still rebuilding after 120 s; continuing startup")

    def _sia_gauges():
        counts: dict[str, int] = {}
        for v in agent_ia.get_all_verdicts():
            st = str(v.get("integrity_state") or "UNKNOWN")
            counts[st] = counts.get(st, 0) + 1
        for st, n in counts.items():
            yield "pulse_sia_decisions", {"state": st}, float(n)

    metrics.add_gauge_source(_sia_gauges)

    # 8. Initialize backend ReplayController and live SignalR ingestion service
    from pulse.stream.live_service import get_live_timing_service
    live_svc = get_live_timing_service()

    async def emit_live_envelope(envelope: EventEnvelope) -> None:
        await process_replay_event(envelope, publish=True)

    live_svc.set_emitter(emit_live_envelope)
    replay_controller.set_event_processor(process_replay_event)
    def _reset_all() -> None:
        normalizer.close_session(replay_controller.session_id)
        agents_v2.reset()

    replay_controller.set_reset_hook(_reset_all)
    replay_controller.add_session_close_hook(normalizer.close_session)
    replay_controller.add_session_close_hook(agent_fu.close_session)
    store.switch_session(replay_controller.session_id, preserve_wal=bool(wal_path))
    logger.info("Backend ReplayController initialized in READY state (session: %s).", replay_controller.session_id)

    analyst = None
    if settings.analyst_enabled:  # off by default: then nothing analyst-related is created or runs
        from pulse.analyst.service import AnalystService

        analyst = AnalystService(audit_dir=settings.analyst_audit_dir, log_prompts=settings.analyst_log_prompts,
                                 store_provider=get_state_store)
        logger.info("Race Analyst enabled (audit: %s).", settings.analyst_audit_dir)
    app.state.analyst = analyst

    yield

    if analyst is not None:
        await analyst.close()
        app.state.analyst = None

    # Teardown
    logger.info("Shutting down PULSE Race Intelligence Engine...")
    live_svc.set_emitter(None)
    await live_svc.stop()
    replay_controller.set_event_processor(None)
    replay_controller.set_reset_hook(None)
    replay_controller.remove_session_close_hook(agent_fu.close_session)
    replay_controller.remove_session_close_hook(normalizer.close_session)
    if kafka_consumer_task:
        kafka_consumer_task.cancel()
        try:
            await kafka_consumer_task
        except asyncio.CancelledError:
            pass
        except Exception as e:  # the task died earlier; its error is already logged and on /api/health
            logger.warning("Kafka consumer task had failed: %s", e)
    if replay_controller.status == ReplayStatus.RUNNING:
        replay_controller.pause()
    if runner.status == RunStatus.RUNNING:
        runner.pause()
    agents_v2.reset()
    agent_ia.close()
    await broker.stop()
    logger.info("Shutdown complete.")


def create_app() -> FastAPI:
    settings = get_settings()
    settings.validate_security_posture()
    app = FastAPI(
        title="PULSE Race Intelligence API",
        description="F1 Event Consequence Engine with Specialist Agents, Flink Stream Normalization & SIA Integrity Engine",
        version="0.1.0",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type", "X-PULSE-API-Key", "Last-Event-ID"],
    )

    app.include_router(api_router)
    app.include_router(integrity_router)
    from pulse.analyst.api import analyst_error_handler, analyst_router
    from pulse.analyst.service import AnalystError
    from pulse.llm.api import llm_router

    app.include_router(llm_router)
    app.include_router(analyst_router)
    app.add_exception_handler(AnalystError, analyst_error_handler)

    @app.get("/")
    async def root():
        return {
            "name": "PULSE Race Intelligence API",
            "version": "0.1.0",
            "status": "ONLINE",
            "docs_url": "/docs",
            "sse_stream_url": "/api/stream",
        }

    return app


app = create_app()

if __name__ == "__main__":
    import uvicorn
    s = get_settings()
    s.validate_security_posture()
    uvicorn.run(
        "pulse.main:app",
        host=s.host,
        port=s.port,
        reload=(s.is_local_dev_env and not s.is_non_loopback_host),
    )
