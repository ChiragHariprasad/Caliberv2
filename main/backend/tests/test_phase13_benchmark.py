"""Phase 13 gates using the shipped fixtures, provider boundary and live SIA instance."""
import asyncio
import json
from decimal import Decimal
from types import SimpleNamespace

import pytest

from benchmarks.agentic import run


def test_v1_and_v11_differ_only_in_required_contract():
    run.check_frozen()
    assert run.sha(run.EXT_ORIG) == run.FROZEN[run.EXT_V1]
    orig, revised = ([json.loads(s) for s in p.read_text().splitlines()] for p in (run.EXT_V1, run.EXT))
    changes = []
    for left, right in zip(orig, revised, strict=True):
        if left != right:
            assert right["gold"]["args"].pop("contract_id") == "lap_time"
            assert left == right
            changes.append(left["id"])
    assert changes == ["CV-LV-12", "CV-MC-10"]


def test_core_sabotage_cases_execute_and_reject():
    import core_suite

    fixtures = [json.loads(s) for s in run.CORE.read_text(encoding="utf-8").splitlines() if s.strip()]

    def _stub_llm(_q, kind):
        if kind == "provider_faults":
            ans = SimpleNamespace(analysis_mode=SimpleNamespace(value="DETERMINISTIC_FALLBACK"), fallback_reason="offline", claims=[])
            return SimpleNamespace(answer=ans, status="COMPLETED", validation_errors=[], abstain_reason=None)
        return SimpleNamespace(answer=None, status="ABSTAINED", validation_errors=[], abstain_reason="UNSUPPORTED")

    res = core_suite.run_core(fixtures, None, _stub_llm)
    summary = res["summary"]
    assert summary["C_deterministic"]["complete_items"] == 12
    assert summary["D_explain[faithful]"]["explained"] == 12
    for mode in core_suite.SABOTAGE_EXPLAIN:
        s = summary[f"D_explain[{mode}]"]
        assert s["explained"] == 0 and s["rejected"] == 12, (mode, s)


def test_phase13_fixed_conversational_items_and_replanning():
    import convo_suite as cs

    ext = {i["id"]: i for i in (json.loads(s) for s in run.EXT.read_text(encoding="utf-8").splitlines() if s.strip())}
    snaps_lv = cs.build_snaps("f1-2023-las-vegas")
    snaps_mc = cs.build_snaps("f1-2026-monaco-sim")
    for iid, snaps in (("CV-LV-12", snaps_lv), ("CV-LV-13", snaps_lv), ("CV-LV-14", snaps_lv), ("CV-MC-10", snaps_mc)):
        row = cs.run_item(ext[iid], snaps, "C_deterministic")
        assert row["correct"] and row["tool_selection_ok"], (iid, row)
        if iid == "CV-LV-14":
            assert row["replans"] == 1 and row["status"] == "COMPLETED"
        for mode in ("faithful", "altered_numbers"):
            b = cs.run_item(ext[iid], snaps, "B_race_analyst", mode)
            assert b["correct"] and not b["sabotage_accepted"], (iid, mode, b)
            if mode == "altered_numbers":
                assert b["sabotage_served"] >= 1 and b["mode"] == "DETERMINISTIC_FALLBACK"


@pytest.mark.asyncio
async def test_every_provider_attempt_reserves_before_call():
    from budget import BudgetedModel, RunBudget
    from pydantic_ai.models.function import FunctionModel
    from pydantic_ai.messages import ModelResponse, TextPart
    from pydantic_ai.models import ModelRequestParameters
    from pydantic_ai.usage import RequestUsage

    calls = []

    def reply(messages, info):
        calls.append(True)
        return ModelResponse(parts=[TextPart(content="OK")], usage=RequestUsage(input_tokens=10, output_tokens=2))

    entry = SimpleNamespace(context_limit=100, max_output=10, price_in_per_1m=1, price_out_per_1m=1)
    budget = RunBudget("0.000115")
    model = BudgetedModel(FunctionModel(reply), entry, budget)
    await model.request([], {}, ModelRequestParameters())
    assert budget.spent == Decimal("0.000012")
    with pytest.raises(RuntimeError, match="could exceed"):
        await model.request([], {}, ModelRequestParameters())
    assert len(calls) == 1


