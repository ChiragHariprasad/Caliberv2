"""Phase 4 (CH-07, D6): agents v2 graph, LLM client, grounding, gating, approval, replay determinism.

Zero network, zero quota: every LLM response comes from an httpx.MockTransport or the record store.
"""
from __future__ import annotations

import json
from pathlib import Path

import httpx
import pytest

from pulse.agents_v2.graph import build_graph, deterministic_recommendation, output_hash
from pulse.agents_v2.state import ConsequenceOutput, DriverRow, GraphState, Recommendation
from pulse.llm.budget import CircuitBreaker, RateBudget, parse_duration_s
from pulse.llm.client import LLMClient, LLMUnavailable, strict_schema
from pulse.llm.grounding import validate_grounding
from pulse.llm.store import RecordStore


# ------------------------------------------------------------------ fakes
class FakeTools:
    """Same interface as RaceTools, fixed numbers. Driver 16's SIA verdict is DEGRADED."""

    SIM = {44: (9.8, 1.2), 1: (9.8, 12.0), 16: (9.8, 1.2)}

    def get_gaps(self, d):
        return {"driver": d, "position": {44: 3, 1: 1, 16: 2}[d], "gap_ahead_sec": 1.4, "gap_behind_sec": 2.2}

    def get_tyre_state(self, d):
        return {"driver": d, "compound": "M", "stint_age_laps": 21, "laps_remaining": 19}

    def simulate_pit(self, d, cond):
        net, unc = self.SIM[d]
        return {"driver": d, "condition": cond, "net_saving_sec": net, "uncertainty_sec": unc,
                "net_saving_low_sec": round(net - unc, 2), "net_saving_high_sec": round(net + unc, 2),
                "rejoin": "P5", "rejoin_position": 5, "positions_lost_if_pit": 2}

    def get_integrity_verdict(self, d, lap=None):
        state = "DEGRADED" if d == 16 else "HEALTHY"
        return {"driver": d, "worst_state": state, "by_contract": {"lap_time": {"lap": 32, "state": state, "id": f"dec-lap-{d}"}}}


TRIGGER = {"type": "VSC_DEPLOYED", "event_id": "ev-vsc", "finding_id": "f-strat-aaaaaaaa", "session_id": "s",
           "lap": 33, "drivers": [1, 16, 44],
           "pit_findings": {"1": "f-strat-11111111", "16": "f-strat-16161616", "44": "f-strat-44444444"},
           "assessments": {"1": ["impact-s-1-strategy-v2", "PROVISIONAL"], "16": ["impact-s-16-strategy-v2", "REJECTED"],
                           "44": ["impact-s-44-strategy-v2", "PROVISIONAL"]}}


def _state(**kw) -> GraphState:
    return GraphState(trace_id="t1", session_id="s", trigger=TRIGGER, condition="VSC", **kw)


def _chat(content: dict, headers: dict | None = None, status: int = 200) -> httpx.Response:
    return httpx.Response(status, json={"choices": [{"message": {"content": json.dumps(content)}}],
                                        "usage": {"prompt_tokens": 900, "completion_tokens": 120}, "model": "m"},
                          headers=headers or {"x-ratelimit-remaining-requests": "999", "x-ratelimit-remaining-tokens": "7000",
                                              "x-ratelimit-reset-requests": "2m", "x-ratelimit-reset-tokens": "7.5s"})


class Scripted:
    """MockTransport handler answering by response schema name; counts network calls."""

    def __init__(self, answers: dict[str, dict]) -> None:
        self.answers = answers
        self.calls = 0

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.calls += 1
        body = json.loads(request.content)
        assert body["response_format"]["json_schema"]["strict"] is True
        return _chat(self.answers[body["response_format"]["json_schema"]["name"]])


def _client(tmp_path: Path, handler, mode: str = "live") -> LLMClient:
    return LLMClient(mode=mode, api_key="test-key", store=RecordStore(tmp_path / "rec"),
                     transport=httpx.MockTransport(handler), timeout_s=1.0, max_retries=1)


