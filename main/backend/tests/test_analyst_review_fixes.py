"""Regression tests for the independent (Hydrogen) review of phases 4-6: each test reproduces a confirmed finding."""
from __future__ import annotations

import asyncio

import pytest

from analyst_fixtures import replay_snapshots
from pulse.analyst.domain.plan import Policy
from pulse.analyst.engine.deterministic import DeterministicEngine
from pulse.analyst.engine.protocol import AnalystRequest, ExecutionRecord
from pulse.analyst.snapshot import finding_lap, ts
from pulse.analyst.tools.registry import call
from pulse.analyst.verify.grounding import validate


@pytest.fixture(scope="module")
def snaps():
    return replay_snapshots(pins=(2, 3))


def _ask(snap, q, policy=None):
    rec = ExecutionRecord(request_id="t", thread_id=None, session_id=snap.session_id, run_id=snap.run_id)
    return asyncio.run(DeterministicEngine().run(AnalystRequest(q), snap, policy or Policy(), asyncio.Event(), rec))


def _call(snap, tool, args):
    return asyncio.run(call(tool, snap, args))


# H1: as-of pinning ---------------------------------------------------------------------------------------------
def test_pinned_snapshot_holds_only_what_was_known_at_that_lap(snaps):
    cur, p = snaps["current"], snaps["lap2"]
    cut = ts(p.as_of.event_time)
    assert p.as_of.pinned and len(p.findings) < len(cur.findings)
    assert all((finding_lap(f) or 0) <= 2 and ts(f["as_of_event_time"]) <= cut for f in p.findings)
    assert all(ts(a["as_of_event_time"]) <= cut for a in p.assessment_history)
    assert all(n.get("timestamp_utc") and ts(n["timestamp_utc"]) <= cut for n in p.notices)
    # live projections that cannot be reconstructed are reduced to identity, never shown as the past
    assert all(set(d) <= {"number", "name", "initials", "team", "teamColor"} for d in p.drivers)
    assert p.session["lap"] == 2 and "status" not in p.session
    assert p.integrity_summary.get("reconstructed_as_of") == p.as_of.event_time


def test_pinned_answers_do_not_leak_later_events(snaps):
    rec = _ask(snaps["lap2"], "What happened with the safety car?")
    assert "SAFETY_CAR" not in (rec.answer.narrative if rec.answer else "")
    overview = _ask(snaps["lap2"], "Give me a race overview")
    assert overview.status == "COMPLETED", (overview.abstain_reason, overview.validation_errors)


def test_lap_at_uses_the_lap_index(snaps):
    cur = snaps["current"]
    assert [lap for lap, _ in cur.lap_ends] == sorted(lap for lap, _ in cur.lap_ends)
    assert cur.lap_at(cur.lap_ends[-1][1]) == cur.as_of.lap  # at the instant the last lap ends, it is still in progress


# H2: pagination --------------------------------------------------------------------------------------------------
def test_pagination_walks_every_item_and_refs_match_the_page(snaps):
    s = snaps["current"]
    seen, cursor, pages = [], 0, 0
    while cursor is not None:
        r = _call(s, "get_sia_verdict", {"contract_id": "lap_time", "cursor": cursor})
        assert r.ok and r.data["items"], r.error_code
        ids = {i["decision_id"] for i in r.data["items"]}
        assert {x.ref_id for x in r.evidence_refs} <= ids
        seen += list(ids)
        assert r.cursor is None or r.cursor > cursor
        cursor, pages = r.cursor, pages + 1
        assert pages < 100
    assert len(seen) == len(set(seen)) == r.data["total_items"]


# H3: limits never raise out of the engine ---------------------------------------------------------------------
@pytest.mark.parametrize("policy,reason", [(Policy(max_tool_calls=1), "LIMIT:MAX_TOOL_CALLS"), (Policy(max_steps=1), "LIMIT:MAX_STEPS")])
def test_limits_end_as_abstained(snaps, policy, reason):
    rec = _ask(snaps["current"], "Give me a race overview", policy)
    assert rec.status == "ABSTAINED" and rec.abstain_reason == reason
    assert rec.lifecycle[-2:] == ["REVIEWING", "ABSTAINED"]


# H5: pace comparison --------------------------------------------------------------------------------------------
def test_compare_uses_the_same_laps_and_no_substitution(snaps):
    s = snaps["current"]
    r = _call(s, "compare_driver_pace", {"driver_a": 1, "driver_b": 4})
    assert r.ok and r.data["laps"] and r.data["n_laps"] == len(r.data["laps"])
    rec = _ask(s, "Compare the pace of driver 1 and driver 16 between laps 3 and 4")  # no common green lap there
    assert rec.status == "ABSTAINED" and rec.answer.narrative.startswith("I can't")


def test_three_named_drivers_ask_instead_of_dropping_one(snaps):
    rec = _ask(snaps["current"], "Compare pace of car 1, car 4 and car 16")
    assert rec.status == "ABSTAINED" and rec.answer.clarification is not None


# H4: validator bypasses ---------------------------------------------------------------------------------------
def _trace(s):
    return [_call(s, "compare_driver_pace", {"driver_a": 1, "driver_b": 4})]


def _draft(narrative, claim_text=None, values=(), cls="DETERMINISTIC_CALCULATION", refs=None, trace=None):
    refs = refs if refs is not None else [x.ref_id for x in trace[0].evidence_refs]
    return {"status": "ANSWERED", "narrative": narrative,
            "claims": [{"id": "c1", "text": claim_text or narrative.replace(" [[c1]]", ""), "evidence_class": cls,
                        "evidence_refs": refs, "values": [dict(v) for v in values]}]}


