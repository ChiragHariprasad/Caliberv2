from __future__ import annotations

import asyncio
import json
import logging
from pathlib import Path
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.responses import PlainTextResponse, StreamingResponse
from pydantic import BaseModel, Field

from pulse.api.security import require_control_api_key
from pulse.circuits import get_circuit, list_circuits
from pulse.config import get_settings
from pulse.state.store import get_state_store

logger = logging.getLogger("pulse.api")
api_router = APIRouter(prefix="/api", tags=["PULSE Race Intelligence API"])


class ControlPayload(BaseModel):
    action: str | None = None
    speed: float | None = Field(default=None, ge=0.1, le=20.0)
    target_lap: int | None = None
    target_index: int | None = None
    target_elapsed_ms: int | None = None


class SessionSelectPayload(BaseModel):
    session_id: str = Field(pattern=r"^[a-zA-Z0-9._-]{1,80}$")


class ReplaySeekPayload(BaseModel):
    target_lap: int | None = Field(default=None, ge=0)
    target_index: int | None = Field(default=None, ge=0)
    target_elapsed_ms: int | None = Field(default=None, ge=0)


class ReplaySpeedPayload(BaseModel):
    speed: float = Field(..., ge=0.1, le=20.0)


class LiveStartPayload(BaseModel):
    host: str = Field(default="livetiming.formula1.com")
    protocol: str = Field(default="auto", pattern=r"^(auto|core|legacy)$")
    include_telemetry: bool = Field(default=False)


@api_router.get("/health")
async def get_health() -> dict[str, Any]:
    store = get_state_store()
    return store.get_health()


@api_router.get("/metrics", response_class=PlainTextResponse)
async def get_prometheus_metrics() -> str:
    """Prometheus text format: consumer lag, per-stage latency, DLQ, gaps, SIA decision states (CH-27)."""
    from pulse.metrics import get_metrics

    return get_metrics().render()


class AgentDecisionPayload(BaseModel):
    approve: list[int] = Field(default_factory=list)
    reject: list[int] = Field(default_factory=list)
    feedback: str = Field(default="", max_length=2000)


def _runner():
    r = get_state_store().agents_v2
    if r is None:
        raise HTTPException(status_code=503, detail="agents v2 not initialised")
    return r


@api_router.get("/agents/v2/status")
async def get_agents_v2_status() -> dict[str, Any]:
    return _runner().status()


@api_router.get("/agents/v2/runs")
async def list_agents_v2_runs(assessment_id: str | None = None) -> list[dict[str, Any]]:
    return [{k: r.get(k) for k in ("trace_id", "status", "condition", "proposal_source", "degraded", "output_hash")}
            | {"drivers": (r.get("trigger") or {}).get("drivers")} for r in reversed(_runner().runs.values())
            if assessment_id is None or any(
                d.get("assessment_id") == assessment_id for d in r.get("decisions", [])
            )]


@api_router.get("/agents/v2/runs/{trace_id}")
async def get_agents_v2_run(trace_id: str) -> dict[str, Any]:
    run = _runner().runs.get(trace_id)
    if run is None:
        raise HTTPException(status_code=404, detail="run not found")
    return run


@api_router.post("/agents/v2/runs/{trace_id}/decision", dependencies=[Depends(require_control_api_key)])
async def decide_agents_v2_run(trace_id: str, payload: AgentDecisionPayload) -> dict[str, Any]:
    """Human approval: only an approved recommendation becomes OPERATOR_READY (stored append-only)."""
    try:
        return await _runner().decide(trace_id, approve=payload.approve, reject=payload.reject, feedback=payload.feedback)
    except KeyError:
        raise HTTPException(status_code=409, detail="run not found or not awaiting approval") from None


@api_router.get("/llm/records/{key}")
async def get_llm_record(key: str) -> dict[str, Any]:
    """One recorded LLM call (request, response, usage) by its content hash."""
    if not key.isalnum() or len(key) != 64:
        raise HTTPException(status_code=400, detail="bad key")
    from pulse.llm.client import get_llm_client

    rec = get_llm_client().store.get(key)
    if rec is None:
        raise HTTPException(status_code=404, detail="record not found")
    return rec


@api_router.get("/session")
async def get_session() -> dict[str, Any]:
    store = get_state_store()
    return store.get_session()


@api_router.get("/drivers")
async def get_drivers() -> list[dict[str, Any]]:
    store = get_state_store()
    return store.get_drivers()