GOOD = {
    "ConsequenceOutput": {"recommendations": [
        {"driver_number": 44, "option": "PIT_NOW", "net_delta_low_sec": 8.6, "net_delta_high_sec": 11.0,
         "cited_ids": ["f-strat-44444444", "impact-s-44-strategy-v2"], "rationale": "Saves 9.8 s under the VSC; rejoins P5."},
        {"driver_number": 1, "option": "DELAY", "net_delta_low_sec": -2.2, "net_delta_high_sec": 21.8,
         "cited_ids": ["f-strat-11111111"], "rationale": "Saving 9.8 s is uncertain (12.0 s)."},
        {"driver_number": 16, "option": "PIT_NOW", "net_delta_low_sec": 8.6, "net_delta_high_sec": 11.0,
         "cited_ids": ["f-strat-16161616"], "rationale": "Saves 9.8 s."},
    ]},
    "SkepticOutput": {"reviews": [{"driver_number": 44, "verdict": "ACCEPT", "reasons": [], "note": ""},
                                  {"driver_number": 1, "verdict": "HOLD", "reasons": ["EVIDENCE_NOT_CITED"], "note": ""},
                                  {"driver_number": 16, "verdict": "ACCEPT", "reasons": [], "note": ""}]},
    "Explanation": {"narrative": "VSC on lap 33: #44 may pit (8.6 to 11.0 s); #16 held by integrity.",
                    "cited_ids": ["impact-s-44-strategy-v2"]},
}


# ------------------------------------------------------------------ grounding
def test_grounding_rejects_unknown_ids_and_invented_numbers():
    tools = FakeTools().simulate_pit(44, "VSC")
    ok = Recommendation(driver_number=44, option="PIT_NOW", net_delta_low_sec=8.6, net_delta_high_sec=11.0,
                        cited_ids=["f-strat-44444444"], rationale="Saves 9.8 s, rejoins P5.")
    assert validate_grounding(ok, known_ids={"f-strat-44444444"}, tool_results=tools).ok
    bad_id = ok.model_copy(update={"cited_ids": ["f-strat-deadbeef"]})
    assert validate_grounding(bad_id, known_ids={"f-strat-44444444"}, tool_results=tools).unknown_ids == ["f-strat-deadbeef"]
    bad_num = ok.model_copy(update={"net_delta_low_sec": 9.0})
    assert 9.0 in validate_grounding(bad_num, known_ids={"f-strat-44444444"}, tool_results=tools).unmatched_numbers
    bad_text = ok.model_copy(update={"rationale": "Saves 14.3 s."})
    assert not validate_grounding(bad_text, known_ids={"f-strat-44444444"}, tool_results=tools).ok


def test_strict_schema_requires_every_field_and_forbids_extras():
    s = strict_schema(ConsequenceOutput)
    rec = s["properties"]["recommendations"]["items"]
    assert s["additionalProperties"] is False and rec["additionalProperties"] is False
    assert set(rec["required"]) == set(rec["properties"]) and "$ref" not in json.dumps(s)


# ------------------------------------------------------------------ client: cache, replay, quota, breaker
@pytest.mark.asyncio
async def test_client_records_then_serves_from_store_without_network(tmp_path):
    h = Scripted(GOOD)
    c = _client(tmp_path, h)
    kw = dict(model="m", system="sys", user_payload={"x": 1}, output=ConsequenceOutput)
    r1 = await c.structured(**kw)
    r2 = await c.structured(**kw)
    assert (r1.source, r2.source, h.calls) == ("network", "record_store", 1)
    assert r1.key == r2.key and r2.output == r1.output
    replay = LLMClient(mode="replay", api_key=None, store=RecordStore(tmp_path / "rec"))
    assert (await replay.structured(**kw)).output == r1.output


@pytest.mark.asyncio
async def test_replay_mode_never_touches_the_network(tmp_path):
    h = Scripted(GOOD)
    c = _client(tmp_path, h, mode="replay")
    with pytest.raises(LLMUnavailable, match="REPLAY_MISS"):
        await c.structured(model="m", system="s", user_payload={"new": 1}, output=ConsequenceOutput)
    assert h.calls == 0


@pytest.mark.asyncio
async def test_429_blocks_until_retry_after_and_degrades(tmp_path):
    calls = {"n": 0}

    def handler(req):
        calls["n"] += 1
        return httpx.Response(429, json={"error": "rate"}, headers={"retry-after": "30"})

    c = _client(tmp_path, handler)
    with pytest.raises(LLMUnavailable, match="RATE_LIMITED"):
        await c.structured(model="m", system="s", user_payload={"a": 1}, output=ConsequenceOutput)
    with pytest.raises(LLMUnavailable, match="RATE_LIMITED_UNTIL"):
        await c.structured(model="m", system="s", user_payload={"a": 2}, output=ConsequenceOutput)
    assert calls["n"] == 1 and c.status()["degraded"] is True


