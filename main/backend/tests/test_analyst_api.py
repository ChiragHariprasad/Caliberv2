"""Phase 8.6: /api/analyst contract, flag-off 503, flag-off byte-identical PULSE output, SSE ordering, cancel, audit,
request limits and session isolation. Runs the real app lifespan over a Las Vegas replay prefix (MEMORY transport)."""
from __future__ import annotations

import asyncio
import hashlib
import json
import re
from pathlib import Path

import httpx
import pytest

SESSION = "f1-2023-las-vegas"
N_EVENTS = 4000


def _fingerprint(store, integrity) -> str:
    parts = [
        # finding ids hash the (random) run id, so compare each finding's type and full result, in order
        [(f.finding_type, json.dumps(f.result, sort_keys=True, default=str)) for f in store.findings],
        [(a.assessment_id, a.assessment_version, str(a.status)) for a in store.assessment_history],
        sorted((v["decision_instance_id"], v["integrity_state"], v.get("finality_status")) for v in integrity.get_all_verdicts()),
        store.processed_events_count,
        # what the analyst reads and what the UI shows: projector race state, latest assessment bodies, UI feed
        (store.projector.current_lap, store.projector.status, store.projector.active_event,
         json.dumps(store.projector.drivers, sort_keys=True, default=str),
         json.dumps(store.projector.official_notices, sort_keys=True, default=str)),
        sorted((k, json.dumps(v.model_dump(mode="json"), sort_keys=True, default=str)) for k, v in store.latest_assessments.items()),
        [(e.get("type"), e.get("event_type")) for e in store._history_events],
    ]
    # run ids are random per run, and finding ids hash them: replace each by its position; everything else must match
    text = json.dumps(parts, default=str).replace(store.current_run_id, "RUN")
    seen: dict[str, str] = {}  # finding and integrity-finding ids, renamed by order of first appearance
    text = re.sub(r"(?:f-[a-z]+-[0-9a-f]{8}|integrity-[0-9a-f]{12})", lambda m: seen.setdefault(m.group(0), f"ID{len(seen)}"), text)
    return hashlib.sha256(text.encode()).hexdigest()


async def _wait(c: httpx.AsyncClient, eid: str, timeout: float = 15.0) -> dict:
    for _ in range(int(timeout / 0.05)):
        r = (await c.get(f"/api/analyst/executions/{eid}")).json()
        if r["status"] in {"COMPLETED", "ABSTAINED", "FAILED", "CANCELLED"}:
            return r
        await asyncio.sleep(0.05)
    raise AssertionError(f"execution {eid} did not finish")