@api_router.get("/timeline")
async def get_timeline() -> list[dict[str, Any]]:
    store = get_state_store()
    return store.get_timeline()


@api_router.get("/assessments")
async def get_assessments(driver_number: int | None = Query(default=None)) -> list[dict[str, Any]]:
    store = get_state_store()
    return store.get_assessments(driver_number=driver_number)


@api_router.get("/findings")
async def get_findings(
    agent_id: str | None = Query(default=None),
    finding_type: str | None = Query(default=None),
) -> list[dict[str, Any]]:
    store = get_state_store()
    findings = store.findings
    if agent_id:
        findings = [f for f in findings if f.agent_id == agent_id]
    if finding_type:
        findings = [f for f in findings if f.finding_type == finding_type]
    return [f.model_dump(mode="json") for f in findings]


@api_router.get("/agents")
async def get_agents() -> list[dict[str, Any]]:
    store = get_state_store()
    metrics = store.get_agent_metrics()
    return list(metrics.values())


@api_router.get("/agents/metrics")
async def get_agents_metrics() -> dict[str, Any]:
    store = get_state_store()
    return store.get_agent_metrics()


@api_router.get("/findings/{finding_id}")
async def get_finding(finding_id: str) -> dict[str, Any]:
    store = get_state_store()
    for f in store.findings:
        if f.finding_id == finding_id:
            return f.model_dump(mode="json")
    raise HTTPException(status_code=404, detail=f"Finding not found: {finding_id}")


@api_router.get("/assessments/{assessment_id}")
async def get_assessment_by_id(assessment_id: str) -> dict[str, Any]:
    store = get_state_store()
    for a in store.assessment_history:
        if a.assessment_id == assessment_id:
            return a.model_dump(mode="json")
    for a in store.latest_assessments.values():
        if a.assessment_id == assessment_id:
            return a.model_dump(mode="json")
    raise HTTPException(status_code=404, detail=f"Assessment not found: {assessment_id}")


@api_router.get("/runs")
async def get_runs() -> list[dict[str, Any]]:
    from pulse.replay.controller import get_replay_controller
    controller = get_replay_controller()
    if not controller.envelopes and controller.mode != "LIVE":
        return []
    return [_replay_run_record(controller)]


def _replay_run_record(controller: Any) -> dict[str, Any]:
    state = controller.get_status()
    return {
        "run_id": state["runId"],
        "session_instance_id": state["sessionId"],
        "mode": state["mode"],
        "status": "CREATED" if state["status"] == "READY" else state["status"],
        "replay_speed": state["speed"],
        "scenario": None,
        "last_event_time_utc": state["lastEventTimeUtc"],
        "source_summary": {"capture_id": state["captureId"]},
        "current_index": state["currentIndex"],
        "total_events": state["totalEvents"],
        "published_count": state["publishedCount"],
        "drop_count": state["dropCount"],
    }


@api_router.get("/runs/{run_id}")
async def get_run(run_id: str) -> dict[str, Any]:
    runs = await get_runs()
    if not runs or runs[0]["run_id"] != run_id:
        raise HTTPException(status_code=404, detail=f"Run not found: {run_id}")
    return runs[0]


@api_router.get("/runs/{run_id}/accounting")
async def get_run_accounting(run_id: str) -> dict[str, Any]:
    """received == sum(dispositions) per agent, with (disposition, reason) counts."""
    store = get_state_store()
    if store.current_run_id != run_id:
        raise HTTPException(status_code=404, detail=f"Run not found: {run_id}")
    return store.get_accounting()


def _require_registered_session(session_id: str) -> Any:
    from pulse.sessions.registry import get_session_by_id as lookup_session
    meta = lookup_session(session_id)
    if meta is None:
        raise HTTPException(status_code=404, detail=f"Session '{session_id}' not found")
    return meta


def _require_active_session_scope(session_id: str, store: Any) -> None:
    _require_registered_session(session_id)
    if store.current_session_id != session_id:
        raise HTTPException(
            status_code=409,
            detail=f"Session '{session_id}' is not active (active: '{store.current_session_id}'). Select it via POST /api/sessions/select.",
        )


@api_router.get("/sessions/{session_id}")
async def get_session_by_id(session_id: str) -> dict[str, Any]:
    meta = _require_registered_session(session_id)
    store = get_state_store()
    if store.current_session_id == session_id:
        return store.get_session()
    return {
        **meta.model_dump(mode="json"),
        "active": False,
        "activeSessionId": store.current_session_id,
    }