def test_budget_learns_limits_from_headers():
    b = RateBudget()
    b.update({"x-ratelimit-remaining-tokens": "500", "x-ratelimit-reset-tokens": "7.66s",
              "x-ratelimit-remaining-requests": "10", "x-ratelimit-reset-requests": "2m59.56s"}, 200, now=1000.0)
    assert b.allow(400, now=1001.0)[0] is True
    assert b.allow(800, now=1001.0) == (False, "MINUTE_TOKENS_EXHAUSTED")
    assert b.allow(800, now=1010.0)[0] is True  # tokens reset after 7.66 s
    assert parse_duration_s("2m59.56s") == pytest.approx(179.56)


@pytest.mark.asyncio
async def test_timeouts_retry_then_open_the_breaker(tmp_path):
    calls = {"n": 0}

    def handler(req):
        calls["n"] += 1
        raise httpx.ReadTimeout("slow", request=req)

    c = _client(tmp_path, handler)
    c.breaker = CircuitBreaker(threshold=2, cooldown_s=60)
    for i in range(2):
        with pytest.raises(LLMUnavailable, match="TIMEOUT"):
            await c.structured(model="m", system="s", user_payload={"i": i}, output=ConsequenceOutput)
    assert calls["n"] == 4  # 1 try + 1 retry, twice
    with pytest.raises(LLMUnavailable, match="CIRCUIT_OPEN"):
        await c.structured(model="m", system="s", user_payload={"i": 9}, output=ConsequenceOutput)
    assert calls["n"] == 4


@pytest.mark.asyncio
async def test_invalid_output_is_rejected_not_recorded(tmp_path):
    c = _client(tmp_path, lambda req: _chat({"recommendations": [{"driver_number": "forty-four"}]}))
    with pytest.raises(LLMUnavailable, match="INVALID_OUTPUT"):
        await c.structured(model="m", system="s", user_payload={"a": 1}, output=ConsequenceOutput)
    assert c.store.keys() == []


# ------------------------------------------------------------------ graph
@pytest.mark.asyncio
async def test_graph_gates_llm_proposals_with_deterministic_checks(tmp_path):
    g = build_graph(FakeTools(), _client(tmp_path, Scripted(GOOD)))
    out = await g.ainvoke(_state(require_approval=False), {"configurable": {"thread_id": "a"}})
    d = {x.driver_number: x for x in out["decisions"]}
    assert out["proposal_source"] == "LLM"
    assert d[44].status == "PROPOSED_AWAITING_APPROVAL"
    # the LLM and its skeptic both said PIT_NOW / ACCEPT, but SIA is DEGRADED: held, and fusion's status untouched
    assert d[16].status == "HELD" and "SIA_DEGRADED" in d[16].hold_reasons and d[16].assessment_status == "REJECTED"
    assert all(x.status != "CONFIRMED" for x in out["decisions"])
    assert [c["node"] for c in out["llm_calls"]] == ["consequence", "skeptic", "explain"]
    # the Skeptic claimed #1's evidence was not cited; it was, so the claim is discarded, not obeyed
    assert d[1].status == "PROPOSED_AWAITING_APPROVAL"
    assert out["llm_calls"][1]["refuted_claims"] == ["1:EVIDENCE_NOT_CITED"]


@pytest.mark.asyncio
async def test_fabricated_numbers_fall_back_to_the_deterministic_result(tmp_path):
    lying = json.loads(json.dumps(GOOD))
    lying["ConsequenceOutput"]["recommendations"][0]["rationale"] = "Saves 15.2 s and gains 3 places."
    g = build_graph(FakeTools(), _client(tmp_path, Scripted(lying)))
    out = await g.ainvoke(_state(require_approval=False), {"configurable": {"thread_id": "b"}})
    p44 = next(p for p in out["proposals"] if p.driver_number == 44)
    assert p44.rationale.startswith("Deterministic rule")
    assert out["proposal_source"] == "LLM_PARTIAL"
    assert "15.2" in out["llm_calls"][0]["rejection"]


