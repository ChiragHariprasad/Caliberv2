"""/api/analyst: threads, questions, executions, SSE lifecycle events, cancel, health, usage.

PULSE_ANALYST_ENABLED=false (the default) → every endpoint answers 503 and nothing analyst-related runs.
Only lifecycle/plan/tool events stream live; the answer is delivered only after validation.
"""
from __future__ import annotations

import asyncio
import json
import time
import uuid
from typing import Any

from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from pulse.analyst.domain.subject import SubjectRef
from pulse.analyst.service import TERMINAL_STATUS, AnalystError, AnalystService
from pulse.api.security import require_control_api_key

MAX_BODY_BYTES = 8_192
MAX_SSE_STREAMS = 64  # open event streams across all clients; each is a polling coroutine



def _err(status: int, code: str, message: str) -> JSONResponse:
    return JSONResponse(status_code=status, content={"error": code, "message": message, "trace_id": "tr-" + uuid.uuid4().hex[:12]})


def service(request: Request) -> AnalystService:
    from pulse.config import get_settings

    svc = getattr(request.app.state, "analyst", None)
    if not get_settings().analyst_enabled or svc is None:
        raise AnalystError(503, "ANALYST_DISABLED", "The Race Analyst is off. Set PULSE_ANALYST_ENABLED=true and restart.")
    return svc


analyst_router = APIRouter(prefix="/api/analyst", tags=["analyst"], dependencies=[Depends(service)])  # 503 first


def control_key(request: Request) -> None:
    """The app's control-key rule, with the analyst's structured error shape."""
    from fastapi import HTTPException

    try:
        require_control_api_key(request)
    except HTTPException as e:
        raise AnalystError(e.status_code, "UNAUTHORIZED", str(e.detail)) from None


async def read_body(request: Request, model: type[BaseModel]) -> Any:
    """Read at most MAX_BODY_BYTES whatever Content-Length says (chunked bodies included), then validate."""
    cl = request.headers.get("content-length")
    if cl and cl.isdigit() and int(cl) > MAX_BODY_BYTES:
        raise AnalystError(413, "REQUEST_TOO_LARGE", f"request body over {MAX_BODY_BYTES} bytes")
    buf = bytearray()
    async for chunk in request.stream():
        buf += chunk
        if len(buf) > MAX_BODY_BYTES:
            raise AnalystError(413, "REQUEST_TOO_LARGE", f"request body over {MAX_BODY_BYTES} bytes")
    try:
        return model.model_validate_json(bytes(buf) or b"{}")
    except ValidationError as e:
        errs = [{"loc": list(x["loc"]), "msg": x["msg"]} for x in e.errors(include_url=False, include_input=False)][:10]
        raise AnalystError(422, "INVALID_REQUEST", json.dumps(errs)) from None


async def analyst_error_handler(_: Request, exc: AnalystError) -> JSONResponse:
    return _err(exc.status, exc.code, exc.message)


class MessageIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    question: str = Field(min_length=1, max_length=1000)
    as_of_lap: int | None = Field(default=None, ge=1, le=200)
    subject: SubjectRef | None = None


@analyst_router.get("/health")
async def analyst_health(svc: AnalystService = Depends(service)) -> dict[str, Any]:
    from pulse.llm.router import get_llm_router

    engine, _ = svc.engine()
    return {"status": "ENABLED", "engine": engine.name, "llm": get_llm_router().health(),
            "running": len(svc.tasks), "stored_executions": len(svc.store.executions), "threads": len(svc.store.threads)}


@analyst_router.get("/usage")
async def analyst_usage(svc: AnalystService = Depends(service)) -> dict[str, Any]:
    from pulse.llm.router import get_llm_router

    recs = list(svc.store.executions.values())
    by_status: dict[str, int] = {}
    for r in recs:
        by_status[r.status] = by_status.get(r.status, 0) + 1
    return {"executions": len(recs), "by_status": by_status, "llm": get_llm_router().usage.summary()}


@analyst_router.post("/threads", dependencies=[Depends(control_key)])
async def create_thread(request: Request, svc: AnalystService = Depends(service)) -> dict[str, Any]:
    svc.check_rate(request.client.host if request.client else "unknown")
    return svc.create_thread().public()