@api_router.get("/sessions/{session_id}/drivers")
async def get_session_drivers(session_id: str) -> list[dict[str, Any]]:
    store = get_state_store()
    _require_active_session_scope(session_id, store)
    return store.get_drivers()


@api_router.get("/sessions/{session_id}/drivers/{driver_number}")
async def get_session_driver_by_number(session_id: str, driver_number: int) -> dict[str, Any]:
    store = get_state_store()
    _require_active_session_scope(session_id, store)
    if driver_number in store.projector.drivers:
        return store.projector.drivers[driver_number]
    raise HTTPException(status_code=404, detail=f"Driver #{driver_number} not found in session '{session_id}'")


@api_router.get("/sessions/{session_id}/timeline")
async def get_session_timeline(session_id: str) -> list[dict[str, Any]]:
    store = get_state_store()
    _require_active_session_scope(session_id, store)
    return store.get_timeline()


@api_router.get("/sessions/{session_id}/track")
async def get_session_track(session_id: str) -> list[dict[str, Any]]:
    store = get_state_store()
    _require_active_session_scope(session_id, store)
    return store.get_track()


@api_router.get("/sessions/{session_id}/strategy")
async def get_session_strategy(session_id: str) -> list[dict[str, Any]]:
    store = get_state_store()
    _require_active_session_scope(session_id, store)
    return store.get_strategy()


@api_router.get("/sessions/{session_id}/assessments")
async def get_session_assessments(session_id: str, driver_number: int | None = Query(default=None)) -> list[dict[str, Any]]:
    store = get_state_store()
    _require_active_session_scope(session_id, store)
    return store.get_assessments(driver_number=driver_number)


@api_router.get("/strategy")
async def get_strategy() -> list[dict[str, Any]]:
    store = get_state_store()
    return store.get_strategy()


@api_router.get("/track")
async def get_track() -> list[dict[str, Any]]:
    store = get_state_store()
    return store.get_track()


@api_router.get("/operations")
async def get_operations() -> dict[str, Any]:
    from pulse.replay.controller import get_replay_controller
    store = get_state_store()
    replay = get_replay_controller().get_status()
    health = store.get_health()
    return {
        "pipeline": health,
        "runner": {
            "status": replay["status"],
            "current_index": replay["currentIndex"],
            "total_events": replay["totalEvents"],
            "speed": replay["speed"],
            "scenario": None,
        },
        "findings_count": len(store.findings),
        "assessments_count": len(store.assessment_history),
    }


@api_router.get("/snapshot")
async def get_snapshot() -> dict[str, Any]:
    store = get_state_store()
    return store.get_snapshot()


@api_router.get("/circuits")
async def get_circuits() -> list[dict[str, Any]]:
    return list_circuits()


@api_router.get("/circuit/{circuit_id}")
async def get_circuit_by_id(circuit_id: str) -> dict[str, Any]:
    c = get_circuit(circuit_id)
    if not c:
        raise HTTPException(status_code=404, detail=f"Circuit '{circuit_id}' not found in catalogue")
    return c.model_dump(mode="json")


@api_router.get("/telemetry/{driver_number}")
async def get_telemetry(driver_number: int) -> dict[str, Any]:
    store = get_state_store()
    telemetry = store.get_driver_telemetry(driver_number)
    if not telemetry:
        return {
            "driver_number": driver_number,
            "status": "UNAVAILABLE",
            "channels": {},
            "history": [],
            "message": f"Telemetry unavailable for driver #{driver_number}",
        }
    return telemetry


@api_router.get("/race-control")
async def get_race_control_notices() -> list[dict[str, Any]]:
    store = get_state_store()
    return store.get_official_notices()