@pytest.mark.asyncio
async def test_llm_down_still_produces_deterministic_decisions(tmp_path):
    def handler(req):
        raise httpx.ConnectError("down", request=req)

    g = build_graph(FakeTools(), _client(tmp_path, handler))
    out = await g.ainvoke(_state(require_approval=False), {"configurable": {"thread_id": "c"}})
    assert out["proposal_source"].startswith("DETERMINISTIC_FALLBACK")
    assert out["explanation_source"].startswith("TEMPLATE") and out["explanation"]
    assert len(out["decisions"]) == 3
    no_llm = await build_graph(FakeTools(), None).ainvoke(_state(require_approval=False), {"configurable": {"thread_id": "c2"}})
    same = lambda ds: [x.model_dump(exclude={"proposal_source"}) for x in ds]  # source says why it was deterministic
    assert same(no_llm["decisions"]) == same(out["decisions"])


@pytest.mark.asyncio
async def test_human_approval_interrupt_and_resume(tmp_path):
    from langgraph.types import Command

    g = build_graph(FakeTools(), None)
    cfg = {"configurable": {"thread_id": "d"}}
    out = await g.ainvoke(_state(), cfg)
    assert out.get("__interrupt__"), "graph must stop for approval"
    pending = out["__interrupt__"][0].value["pending_drivers"]
    assert 44 in pending and 16 not in pending  # held drivers never reach approval
    done = await g.ainvoke(Command(resume={"approve": [44], "reject": [1]}), cfg)
    d = {x.driver_number: x.status for x in done["decisions"]}
    assert d == {44: "OPERATOR_READY", 1: "REJECTED_BY_OPERATOR", 16: "HELD"}


@pytest.mark.asyncio
async def test_replay_gives_the_same_output_hash_with_zero_network(tmp_path):
    h = Scripted(GOOD)
    live = await build_graph(FakeTools(), _client(tmp_path, h)).ainvoke(_state(require_approval=False), {"configurable": {"thread_id": "e"}})
    calls_live = h.calls
    replay_client = LLMClient(mode="replay", api_key=None, store=RecordStore(tmp_path / "rec"))
    replay = await build_graph(FakeTools(), replay_client).ainvoke(_state(require_approval=False), {"configurable": {"thread_id": "f"}})
    assert calls_live == 3 and h.calls == 3
    assert replay_client.stats.network_calls == 0 and replay_client.stats.cache_hits == 3
    to_dict = lambda o: {k: [x.model_dump(mode="json") if hasattr(x, "model_dump") else x for x in v] if isinstance(v, list) else v
                         for k, v in o.items()}
    assert output_hash(to_dict(live)) == output_hash(to_dict(replay))


def test_deterministic_rule():
    t = FakeTools()
    row = lambda d: DriverRow(driver_number=d, tools={"simulate_pit": t.simulate_pit(d, "VSC")}, pit_finding_id=None,
                              assessment_id=None, assessment_status=None)
    assert deterministic_recommendation(row(44)).option == "PIT_NOW"   # 8.6..11.0
    assert deterministic_recommendation(row(1)).option == "DELAY"      # -2.2..21.8


# ------------------------------------------------------------------ the runner inside the real pipeline
def test_runner_batches_a_real_vsc_and_the_approval_api_works(tmp_path, monkeypatch):
    """Silverstone 2023 replayed to just after the VSC: one batched run for the field, deterministic
    (replay mode, empty record store => no network), awaiting human approval through the API."""
    import os

    from fastapi.testclient import TestClient

    root = Path(__file__).resolve().parents[3]
    if not (root / "captures" / "f1-2023-silverstone-race" / "envelopes.jsonl").exists():
        pytest.skip("capture not built")
    import pulse.llm.client as llm_client

    monkeypatch.setenv("PULSE_LLM_RECORDS", str(tmp_path / "rec"))
    monkeypatch.setenv("PULSE_LLM_MODE", "replay")
    monkeypatch.setattr(llm_client, "_client", None)
    os.environ.setdefault("PULSE_SIA_WAL_PATH", "")
    from pulse.main import create_app

    with TestClient(create_app()) as client:
        from pulse.replay.controller import get_replay_controller
        from pulse.state.store import get_state_store

        rc, store = get_replay_controller(), get_state_store()

        async def go():
            await rc.switch_session("f1-2023-silverstone-race")
            vsc = next(i for i, e in enumerate(rc.envelopes) if e.event_type == "VSC_DEPLOYED")
            await rc.seek(target_index=vsc + 400)
            await store.agents_v2.drain()

        client.portal.call(go)
        runs = client.get("/api/agents/v2/runs").json()
        vsc_runs = [r for r in runs if (r.get("condition") == "VSC")]
        assert len(vsc_runs) == 1, runs
        run = client.get(f"/api/agents/v2/runs/{vsc_runs[0]['trace_id']}").json()
        assert len(run["decisions"]) >= 15  # every running driver, in one run
        assert run["proposal_source"].startswith("DETERMINISTIC_FALLBACK:REPLAY_MISS") and run["degraded"]
        assert all(c.get("rejection", "").startswith("LLM_UNAVAILABLE:REPLAY_MISS") for c in run["llm_calls"])
        assert run["status"] == "AWAITING_APPROVAL"
        pending = [d["driver_number"] for d in run["decisions"] if d["status"] == "PROPOSED_AWAITING_APPROVAL"]
        assert pending
        res = client.post(f"/api/agents/v2/runs/{run['trace_id']}/decision", json={"approve": pending[:1]})
        assert res.status_code == 200
        approved = next(d for d in res.json()["decisions"] if d["driver_number"] == pending[0])
        assert approved["status"] == "OPERATOR_READY"
        assert client.post(f"/api/agents/v2/runs/{run['trace_id']}/decision", json={"approve": pending[:1]}).status_code == 409
        health = client.get("/api/health").json()
        assert health["llm"]["mode"] == "replay" and health["llm"]["network_calls"] == 0