VALID = [
    "Max Verstappen was faster than Lando Norris by 0.325 s [[c1]].",
    "Max Verstappen set a 1:24.35 lap [[c1]].",
    "Lando Norris averaged 84.675 s [[c1]].",
]


@pytest.mark.parametrize("narrative", VALID)
def test_valid_statements_pass(snaps, narrative):
    s = snaps["current"]
    tr = _trace(s)
    assert validate(_draft(narrative, trace=tr), tr, s)[1] == []


BYPASSES = [  # (id, narrative, claim text, values, expected error prefix)
    ("B1 swapped", "Lando Norris was faster than Max Verstappen by 0.325 s [[c1]].", None, (), "V3"),
    ("B2 negation", "Max Verstappen was not faster than Lando Norris [[c1]].", None, (), "V3"),
    ("B3 wrong driver value", "Lando Norris averaged 84.35 s [[c1]].", None, ({"name": "b.mean_lap_time_sec", "value": 84.35},), "V2"),
    ("B3b invented name", "Lando Norris averaged 84.675 s [[c1]].", None, ({"name": "b_mean", "value": 84.675},), "V2"),
    ("B4 sign flip", "Lando Norris is ahead by +0.325 s [[c1]].", None, (), "V3"),
    ("B5 id as quantity", "Max Verstappen was faster by 1 s [[c1]].", None, (), "V3"),
    ("B6 spelled", "Max Verstappen was faster by three tenths [[c1]].", None, (), "V3"),
    ("B7 unmarked", "Max outpaced Lando and leads the race.", "Max Verstappen averaged 84.35 s", (), "V4"),
    ("B10 P-notation", "Lando Norris is P7 [[c1]].", None, (), "V3"),
    ("B11 leading dot", "Max Verstappen was faster by .9 s [[c1]].", None, (), "V3"),
    ("B13 synonyms", "The lap data is verified and trustworthy by SIA [[c1]].", None, (), "V6"),
    ("B14 value name", "Max Verstappen was faster [[c1]].", None, ({"name": "mean_gap_sec", "value": 2},), "V2"),
    ("B17 unrelated claim", "Lando Norris crashed out [[c1]].", "Max Verstappen averaged 84.35 s", (), "V3"),
]


@pytest.mark.parametrize("case", BYPASSES, ids=[c[0] for c in BYPASSES])
def test_validator_rejects_review_bypasses(snaps, case):
    _, narrative, claim_text, values, code = case
    s = snaps["current"]
    tr = _trace(s)
    errors = validate(_draft(narrative, claim_text, values, trace=tr), tr, s)[1]
    assert any(e.startswith(code) for e in errors), errors


@pytest.mark.parametrize("narrative", [
    "Max Verstappen pitted at the end of the 4th lap [[c1]].",
    "Max Verstappen was quickest across laps 2 through 4 [[c1]].",
    "Max Verstappen lost time on L4 [[c1]].",
])
def test_future_lap_formats_are_rejected(snaps, narrative):
    s = snaps["lap3"]
    tr = _trace(s)
    errors = validate(_draft(narrative, trace=tr), tr, s)[1]
    assert any(e.startswith("V7") for e in errors), errors


# M1: notice category/flag are untrusted ----------------------------------------------------------------------
def test_notice_feed_fields_only_inside_untrusted_text(snaps):
    r = _call(snaps["current"], "get_race_control_timeline", {})
    notices = [i for i in r.data["items"] if i["type"] == "OFFICIAL_NOTICE"]
    assert notices and all(i["event_type"] is None and i["lifecycle"] is None for i in notices)


# M3: confidence ----------------------------------------------------------------------------------------------
def test_open_sia_decisions_cannot_be_integrity_verified(snaps):
    s = snaps["current"]
    r = _call(s, "get_sia_verdict", {"contract_id": "lap_time", "driver": 1})
    if "SIA_DECISION_NOT_FINAL" not in r.warnings:
        pytest.skip("every decision in this scope is FINAL")  # counted as skipped, never as passed
    healthy = [x.ref_id for x in r.evidence_refs if x.sia_status == "HEALTHY"]
    d = {"status": "ANSWERED", "narrative": "SIA marks this lap time HEALTHY [[c1]].",
         "claims": [{"id": "c1", "text": "SIA marks this lap time HEALTHY", "evidence_class": "INTEGRITY_VERIFIED",
                     "evidence_refs": healthy[:1], "values": []}]}
    assert any("FINAL" in e for e in validate(d, [r], s)[1])


def test_provisional_card_is_not_high_confidence(snaps):
    rec = _ask(snaps["current"], "Why is car 10's card provisional?")
    assert rec.answer is not None and rec.answer.confidence_label.value != "HIGH"


# M4: entity resolution ----------------------------------------------------------------------------------------
def test_entity_resolution_cases(snaps):
    from pulse.analyst.entities import resolve
    from pulse.analyst.intents import IntentClass, classify

    s = snaps["current"]
    assert resolve("compare driver 1 and 44 pace", s).drivers == [1, 44]
    assert resolve("was there no 5 second penalty?", s).clarification is None
    assert classify("Is Norris's lap time data healthy?")[0] == IntentClass.INTEGRITY_EXPLAIN