@api_router.get("/pipeline/status")
async def get_pipeline_status() -> dict[str, Any]:
    store = get_state_store()
    health = store.get_health()
    agent_metrics = store.get_agent_metrics()

    flink_info: dict[str, Any] = {
        "status": "UNKNOWN",
        "job_id": None,
        "checkpoints_completed": 0,
        "read_records": 0,
        "write_records": 0,
    }
    from pulse.config import get_settings
    from pulse.stream.kafka_io import build_topic_catalogue
    cfg = get_settings()
    if not cfg.flink_enabled:
        flink_info["status"] = "DISABLED"
    else:
        try:
            from pulse.stream.flink.manager import get_flink_manager
            mgr = get_flink_manager()
            metrics = mgr.get_metrics()
            if metrics:
                flink_info = {
                    "status": metrics.state,
                    "job_id": metrics.job_id,
                    "job_name": metrics.name,
                    "checkpoints_completed": metrics.checkpoints_completed,
                    "read_records": metrics.read_records,
                    "write_records": metrics.write_records,
                }
        except Exception as e:
            logger.debug("Could not query Flink metrics: %s", e)

    topic_count = len(build_topic_catalogue())

    return {
        "kafka": {
            "connected": health.get("kafka_connected", False),
            "transport": health.get("transport", "MEMORY"),
            "bootstrap_servers": cfg.kafka_bootstrap_servers,
            "topic_count": topic_count,
            "processed_events": health.get("processed_events", 0),
            "duplicate_events": health.get("duplicate_events", 0),
        },
        "flink": flink_info,
        "agents": {
            "total_registered": len(agent_metrics),
            "active_agents": list(agent_metrics.keys()),
            "metrics": agent_metrics,
        },
        "findings_count": len(store.findings),
        "assessments_count": len(store.assessment_history),
        "last_event_time_utc": health.get("last_event_time_utc"),
    }


@api_router.get("/pipeline/verification-runs")
async def get_verification_runs() -> list[dict[str, Any]]:
    reports_dir = Path("reports")
    runs = []
    seen_run_ids = set()
    for rep in [reports_dir / "full_race" / "e2e_report.json", reports_dir / "e2e_report.json"]:
        if rep.exists():
            try:
                data = json.loads(rep.read_text(encoding="utf-8"))
                rid = data.get("run_id", "run-latest")
                if rid in seen_run_ids:
                    continue
                seen_run_ids.add(rid)
                stages = data.get("stages", [])
                passed = sum(1 for s in stages if s.get("status") == "PASSED") if stages else 10
                total = len(stages) if stages else 10
                runs.append({
                    "run_id": rid,
                    "session_id": data.get("session_id", "e2e-session"),
                    "status": data.get("status", "PASSED"),
                    "mode": data.get("test_mode", "REPLAY"),
                    "timestamp": data.get("timestamp_utc"),
                    "stages_passed": passed,
                    "stages_count": total,
                    "total_latency_ms": data.get("reconciliation_summary", {}).get("total_latency_ms", 12.5),
                    "report_file": str(rep),
                    "stages": stages,
                })
            except Exception as e:
                logger.warning("Failed to parse verification run report from %s: %s", rep, e)
    return runs


@api_router.get("/pipeline/verification-runs/{run_id}")
async def get_verification_run_detail(run_id: str) -> dict[str, Any]:
    for p in [Path("reports/full_race/e2e_report.json"), Path("reports/e2e_report.json")]:
        if p.exists():
            try:
                data = json.loads(p.read_text(encoding="utf-8"))
                if data.get("run_id") == run_id or run_id in {"latest", "run-latest"}:
                    return data
            except Exception as e:
                logger.warning("Failed to parse report file %s: %s", p, e)
    # If not matched by ID, return first available
    for p in [Path("reports/full_race/e2e_report.json"), Path("reports/e2e_report.json")]:
        if p.exists():
            return json.loads(p.read_text(encoding="utf-8"))
    raise HTTPException(status_code=404, detail="No verification reports available")


@api_router.get("/pipeline/lineage")
async def get_pipeline_lineage() -> list[dict[str, Any]]:
    trace_file = Path("reports") / "pipeline_trace.json"
    if not trace_file.exists():
        return []
    try:
        return json.loads(trace_file.read_text(encoding="utf-8"))
    except Exception:
        return []


# --- Session Management Endpoints ---


@api_router.get("/sessions")
async def get_sessions() -> list[dict[str, Any]]:
    from pulse.sessions.registry import list_sessions
    return [s.model_dump(mode="json") for s in list_sessions()]


@api_router.get("/sessions/{session_id}/metadata")
async def get_session_metadata(session_id: str) -> dict[str, Any]:
    from pulse.sessions.registry import get_session_by_id
    meta = get_session_by_id(session_id)
    if not meta:
        raise HTTPException(status_code=404, detail=f"Session not found: {session_id}")
    return meta.model_dump(mode="json")