@pytest.mark.asyncio
async def test_grounding_is_driver_specific_and_exact(tmp_path):
    data = json.loads(json.dumps(GOOD))
    rows = data["ConsequenceOutput"]["recommendations"]
    rows[0]["cited_ids"].append("f-strat-16161616")
    rows[1]["net_delta_low_sec"] = 1.4  # real gap, wrong interval
    rows[2]["cited_ids"] = []
    data["Explanation"]["cited_ids"] = []
    out = await build_graph(FakeTools(), _client(tmp_path, Scripted(data))).ainvoke(
        _state(require_approval=False), {"configurable": {"thread_id": "grounding"}})
    assert all(p.rationale.startswith("Deterministic rule") for p in out["proposals"])
    assert out["explanation_source"] == "TEMPLATE"
    assert all(c["interpretation"] == "INFERRED" and c["provider"] == "LLM_GENERATED" for c in out["llm_calls"])


@pytest.mark.asyncio
async def test_duplicate_inputs_share_one_request_and_rotate_keys(tmp_path):
    import asyncio
    seen = []

    async def send(req):
        seen.append(req.headers["authorization"])
        await asyncio.sleep(0.01)
        return _chat(GOOD["ConsequenceOutput"])

    client = LLMClient(mode="live", api_key="first", extra_keys=["second", "first"],
                       store=RecordStore(tmp_path), transport=httpx.MockTransport(send))
    async def call(i):
        return await client.structured(model="m", system="s", user_payload={"i": i}, output=ConsequenceOutput)
    await asyncio.gather(call(1), call(1), call(2), call(3))
    assert len(seen) == 3 and seen[0] == seen[2] != seen[1]
    assert "first" not in json.dumps(client.status())


@pytest.mark.asyncio
async def test_rate_limited_slot_cools_down_and_invalid_responses_degrade(tmp_path):
    calls = []
    def send(req):
        calls.append(req.headers["authorization"])
        if len(calls) == 1:
            return httpx.Response(429, headers={"retry-after": "30"})
        if len(calls) == 2:
            return _chat(GOOD["ConsequenceOutput"])
        return httpx.Response(200, json={"choices": []})
    client = LLMClient(mode="live", api_key="one", extra_keys=["two"], store=RecordStore(tmp_path),
                       transport=httpx.MockTransport(send))
    for i in range(2):
        if i == 0:
            await client.structured(model="m", system="s", user_payload={"i": i}, output=ConsequenceOutput)
        else:
            with pytest.raises(LLMUnavailable, match="INVALID_OUTPUT"):
                await client.structured(model="m", system="s", user_payload={"i": i}, output=ConsequenceOutput)
    assert len(calls) == 3 and calls[0] != calls[1] == calls[2]


def test_driver_verdict_ignores_other_sessions_and_future_laps():
    from types import SimpleNamespace
    from pulse.agents_v2.tools import RaceTools
    verdicts = [{"scope": {"driver_id": "1", "session_id": s, "lap_number": str(lap)},
                 "contract": {"id": "pace"}, "integrity_state": status}
                for s, lap, status in [("s", 3, "SUSPECT"), ("s", 5, "HEALTHY"), ("other", 4, "HEALTHY")]]
    tools = RaceTools(store=None, tyre_agent=None, integrity_agent=SimpleNamespace(get_all_verdicts=lambda: verdicts), session_id="s")
    assert tools.get_integrity_verdict(1, 4)["worst_state"] == "SUSPECT"
    assert tools.get_integrity_verdict(1, 2)["worst_state"] == "UNKNOWN"