@analyst_router.get("/threads/{thread_id}")
async def get_thread(thread_id: str, svc: AnalystService = Depends(service)) -> dict[str, Any]:
    return svc.thread(thread_id).public()


@analyst_router.post("/threads/{thread_id}/messages", dependencies=[Depends(control_key)], status_code=202)
async def post_message(thread_id: str, request: Request, svc: AnalystService = Depends(service)) -> dict[str, Any]:
    body: MessageIn = await read_body(request, MessageIn)
    svc.check_rate(request.client.host if request.client else "unknown")
    rec = svc.submit(svc.thread(thread_id), body.question.strip(), body.as_of_lap, body.subject)
    return {"execution_id": rec.execution_id, "thread_id": thread_id, "status": rec.status}


@analyst_router.get("/executions/{execution_id}")
async def get_execution(execution_id: str, svc: AnalystService = Depends(service)) -> dict[str, Any]:
    return svc.execution(execution_id).public()


@analyst_router.get("/executions/{execution_id}/plan")
async def get_plan(execution_id: str, svc: AnalystService = Depends(service)) -> dict[str, Any]:
    r = svc.execution(execution_id)
    return {"execution_id": execution_id, "plan_id": r.plan_id, "plan": r.plan, "intent": r.intent, "entities": r.entities}


@analyst_router.get("/executions/{execution_id}/tools")
async def get_tools(execution_id: str, svc: AnalystService = Depends(service)) -> dict[str, Any]:
    r = svc.execution(execution_id)
    return {"execution_id": execution_id, "tool_calls": r.tool_calls}


@analyst_router.get("/executions/{execution_id}/evidence/{ref_id}")
async def get_evidence(execution_id: str, ref_id: str, svc: AnalystService = Depends(service)) -> dict[str, Any]:
    """The evidence drawer: the full canonical ref (fields, SIA status, provenance) as the tool returned it."""
    r = svc.execution(execution_id)
    for res in r.trace:
        for ref in res.evidence_refs:
            if ref.ref_id == ref_id:
                return {"execution_id": execution_id, "tool_id": res.tool_id, "ref": ref.model_dump(mode="json")}
    raise AnalystError(404, "REF_NOT_IN_EXECUTION", "that evidence ref was not returned by any tool in this execution")


@analyst_router.post("/executions/{execution_id}/cancel", dependencies=[Depends(control_key)])
async def cancel_execution(execution_id: str, svc: AnalystService = Depends(service)) -> dict[str, Any]:
    r = svc.cancel(execution_id)
    return {"execution_id": execution_id, "status": r.status, "cancel_requested": r.status not in TERMINAL_STATUS}


@analyst_router.get("/executions/{execution_id}/events")
async def execution_events(execution_id: str, request: Request, svc: AnalystService = Depends(service)) -> StreamingResponse:
    rec = svc.execution(execution_id)
    limit_s = 600.0  # a queued execution may wait behind others; the stream ends when it finishes or the client leaves
    now = time.monotonic()
    for k in [k for k, t0 in svc.streams.items() if now - t0 > limit_s + 5]:
        del svc.streams[k]  # a stream whose generator never ran (client gone before the first byte) cannot leak a slot
    if len(svc.streams) >= MAX_SSE_STREAMS:
        raise AnalystError(429, "TOO_MANY_STREAMS", f"at most {MAX_SSE_STREAMS} open event streams; poll the execution instead")
    token = object()
    svc.streams[token] = now

    async def gen():
        try:
            async for chunk in _events(rec, request, limit_s):
                yield chunk
        finally:
            svc.streams.pop(token, None)

    return StreamingResponse(gen(), media_type="text/event-stream", headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


async def _events(rec, request: Request, limit_s: float):
    sent, waited = 0, 0.0
    while True:
        while sent < len(rec.events):  # events appended while suspended at a yield go out next round
            ev = rec.events[sent]
            sent += 1
            yield f"id: {ev['seq']}\nevent: {ev['type']}\ndata: {json.dumps(ev, default=str)}\n\n"
        if rec.status in TERMINAL_STATUS:  # the answer only after validation, as one final event
            yield f"event: result\ndata: {json.dumps(rec.public(), default=str)}\n\n"
            return
        if waited > limit_s or await request.is_disconnected():
            return
        await asyncio.sleep(0.1)
        waited += 0.1