async def _scenario(tmp: Path, enabled: bool, probe) -> tuple[str, dict]:
    from pulse.config import get_settings
    from pulse.main import create_app, lifespan
    from pulse.replay.controller import get_replay_controller
    from pulse.state.store import get_state_store

    get_settings.cache_clear()
    app = create_app()
    out: dict = {}
    async with lifespan(app):
        rc, store = get_replay_controller(), get_state_store()
        await rc.switch_session(SESSION)
        from analyst_fixtures import lab_las_vegas_envelopes  # labelled-synthetic LV prefix, see analyst_fixtures
        envs = lab_las_vegas_envelopes()[:N_EVENTS]
        for env in envs[: N_EVENTS // 2]:
            await rc._process(rc._for_current_run(env), publish=True)
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as c:
            await probe(c, app, out)
            pending = []
            if enabled:  # questions in flight WHILE PULSE processes events: executions interleave with processing
                for q in ("Give me a race overview", "Should Gasly pit now?", "Compare Verstappen and Norris pace"):
                    r = await c.post(f"/api/analyst/threads/{out['thread_id']}/messages", json={"question": q})
                    pending.append(r.json()["execution_id"])
            for i, env in enumerate(envs[N_EVENTS // 2:]):  # PULSE keeps processing after the analyst was used
                await rc._process(rc._for_current_run(env), publish=True)
                if i % 50 == 0:
                    await asyncio.sleep(0)  # yield so in-flight executions run between events
            out["interleaved"] = [(await _wait(c, eid))["status"] for eid in pending]
            fp = _fingerprint(store, store.agents["agent-06-integrity"])
            if enabled:
                await rc.switch_session("f1-2026-monaco-sim")  # session isolation: the old thread is now stale
                r = await c.post(f"/api/analyst/threads/{out['thread_id']}/messages", json={"question": "Give me a race overview"})
                out["after_switch"] = (r.status_code, r.json().get("error"))
    get_settings.cache_clear()
    return fp, out


@pytest.fixture
def env(monkeypatch, tmp_path):
    monkeypatch.setenv("PULSE_TRANSPORT_MODE", "MEMORY")
    monkeypatch.setenv("PULSE_SIA_WAL_PATH", str(tmp_path / "wal.sqlite"))
    monkeypatch.setenv("PULSE_ANALYST_AUDIT_DIR", str(tmp_path / "audit"))
    return tmp_path


async def _probe_off(c, app, out):
    for method, path in [("get", "/api/analyst/health"), ("get", "/api/analyst/usage"), ("post", "/api/analyst/threads"),
                         ("get", "/api/analyst/executions/x"), ("post", "/api/analyst/threads/x/messages")]:
        r = await getattr(c, method)(path, **({"json": {"question": "q"}} if method == "post" else {}))
        out.setdefault("off", []).append((r.status_code, r.json().get("error")))
    out["state_is_none"] = app.state.analyst is None


async def _probe_on(c, app, out):
    assert (await c.get("/api/analyst/health")).json()["engine"] == "deterministic"
    t = (await c.post("/api/analyst/threads")).json()
    out["thread_id"] = tid = t["thread_id"]
    r = await c.post(f"/api/analyst/threads/{tid}/messages", json={"question": "Compare Verstappen and Norris pace"})
    assert r.status_code == 202
    eid = r.json()["execution_id"]
    sse = (await c.get(f"/api/analyst/executions/{eid}/events")).text
    out["sse"] = sse
    out["result"] = await _wait(c, eid)
    out["plan"] = (await c.get(f"/api/analyst/executions/{eid}/plan")).json()
    out["tools"] = (await c.get(f"/api/analyst/executions/{eid}/tools")).json()
    ref = out["result"]["answer"]["claims"][0]["evidence_refs"][0]
    out["evidence"] = (await c.get(f"/api/analyst/executions/{eid}/evidence/{ref}")).json()
    out["evidence_404"] = (await c.get(f"/api/analyst/executions/{eid}/evidence/nope")).status_code
    pinned = await c.post(f"/api/analyst/threads/{tid}/messages", json={"question": "Give me a race overview", "as_of_lap": max(1, out["result"]["as_of"]["lap"] - 1)})
    out["pinned"] = await _wait(c, pinned.json()["execution_id"])
    # cancel: a request whose cancel is set before it runs ends CANCELLED
    svc = app.state.analyst
    held = 0
    while not svc.sem.locked():  # hold every concurrency permit so the execution is queued when cancel arrives
        await svc.sem.acquire()
        held += 1
    r = await c.post(f"/api/analyst/threads/{tid}/messages", json={"question": "Give me a race overview"})
    ceid = r.json()["execution_id"]
    out["cancel_resp"] = (await c.post(f"/api/analyst/executions/{ceid}/cancel")).json()
    for _ in range(held):
        svc.sem.release()
    out["cancelled"] = await _wait(c, ceid)
    # limits and structured errors
    out["too_long"] = (await c.post(f"/api/analyst/threads/{tid}/messages", json={"question": "x" * 1001})).status_code
    out["extra_field"] = (await c.post(f"/api/analyst/threads/{tid}/messages", json={"question": "q", "model": "x"})).status_code
    big = await c.post(f"/api/analyst/threads/{tid}/messages", content=b"{" + b" " * 9000 + b"}", headers={"content-type": "application/json"})
    out["too_large"] = (big.status_code, big.json().get("error"))
    out["unknown_thread"] = (await c.post("/api/analyst/threads/thr-nope/messages", json={"question": "q"})).json()
    svc.rate_per_min = len(svc._hits.get("127.0.0.1", ())) or 1
    rl = await c.post(f"/api/analyst/threads/{tid}/messages", json={"question": "Give me a race overview"})
    out["rate"] = (rl.status_code, rl.json().get("error"), "trace_id" in rl.json())
    svc.rate_per_min = 20
    out["usage"] = (await c.get("/api/analyst/usage")).json()


def _in_subprocess(tmp: Path, enabled: bool) -> tuple[str, dict]:
    """Each scenario runs in a fresh interpreter: the store/agent singletons outlive one lifespan in-process."""
    import os
    import subprocess
    import sys

    env = {**os.environ, "PULSE_TRANSPORT_MODE": "MEMORY", "PULSE_SIA_WAL_PATH": str(tmp / f"wal-{enabled}.sqlite"),
           "PULSE_ANALYST_AUDIT_DIR": str(tmp / "audit"), "PULSE_ANALYST_ENABLED": "true" if enabled else "false",
           "PYTHONPATH": os.pathsep.join([str(Path(__file__).resolve().parents[1]), str(Path(__file__).resolve().parent)])}
    code = (f"import asyncio, json, test_analyst_api as t; from pathlib import Path; "
            f"fp, out = asyncio.run(t._scenario(Path(r'{tmp}'), {enabled}, t._probe_{'on' if enabled else 'off'})); "
            f"out.pop('state', None); print('RESULT ' + json.dumps([fp, out], default=str))")
    p = subprocess.run([sys.executable, "-c", code], env=env, capture_output=True, text=True, timeout=300)
    line = next((x for x in p.stdout.splitlines() if x.startswith("RESULT ")), None)
    assert line, p.stderr[-3000:]
    fp, out = json.loads(line[7:])
    return fp, out


def test_flag_off_returns_503_and_pulse_output_is_byte_identical(env):
    fp_off, off = _in_subprocess(env, False)
    assert off["state_is_none"] is True
    assert [tuple(x) for x in off["off"]] == [(503, "ANALYST_DISABLED")] * 5

    fp_on, on = _in_subprocess(env, True)
    assert fp_on == fp_off  # asking questions changes nothing PULSE or SIA produce
    assert len(on["interleaved"]) == 3 and set(on["interleaved"]) <= {"COMPLETED", "ABSTAINED"}

    res = on["result"]
    assert res["status"] == "COMPLETED" and res["analysis_mode"] == "DETERMINISTIC" and res["validation_errors"] == []
    assert res["answer"]["confidence_label"] in {"HIGH", "MEDIUM", "LOW", "INSUFFICIENT_EVIDENCE"}
    assert on["plan"]["plan"]["steps"][0]["tool_id"] == "compare_driver_pace"
    assert on["tools"]["tool_calls"] and on["tools"]["tool_calls"][0]["ok"]
    assert on["evidence"]["ref"]["ref_id"] and on["evidence_404"] == 404
    assert on["pinned"]["status"] == "COMPLETED" and on["pinned"]["as_of"]["pinned"] is True

    # SSE: lifecycle/plan/tool events stream first; the narrative appears only in the final result event
    sse = on["sse"]
    assert "event: state" in sse and "event: plan" in sse and "event: tool" in sse and sse.count("event: result") == 1
    before, _, after = sse.partition("event: result")
    assert "narrative" not in before and "narrative" in after
    states = [json.loads(line[6:])["data"] for line in before.splitlines() if line.startswith("data: ") and '"type": "state"' in line]
    assert states[0] == "RECEIVED" and states[-1] == "COMPLETED"

    assert on["cancel_resp"]["cancel_requested"] is True and on["cancelled"]["status"] == "CANCELLED"
    assert on["too_long"] == 422 and on["extra_field"] == 422 and tuple(on["too_large"]) == (413, "REQUEST_TOO_LARGE")
    assert on["unknown_thread"]["error"] == "THREAD_NOT_FOUND" and on["unknown_thread"]["trace_id"].startswith("tr-")
    assert tuple(on["rate"]) == (429, "RATE_LIMITED", True)
    assert on["usage"]["executions"] >= 3
    assert tuple(on["after_switch"]) == (409, "THREAD_STALE")

    # audit: one structured line per execution; no question text unless PULSE_ANALYST_LOG_PROMPTS=true
    rows = [json.loads(x) for x in (env / "audit" / "executions.jsonl").read_text(encoding="utf-8").splitlines()]
    assert len(rows) >= 3 and all(r["question"] is None and len(r["question_sha256"]) == 16 for r in rows)
    assert all("narrative" not in json.dumps(r) for r in rows)


def test_store_and_audit_are_bounded(tmp_path):
    from pulse.analyst.engine.protocol import ExecutionRecord
    from pulse.analyst.store import AuditLog, ExecutionStore

    clock = [0.0]
    st = ExecutionStore(cap=3, ttl_s=10, clock=lambda: clock[0])
    recs = [ExecutionRecord(request_id=str(i), thread_id=None, session_id="s", run_id="r", finished_at=1.0) for i in range(5)]
    for r in recs:
        st.add(r)
    assert [r.execution_id for r in st.executions.values()] == [r.execution_id for r in recs[2:]]
    live = ExecutionRecord(request_id="live", thread_id=None, session_id="s", run_id="r")  # queued or running
    st2 = ExecutionStore(cap=2, ttl_s=10, clock=lambda: clock[0])
    st2.add(live)
    for r in recs:
        st2.add(r)
    assert st2.get(live.execution_id) is live and len(st2.executions) == 2  # finished ones go, a live one never does
    clock[0] = 11
    assert st.get(recs[-1].execution_id) is None and len(st.executions) == 0
    log = AuditLog(tmp_path, max_bytes=200, keep=2)
    for r in recs:
        log.write(r, "question")
    assert sorted(p.name for p in tmp_path.iterdir()) == ["executions.1.jsonl", "executions.2.jsonl", "executions.jsonl"]