@pytest.mark.asyncio
async def test_stable_finding_ids_across_replay_runs():
    from pulse.agents.tyre_strategy import TyreStrategyAgent
    from pulse.contracts import EventEnvelope
    seen = []
    async def capture(f):
        seen.append(f.finding_id)
    for rid in ("run-a", "run-b"):
        agent = TyreStrategyAgent()
        agent.emit_finding = capture
        agent.driver_stints = {1: {}, 44: {}}
        event = EventEnvelope.model_validate({
            "event_id": f"deployment-{rid}", "event_type": "VSC_DEPLOYED",
            "run": {"session_instance_id": "s", "run_id": rid, "mode": "REPLAY"},
            "session": {"session_id": "s", "season": 2023, "meeting_id": "m"},
            "source": {"adapter": "test", "provider": "OPENF1", "source_record_id": "x", "capture_id": "y"},
            "quality": {"interpretation": "OBSERVED"}, "time": {"event_time_utc": "2023-01-01T00:00:00Z"}})
        await agent.on_event("test", "s", event)
    assert len(seen) == 4 and seen[:2] == seen[2:] and len(set(seen)) == 2


@pytest.mark.asyncio
async def test_replay_notices_are_offline_and_unclassified_text_is_advisory(tmp_path):
    from types import SimpleNamespace
    from pulse.agents_v2.runner import AgentsV2Runner
    from pulse.contracts import Finding
    answers = {"RaceControlParse": {"event_type": "RED_FLAG", "driver_numbers": [], "cited_ids": ["finding-rcm-event"]}}
    h = Scripted(answers)
    store = SimpleNamespace(projector=SimpleNamespace(data_mode="REPLAY"))
    r = AgentsV2Runner(store=store, tyre_agent=None, integrity_agent=None, fusion=None,
                       llm=_client(tmp_path, h), approvals_path=tmp_path / "answers")
    f = Finding(finding_id="finding-rcm-event", agent_id="agent-01", finding_type="RACE_EVENT_LIFECYCLE",
                session_id="s", run_id="r", trigger_event_id="event", interpretation="OBSERVED",
                as_of_event_time="2023-01-01T00:00:00Z", reason_codes=["RCM_NOTICE"], result={"title": "Race suspended"})
    await r.on_finding(f)
    await r.drain()
    assert h.calls == 0 and next(iter(r.runs.values()))["llm_mode"] == "replay"
    store.projector.data_mode = "LIVE"
    await r.on_finding(f)
    await r.drain()
    assert h.calls == 1
    out = next(iter(r.runs.values()))
    assert out["interpretation_proposal"]["event_type"] == "RED_FLAG" and out["decisions"] == []
    assert f.result == {"title": "Race suspended"}



def test_grounding_hyphenated_driver_list_keeps_negative_values():
    tools = {"drivers": [1, 4, 14], "delta": -2}
    assert validate_grounding({"text": "Drivers 1-4-14 have a -2 second delta"}, known_ids=set(), tool_results=tools).ok
    assert not validate_grounding({"text": "Delta is -4 seconds"}, known_ids=set(), tool_results=tools).ok

@pytest.mark.asyncio
async def test_llm_empty_choices_degrades_cleanly(tmp_path):
    client = _client(tmp_path, lambda request: httpx.Response(200, json={"choices": []}))
    with pytest.raises(LLMUnavailable, match="INVALID_OUTPUT"):
        await client.structured(model="m", system="s", user_payload={}, output=ConsequenceOutput)


@pytest.mark.asyncio
async def test_runs_filter_by_assessment_without_unrelated_notices(monkeypatch):
    from types import SimpleNamespace

    from pulse.api import router

    runs = {
        "first": {"trace_id": "first", "decisions": [{"assessment_id": "a"}]},
        "notice": {"trace_id": "notice"},
        "last": {"trace_id": "last", "decisions": [{"assessment_id": "b"}, {"assessment_id": "a"}]},
    }
    monkeypatch.setattr(router, "_runner", lambda: SimpleNamespace(runs=runs))
    assert [r["trace_id"] for r in await router.list_agents_v2_runs()] == ["last", "notice", "first"]
    assert [r["trace_id"] for r in await router.list_agents_v2_runs("a")] == ["last", "first"]
    assert await router.list_agents_v2_runs("missing") == []