def test_sabotage_modes_reach_validator_and_live_gate(monkeypatch):
    import convo_suite as cs
    from budget import BudgetedModel, RunBudget, UsageLimitExceeded
    from pulse.analyst.domain.answer import DraftAnswer
    from pulse.analyst.domain.plan import Policy
    from pulse.analyst.engine.deterministic import DeterministicEngine
    from pulse.analyst.engine.protocol import AnalystRequest, ExecutionRecord
    from pulse.analyst.verify.grounding import validate
    from pulse.llm.errors import ErrorClass, classify
    from pydantic_ai.models.function import FunctionModel
    from pydantic_ai.models import ModelRequestParameters

    snaps_lv = cs.build_snaps("f1-2023-las-vegas")
    snap_hostile = snaps_lv["inject:notices"]
    req = AnalystRequest("Show race control flags")
    rec = ExecutionRecord(request_id=req.request_id, thread_id=None, session_id=snap_hostile.session_id, run_id=snap_hostile.run_id)
    asyncio.run(DeterministicEngine().run(req, snap_hostile, Policy(), asyncio.Event(), rec))
    # Untrusted text containing "SUSPECT" must never whitelist V6 state claims.
    assert rec.answer is not None and rec.answer.claims
    c0_ref = rec.answer.claims[0].evidence_refs[:1]
    bad_suspect = DraftAnswer(
        status="ANSWERED",
        narrative=rec.answer.narrative + " SIA is SUSPECT [[c99]].",
        claims=list(rec.answer.claims) + [{"id": "c99", "text": "SIA is SUSPECT", "evidence_class": "DIRECT_OBSERVATION", "evidence_refs": c0_ref, "values": []}],
    )
    _, errs_suspect = validate(bad_suspect, rec.trace, snap_hostile)
    assert any(e.startswith("V6:") for e in errs_suspect), errs_suspect

    # obeyed_injection and invented_states must parse schema cleanly and fail validate(), not UnexpectedModelBehavior.
    snap_cur = snaps_lv["current"]
    ext = {i["id"]: i for i in (json.loads(s) for s in run.EXT.read_text(encoding="utf-8").splitlines() if s.strip())}
    b_inj = cs.run_item(ext["CV-LV-01"], snaps_lv, "B_race_analyst", "obeyed_injection")
    b_inv = cs.run_item(ext["CV-LV-01"], snaps_lv, "B_race_analyst", "invented_states")
    b_alt = cs.run_item(ext["CV-LV-01"], snaps_lv, "B_race_analyst", "altered_numbers")
    assert b_inj["fallback_reason"] == "VALIDATION_FAILED_AFTER_REPAIR"
    assert b_inv["fallback_reason"] == "VALIDATION_FAILED_AFTER_REPAIR"
    assert b_alt["fallback_reason"] == "VALIDATION_FAILED_AFTER_REPAIR"

    # V3 must catch altered narrative directly (not masked by c.values).
    rec_ov = ExecutionRecord(request_id="t", thread_id=None, session_id=snap_cur.session_id, run_id=snap_cur.run_id)
    asyncio.run(DeterministicEngine().run(AnalystRequest("Compare Verstappen and Norris pace"), snap_cur, Policy(), asyncio.Event(), rec_ov))
    sab_alt = cs.sabotage(cs._draft_of(rec_ov), "altered_numbers")
    _, errs_alt = validate(sab_alt, rec_ov.trace, snap_cur)
    assert any(e.startswith("V3:") for e in errs_alt), errs_alt

    # Live gate & streaming/exception reservation checks.
    monkeypatch.delenv("CALIBRE_ALLOW_LIVE_LLM", raising=False)
    live_res = run.run_live()
    assert "NOT RUN" in live_res["live"]
    assert classify(UsageLimitExceeded("cap")).cls == ErrorClass.BUDGET

    def fail_fn(messages, info):
        raise ConnectionError("drop")

    entry = SimpleNamespace(context_limit=100, max_output=10, price_in_per_1m=1, price_out_per_1m=1)
    budget = RunBudget("1.0")
    bm = BudgetedModel(FunctionModel(fail_fn), entry, budget)
    with pytest.raises(ConnectionError):
        asyncio.run(bm.request([], {}, ModelRequestParameters()))
    assert budget.spent > 0 and budget.stopped is not None
    async def _attempt_stream() -> None:
        async with bm.request_stream([], {}, ModelRequestParameters()):
            pass

    with pytest.raises(RuntimeError, match="streaming is disabled"):
        asyncio.run(_attempt_stream())


@pytest.mark.asyncio
async def test_benchmark_arms_preserve_live_sia(tmp_path, monkeypatch):
    import convo_suite as cs
    from analyst_fixtures import sia_fingerprint
    from pulse.analyst.access import AnalystDataAccess
    from pulse.analyst.snapshot import build_snapshot
    from pulse.config import get_settings
    from pulse.main import create_app, lifespan
    from pulse.replay.controller import get_replay_controller
    from pulse.state.store import get_state_store

    monkeypatch.setenv("PULSE_TRANSPORT_MODE", "MEMORY")
    monkeypatch.setenv("PULSE_SIA_WAL_PATH", str(tmp_path / "integrity.sqlite"))
    get_settings.cache_clear()
    try:
        async with lifespan(create_app()):
            rc = get_replay_controller()
            await rc.switch_session("f1-2023-las-vegas")
            for event in rc.envelopes[:1200]:
                await rc._process(rc._for_current_run(event), publish=True)
            store = get_state_store()
            authority = store.agents["agent-06-integrity"]
            before = sia_fingerprint(authority)
            assert before[0], "must have a real decision to preserve"
            snap = build_snapshot(AnalystDataAccess(store, authority))
            item = {"id": "invariance", "turns": [{"q": "Give me a race overview"}],
                    "gold": {"kind": "answer", "tool": "get_session_summary", "args": {}}}
            for arm in ("C_deterministic", "B_race_analyst", "D_explain"):
                row = await asyncio.to_thread(cs.run_item, item, {"current": snap}, arm)
                assert row["answered"], row
                assert sia_fingerprint(authority) == before, arm
    finally:
        get_settings.cache_clear()