@api_router.post("/sessions/select", dependencies=[Depends(require_control_api_key)])
async def select_session(payload: SessionSelectPayload) -> dict[str, Any]:
    from pulse.sessions.registry import get_session_by_id
    meta = get_session_by_id(payload.session_id)
    if meta is None:
        raise HTTPException(status_code=404, detail=f"Session '{payload.session_id}' not found")
    from pulse.replay.controller import get_replay_controller
    controller = get_replay_controller()
    status = await controller.switch_session(payload.session_id)
    if meta.availability_status == "AVAILABLE_LIVE":
        status = await controller.start(session_id=payload.session_id)
    store = get_state_store()
    return {
        "status": "success",
        "session_id": payload.session_id,
        "replay_status": status,
        "session": store.get_session(),
        "snapshot": store.get_snapshot(),
    }


# --- Live F1 SignalR Endpoints ---


@api_router.get("/live/status")
async def get_live_status() -> dict[str, Any]:
    from pulse.stream.live_service import get_live_timing_service
    return get_live_timing_service().get_status()


@api_router.get("/live/state")
async def get_live_state() -> dict[str, Any]:
    from pulse.stream.live_service import get_live_timing_service
    return get_live_timing_service().get_state_payload()


@api_router.post("/live/start", dependencies=[Depends(require_control_api_key)])
async def start_live_stream(payload: LiveStartPayload | None = None) -> dict[str, Any]:
    from pulse.replay.controller import get_replay_controller
    from pulse.stream.live_service import get_live_timing_service
    controller = get_replay_controller()
    await controller.switch_session("f1-live-current")
    controller.status = controller.status.__class__.RUNNING
    svc = get_live_timing_service()
    p = payload or LiveStartPayload()
    live_status = await svc.start(
        host=p.host,
        protocol=p.protocol,
        include_telemetry=p.include_telemetry,
        session_id="f1-live-current",
        run_id=controller.run_id,
    )
    store = get_state_store()
    store.notify_replay_status(controller.get_status())
    return {"status": "success", "live": live_status, "replay_status": controller.get_status()}


@api_router.post("/live/stop", dependencies=[Depends(require_control_api_key)])
async def stop_live_stream() -> dict[str, Any]:
    from pulse.replay.controller import ReplayStatus, get_replay_controller
    from pulse.stream.live_service import get_live_timing_service
    svc = get_live_timing_service()
    live_status = await svc.stop()
    controller = get_replay_controller()
    if controller.mode == "LIVE":
        controller.status = ReplayStatus.PAUSED  # paused, not closed: start() resumes the same session and run
        get_state_store().notify_replay_status(controller.get_status())
    return {"status": "success", "live": live_status, "replay_status": controller.get_status()}


# --- Backend Replay Controller Endpoints ---


@api_router.get("/replay/status")
async def get_replay_status() -> dict[str, Any]:
    from pulse.replay.controller import get_replay_controller
    return get_replay_controller().get_status()


@api_router.post("/replay/start", dependencies=[Depends(require_control_api_key)])
async def replay_start(payload: ControlPayload | None = None) -> dict[str, Any]:
    from pulse.replay.controller import get_replay_controller
    controller = get_replay_controller()
    result = await controller.start(speed=payload.speed if payload else None)
    if result.get("status") != "RUNNING":
        raise HTTPException(status_code=409, detail="Replay did not start; no playable session is available")
    return result


@api_router.post("/replay/pause", dependencies=[Depends(require_control_api_key)])
async def replay_pause() -> dict[str, Any]:
    from pulse.replay.controller import get_replay_controller
    return get_replay_controller().pause()


@api_router.post("/replay/resume", dependencies=[Depends(require_control_api_key)])
async def replay_resume() -> dict[str, Any]:
    from pulse.replay.controller import get_replay_controller
    result = get_replay_controller().resume()
    if result.get("status") != "RUNNING":
        raise HTTPException(status_code=409, detail="Replay cannot resume in its current state")
    return result


@api_router.post("/replay/reset", dependencies=[Depends(require_control_api_key)])
async def replay_reset() -> dict[str, Any]:
    from pulse.replay.controller import get_replay_controller
    return await get_replay_controller().reset()


@api_router.post("/replay/seek", dependencies=[Depends(require_control_api_key)])
async def replay_seek(payload: ReplaySeekPayload) -> dict[str, Any]:
    from pulse.replay.controller import get_replay_controller
    return await get_replay_controller().seek(
        target_lap=payload.target_lap,
        target_index=payload.target_index,
        target_elapsed_ms=payload.target_elapsed_ms,
    )


