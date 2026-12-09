"""Phase 10: scripted multi-turn conversations on the Las Vegas and Monaco fixtures. Every turn goes through the same
path as the service (build_context → engine → turn_from_record) and the validator must be green on every turn."""
from __future__ import annotations

import asyncio

import pytest

from analyst_fixtures import replay_snapshots
from pulse.analyst.conversation.context import build_context, other_race
from pulse.analyst.conversation.followups import suggest
from pulse.analyst.conversation.thread import turn_from_record
from pulse.analyst.domain.plan import Policy
from pulse.analyst.domain.subject import SubjectRef
from pulse.analyst.engine.deterministic import DeterministicEngine
from pulse.analyst.engine.protocol import AnalystRequest, ExecutionRecord
from pulse.analyst.entities import resolve
from pulse.analyst.intents import classify


@pytest.fixture(scope="module")
def lv():
    return replay_snapshots()


@pytest.fixture(scope="module")
def monaco():
    return replay_snapshots("f1-2026-monaco-sim", n_events=9000)


class Convo:
    """A thread as the service runs it, minus HTTP: structured turns only."""

    def __init__(self, snap):
        self.snap, self.turns, self.records = snap, [], []

    def ask(self, q: str, subject: SubjectRef | None = None, snap=None) -> ExecutionRecord:
        snap = snap or self.snap
        ctx = build_context(self.turns, q, snap, subject)
        req = AnalystRequest(q, thread_id="thr-test", subject=subject or ctx.subject, carry=ctx.carry, carry_intent=ctx.carry_intent,
                             prior_claims=ctx.prior_claims)
        rec = ExecutionRecord(request_id=req.request_id, thread_id="thr-test", session_id=snap.session_id, run_id=snap.run_id)
        rec.stale_claims = ctx.stale_claims
        asyncio.run(DeterministicEngine().run(req, snap, Policy(), asyncio.Event(), rec))
        assert rec.validation_errors == [], (q, rec.validation_errors)  # validator green on every turn
        assert rec.status in {"COMPLETED", "ABSTAINED"}, (q, rec.status, rec.abstain_reason)
        self.turns.append(turn_from_record(rec, req.subject, len(self.turns)))
        self.records.append(rec)
        return rec


def _top2(snap):
    ranked = sorted((d for d in snap.drivers if isinstance(d.get("position"), int)), key=lambda d: d["position"])
    return [(d["number"], d["name"].split()[-1]) for d in ranked[:3]]


@pytest.mark.parametrize("fixture", ["lv", "monaco"])
def test_driver_carry_over_and_substitution(fixture, request):
    snap = request.getfixturevalue(fixture)["current"]
    (a, na), (b, nb), (c, nc) = _top2(snap)
    t = Convo(snap)
    r1 = t.ask(f"Compare {na} and {nb} pace")
    assert r1.intent == "DRIVER_PACE" and sorted(r1.entities["drivers"]) == sorted([a, b])
    r2 = t.ask(f"What about {nc}?")  # no intent words: the previous intent carries, the reference driver stays
    assert r2.intent == "DRIVER_PACE" and r2.entities["drivers"] == [r1.entities["drivers"][0], c]
    assert "kept" in r2.entities["resolved_from"]["drivers"]
    r3 = t.ask("And how are their tyres degrading?")
    assert r3.intent == "DEGRADATION" and r3.entities["drivers"]


def test_stint_followup(lv):
    t = Convo(lv["current"])
    r1 = t.ask("Compare car 10's first and second stint")
    r2 = t.ask("and on the next stint?")
    assert r2.intent == r1.intent == "STINT_COMPARE" and r2.entities["drivers"] == [10]
    assert r2.entities["stints"] == [r1.entities["stints"][-1] + 1] and "next of stint" in r2.entities["resolved_from"]["stints"]


def test_pinned_subject_and_this_followup(lv):
    t = Convo(lv["current"])
    r1 = t.ask("Why is this provisional?", subject=SubjectRef(kind="assessment", driver=10))
    assert r1.intent == "ASSESSMENT_EXPLAIN" and r1.entities["drivers"] == [10]
    r2 = t.ask("And what does SIA say about it?")  # the pinned subject stays pinned for "it"
    assert r2.intent == "INTEGRITY_EXPLAIN" and r2.entities["drivers"] == [10]


def test_clarification_flow(lv):
    t = Convo(lv["current"])
    r1 = t.ask("Compare their pace")
    assert r1.status == "ABSTAINED" and r1.answer.clarification is not None
    r2 = t.ask("Verstappen and Norris")  # answers the clarification: intent carried, entities from this message
    assert r2.intent == "DRIVER_PACE" and sorted(r2.entities["drivers"]) == [1, 4] and r2.status == "COMPLETED"


def test_out_of_scope_cross_race(lv):
    t = Convo(lv["current"])
    for q in ("How did Verstappen do at Monaco?", "Compare this with the last race", "Who will win next year?"):
        r = t.ask(q)
        assert r.status == "ABSTAINED" and r.intent == "OUT_OF_SCOPE", q
    assert not other_race("Compare Verstappen and Norris pace in Las Vegas", lv["current"])


def test_stale_evidence_is_marked_and_withheld(lv):
    t = Convo(lv["current"])
    t.ask("Give me a race overview", snap=lv["lap2"])  # turn 1 at lap 2
    ctx = build_context(t.turns, "and now?", lv["current"], None)  # turn 2 at the live lap: live state moved on
    stale = {(s["claim"], s["reason"]) for s in ctx.stale_claims}
    assert stale and all(r in {"LIVE_STATE_MOVED_ON", "FINDING_CHANGED_OR_GONE", "ASSESSMENT_CHANGED_OR_GONE",
                               "ASSESSMENT_SUPERSEDED", "SIA_DECISION_CHANGED"} for _, r in stale)
    assert not {c["claim"] for c in ctx.prior_claims} & {c for c, _ in stale}  # stale claims are never reused
    same = build_context(t.turns, "and now?", lv["lap2"], None)  # same as-of: nothing is stale
    assert same.stale_claims == [] and same.prior_claims


def test_context_is_bounded_and_keeps_refs(lv):
    t = Convo(lv["current"])
    for _ in range(12):
        t.ask("Give me a race overview")
    ctx = build_context(t.turns, "and?", lv["current"], None)
    assert sum(len(c["text"]) + sum(len(r) for r in c["refs"]) + 40 for c in ctx.prior_claims) <= 6000
    assert all(c["refs"] for c in ctx.prior_claims)


@pytest.mark.parametrize("fixture", ["lv", "monaco"])
def test_followups_are_valid_and_answerable(fixture, request):
    snap = request.getfixturevalue(fixture)["current"]
    sugg = suggest(snap)
    assert 1 <= len(sugg) <= 4
    for s in sugg:
        intent, _ = classify(s["question"])
        assert intent.value == s["intent"] and sorted(resolve(s["question"], snap).drivers) == sorted(s["entities"]["drivers"])
        r = Convo(snap).ask(s["question"])
        assert r.intent == s["intent"]


def test_deterministic_mode_is_labelled(lv):
    r = Convo(lv["current"]).ask("Compare Verstappen and Norris pace")
    assert r.answer.analysis_mode.value == "DETERMINISTIC"