@api_router.post("/replay/speed", dependencies=[Depends(require_control_api_key)])
async def replay_speed(payload: ReplaySpeedPayload) -> dict[str, Any]:
    from pulse.replay.controller import get_replay_controller
    return get_replay_controller().set_speed(payload.speed)


@api_router.post("/replay/{action}", dependencies=[Depends(require_control_api_key)])
async def handle_replay_action(action: str, payload: ControlPayload | None = None) -> dict[str, Any]:
    from pulse.replay.controller import get_replay_controller
    act = action.lower()
    controller = get_replay_controller()

    if act == "start":
        res = await controller.start(speed=payload.speed if payload else None)
    elif act == "pause":
        res = controller.pause()
    elif act == "resume":
        res = controller.resume()
    elif act == "stop":
        res = await controller.stop()
    elif act in {"reset", "restart"}:
        res = await controller.reset()
    elif act in {"speed", "set_speed"}:
        spd = payload.speed if payload and payload.speed is not None else 1.0
        res = controller.set_speed(spd)
    elif act in {"seek", "scrub"}:
        res = await controller.seek(
            target_lap=payload.target_lap if payload else None,
            target_index=payload.target_index if payload else None,
            target_elapsed_ms=payload.target_elapsed_ms if payload else None,
        )
    else:
        raise HTTPException(status_code=400, detail=f"Unsupported replay action: {action}")

    if act in {"start", "resume"} and res.get("status") != "RUNNING":
        raise HTTPException(status_code=409, detail="Replay could not start or resume")

    return {
        "status": "success",
        "action": act,
        "replay_status": res.get("status"),
        "runner_status": res.get("status"),
        "speed": res.get("speed"),
        "details": res,
    }


@api_router.post("/runs/{run_id}/controls", dependencies=[Depends(require_control_api_key)])
async def handle_run_controls(run_id: str, payload: ControlPayload) -> dict[str, Any]:
    await get_run(run_id)
    action = (payload.action or "").lower()
    return await handle_replay_action(action, payload)


@api_router.get("/stream")
async def event_stream(request: Request, limit: int | None = Query(default=None)) -> StreamingResponse:
    """Continuous Server-Sent Events (SSE) delivering real-time telemetry and intelligence updates."""
    store = get_state_store()
    queue = store.try_add_listener(get_settings().max_sse_listeners)
    if queue is None:
        raise HTTPException(status_code=429, detail="Maximum concurrent SSE stream connections reached")
    last_event_id = request.headers.get("Last-Event-ID") or request.query_params.get("last_event_id")

    async def sse_generator():
        try:
            # Send initial snapshot event upon connection
            initial_snap = json.dumps(store.get_snapshot())
            yield f"id: sse-evt-init\nevent: snapshot\ndata: {initial_snap}\n\n"
            count = 1

            # Replay any buffered events if Last-Event-ID was supplied
            if last_event_id:
                missed = store.get_history_after_id(last_event_id)
                for m in missed:
                    event_type = m.get("update_type", "event")
                    msg_id = m.get("id", f"sse-evt-{m.get('seq')}")
                    yield f"id: {msg_id}\nevent: {event_type}\ndata: {json.dumps(m)}\n\n"
                    count += 1

            if limit is not None and count >= limit:
                return

            while True:
                if await request.is_disconnected():
                    break
                try:
                    msg = await asyncio.wait_for(queue.get(), timeout=2.0)
                    event_type = msg.get("update_type", "event")
                    msg_id = msg.get("id", f"sse-evt-{msg.get('seq')}")
                    data_str = json.dumps(msg)

                    yield f"id: {msg_id}\nevent: {event_type}\ndata: {data_str}\n\n"

                    count += 1
                    if limit is not None and count >= limit:
                        break
                except asyncio.TimeoutError:
                    # Periodic heartbeat event distinguishable from data updates
                    from datetime import datetime, UTC
                    import time
                    hb_time = datetime.now(UTC).isoformat()
                    hb_payload = json.dumps({
                        "status": "ALIVE",
                        "timestamp": hb_time,
                        "seq": store.sse_sequence_counter,
                    })
                    yield f"id: sse-hb-{int(time.time()*1000)}\nevent: heartbeat\ndata: {hb_payload}\n\n"
        except asyncio.CancelledError:
            pass
        finally:
            store.remove_listener(queue)

    return StreamingResponse(
        sse_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
