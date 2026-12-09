"""Deterministic engine (benchmark Arm A and the fallback): intent → fixed plan template → tools → templated,
validated answer. analysis_mode=DETERMINISTIC (or DETERMINISTIC_FALLBACK when standing in for a failed LLM run)."""
from __future__ import annotations

import asyncio
from typing import Any, Callable

from pulse.analyst.domain.answer import AnalysisMode, Clarification, DraftAnswer
from pulse.analyst.domain.claims import Claim, ClaimValue
from pulse.analyst.domain.evidence import EvidenceClass
from pulse.analyst.domain.lifecycle import Lifecycle, State
from pulse.analyst.domain.plan import Plan, PlanStep, Policy
from pulse.analyst.engine.protocol import AnalystRequest, ExecutionRecord, PlanRunner, _finish, guarded, review
from pulse.analyst.entities import Entities, resolve
from pulse.analyst.intents import IntentClass, classify
from pulse.analyst.snapshot import EvidenceSnapshot
from pulse.analyst.tools.spec import ToolResult
from pulse.analyst.verify.grounding import finalize, validate

EXAMPLES = ["Give me a race overview", "How is car 10's pace?", "Why is driver 10's card provisional?", "What is the SIA verdict for driver 10's lap times?"]
# A replan may only narrow to the evidence behind the failed step; the answer is then PARTIAL and says what failed.
REPLAN_FALLBACK = {"compare_stint_performance": "get_driver_stints", "get_stint_performance": "get_driver_stints"}


class NeedClarification(Exception):
    def __init__(self, c: dict) -> None:
        super().__init__(c.get("reason"))
        self.c = c


def _need_driver(e: Entities, snap: EvidenceSnapshot, n: int = 1) -> list[int]:
    if len(e.drivers) >= n:
        return e.drivers[:n]
    raise NeedClarification({"reason": "NEEDS_DRIVER", "question": "Which driver do you mean?",
                             "options": [f"#{d.get('number')} {d.get('name')}" for d in snap.drivers][:20]})


def plan_for(intent: IntentClass, e: Entities, snap: EvidenceSnapshot) -> list[PlanStep]:
    S = lambda i, tool, args=None, dep=(), why="": PlanStep(step_id=f"s{i}", tool_id=tool, args=args or {}, depends_on=list(dep), purpose=why)  # noqa: E731
    if intent == IntentClass.SESSION_OVERVIEW:
        return [S(1, "get_session_summary"), S(2, "get_race_status"), S(3, "get_integrity_findings")]
    if intent == IntentClass.DRIVER_PACE:
        if len(e.drivers) > 2:  # never silently drop a named driver
            raise NeedClarification({"reason": "TOO_MANY_DRIVERS", "question": "I compare two drivers at a time. Which two?",
                                     "options": [f"#{x} vs #{y}" for i, x in enumerate(e.drivers) for y in e.drivers[i + 1:]][:6]})
        if len(e.drivers) == 2:
            a, b = e.drivers
            window = {"lap_from": e.lap_from, "lap_to": e.lap_to or e.lap_from} if e.lap_from else {}
            return [S(1, "compare_driver_pace", {"driver_a": a, "driver_b": b, **window})]
        (d,) = _need_driver(e, snap)
        lh = {"driver": d, **({"lap_from": e.lap_from, "lap_to": e.lap_to} if e.lap_from else {})}
        return [S(1, "get_vehicle_response", {"driver": d}), S(2, "get_driver_lap_history", lh)]
    if intent == IntentClass.STINT_COMPARE:
        (d,) = _need_driver(e, snap)
        a, b = e.stints[:2] if len(e.stints) >= 2 else (e.stints[0], e.stints[0] + 1) if e.stints else (1, 2)
        if a == b:  # comparing a stint with itself says nothing
            b = a + 1
        return [S(1, "get_driver_stints", {"driver": d}), S(2, "compare_stint_performance", {"driver": d, "stint_a": a, "stint_b": b}, ["s1"])]
    if intent == IntentClass.DEGRADATION:
        (d,) = _need_driver(e, snap)
        return [S(1, "get_tyre_degradation", {"driver": d}), S(2, "get_uncertainty_details", {"driver": d})]
    if intent == IntentClass.PIT_WINDOW:
        (d,) = _need_driver(e, snap)
        return [S(1, "get_pit_window_assessment", {"driver": d}), S(2, "explain_assessment_status", {"driver": d})]
    if intent == IntentClass.NEUTRALISATION_IMPACT:
        steps = [S(1, "get_race_control_timeline")]
        if e.drivers:
            steps.append(S(2, "get_neutralisation_impact", {"driver": e.drivers[0]}))
        return steps
    if intent == IntentClass.RACE_CONTROL:
        if e.lap_from:
            return [S(1, "get_session_event_window", {"lap_from": e.lap_from, "lap_to": e.lap_to or e.lap_from})]
        return [S(1, "get_race_control_timeline")]
    if intent == IntentClass.ASSESSMENT_EXPLAIN:
        (d,) = _need_driver(e, snap)
        return [S(1, "explain_assessment_status", {"driver": d}), S(2, "get_fusion_findings", {"driver": d})]
    if intent == IntentClass.INTEGRITY_EXPLAIN:
        if e.drivers:
            args = {"contract_id": e.contract_id or "lap_time", "driver": e.drivers[0], **({"lap": e.lap_to} if e.lap_to else {})}
            return [S(1, "get_sia_verdict", args), S(2, "get_integrity_findings", {"driver": e.drivers[0]})]
        return [S(1, "get_integrity_findings")]
    if intent == IntentClass.EVIDENCE_LOOKUP:
        (d,) = _need_driver(e, snap)
        return [S(1, "get_evidence_references", {"driver": d})]
    raise NeedClarification({"reason": "UNSUPPORTED_INTENT", "question": "I can answer questions like these:", "options": EXAMPLES})


class Builder:
    """Accumulates claims and marked sentences; every sentence it writes carries its claim marker."""

    def __init__(self, snap: EvidenceSnapshot) -> None:
        self.snap = snap
        self.claims: list[Claim] = []
        self.sentences: list[str] = []
        self.caveats: list[str] = []
        self.unanswered: list[str] = []

    def name(self, n: int | None) -> str:
        d = self.snap.driver(n) if n is not None else None
        return f"{d.get('name')} (#{n})" if d and d.get("name") else f"car #{n}"

    def say(self, text: str, r: ToolResult, cls: EvidenceClass | None = None, values: dict[str, Any] | None = None,
            refs: list[str] | None = None, artifacts: list[str] | None = None) -> str:
        cid = f"c{len(self.claims) + 1}"
        klass = cls or r.evidence_class
        ref_ids = refs if refs is not None else [x.ref_id for x in r.evidence_refs][:6]
        cited_status = {x.sia_status for x in r.evidence_refs if x.ref_id in ref_ids}
        if klass == EvidenceClass.INTEGRITY_VERIFIED and (r.integrity_status != "HEALTHY" or cited_status != {"HEALTHY"}
                                                          or "SIA_DECISION_NOT_FINAL" in r.warnings):
            klass = EvidenceClass.DETERMINISTIC_CALCULATION
        if not ref_ids and klass not in {EvidenceClass.UNAVAILABLE, EvidenceClass.UNCERTAIN}:
            klass = EvidenceClass.UNAVAILABLE
        vals = [ClaimValue(name=k, value=v, ref=ref_ids[0] if ref_ids else None) for k, v in (values or {}).items() if v is not None]
        self.claims.append(Claim(id=cid, text=text, evidence_class=klass, evidence_refs=ref_ids, values=vals, artifact_ids=artifacts or []))
        body, end = (text[:-1], text[-1]) if text[-1:] in ".!?" else (text, ".")
        self.sentences.append(f"{body} [[{cid}]]{end}")
        for w in r.warnings:
            if w not in self.caveats:
                self.caveats.append(w)
        if r.integrity_status not in {"HEALTHY", "NOT_APPLICABLE"}:
            msg = f"SIA integrity status for this evidence: {r.integrity_status}"
            if msg not in self.caveats:
                self.caveats.append(msg)
        return cid

    def draft(self, status: str = "ANSWERED") -> DraftAnswer:
        if not self.claims:
            return DraftAnswer(status="ABSTAIN", narrative="I can't establish that from the available evidence.",
                               caveats=self.caveats, unanswered=self.unanswered)
        return DraftAnswer(status=status, narrative=" ".join(self.sentences), claims=self.claims, caveats=self.caveats[:12],
                           unanswered=self.unanswered)


def _f(x: Any, nd: int = 3) -> str:
    return f"{x:.{nd}f}".rstrip("0").rstrip(".") if isinstance(x, float) else str(x)


def render(intent: IntentClass, results: dict[str, ToolResult], b: Builder) -> None:
    ok = {r.tool_id: r for r in results.values() if r.ok}
    R: Callable[[str], ToolResult | None] = ok.get
    if (r := R("get_session_summary")):
        d = r.data
        b.say(f"At lap {d['lap']} of {d['total_laps']}, the {d['session_name']} status is {d['status']}.", r,
              values={"lap": d["lap"], "total_laps": d["total_laps"]})
        if d.get("leader"):
            b.say(f"{b.name(d['leader']['driver'])} is the race leader.", r, values={"leader.driver": d["leader"]["driver"]})
    if (r := R("get_race_status")) and not R("get_session_summary"):
        b.say(f"The race is on lap {r.data['lap']} of {r.data['total_laps']}.", r, values={"lap": r.data["lap"]})
    if (r := R("get_integrity_findings")):
        c = r.data.get("state_counts") or {}
        parts = ", ".join(f"{v} {k.lower()}" for k, v in sorted(c.items()))
        who = f" for {b.name(r.data['driver'])}" if r.data.get("driver") else ""
        b.say(f"SIA has evaluated {r.data['decision_count']} integrity decisions{who}: {parts}.", r,
              values={"decision_count": r.data["decision_count"], **{f"state_counts.{k}": v for k, v in c.items()}})
    if (r := R("compare_driver_pace")):
        a, c, gap = r.data["a"], r.data["b"], r.data["mean_gap_sec"]
        span = f"lap {r.data['first_lap']}" if r.data["n_laps"] == 1 else f"laps {r.data['first_lap']} to {r.data['last_lap']}"
        laps_word = "lap" if r.data["n_laps"] == 1 else "laps"
        b.say(f"Over the {r.data['n_laps']} green-flag {laps_word} both completed ({span}), {b.name(a['driver'])} averaged "
              f"{_f(a['mean_lap_time_sec'])} s and {b.name(c['driver'])} averaged {_f(c['mean_lap_time_sec'])} s.", r,
              values={"n_laps": r.data["n_laps"], "first_lap": r.data["first_lap"], "last_lap": r.data["last_lap"],
                      "a.mean_lap_time_sec": a["mean_lap_time_sec"], "b.mean_lap_time_sec": c["mean_lap_time_sec"]})
        if r.data.get("faster"):
            b.say(f"{b.name(r.data['faster'])} was faster by {_f(abs(gap))} s on average.", r,
                  values={"faster": r.data["faster"], "mean_gap_sec": gap})
    if (r := R("get_vehicle_response")) and r.data.get("lap") is not None:
        d = r.data
        b.say(f"{b.name(d['driver'])} set {_f(d['lap_time_sec'])} s on lap {d['lap']}.", r, cls=EvidenceClass.DIRECT_OBSERVATION,
              values={"lap": d["lap"], "lap_time_sec": d["lap_time_sec"]})
        if d.get("baseline_sec") is not None:
            b.say(f"That is {_f(d['pace_delta_sec'])} s against a {_f(d['baseline_sec'])} s clean-air baseline.", r,
                  values={"pace_delta_sec": d["pace_delta_sec"], "baseline_sec": d["baseline_sec"]})
        else:
            b.unanswered.append("No calibrated clean-air baseline exists yet for this driver.")
    if (r := R("get_driver_lap_history")) and r.data.get("items") and not R("get_vehicle_response"):
        it = r.data["items"]
        b.say(f"{r.data['total_items']} lap times are recorded for {b.name(r.data['driver'])}, from lap {it[0]['lap']} to lap {it[-1]['lap']}.", r,
              values={"total_items": r.data["total_items"], "items.0.lap": it[0]["lap"], "items.-1.lap": it[-1]["lap"]}, artifacts=[a.artifact_id for a in r.artifacts])
    if (r := R("get_driver_stints")) and not R("compare_stint_performance"):
        it = r.data.get("items") or []
        b.say(f"{b.name(r.data['driver'])} is on stint {r.data['current_stint']} on the {r.data['current_compound']} compound.", r,
              cls=EvidenceClass.DIRECT_OBSERVATION, values={"current_stint": r.data["current_stint"]})
        if len(it) < 2:
            b.unanswered.append("Fewer than two stints with degradation estimates are recorded, so stints cannot be compared yet.")
    if (r := R("compare_stint_performance")):
        a, c = r.data["a"], r.data["b"]
        b.say(f"Stint {a['stint_seq']} on {a['compound']} degraded at {_f(a['slope_sec_per_lap'])} s/lap and stint {c['stint_seq']} on "
              f"{c['compound']} at {_f(c['slope_sec_per_lap'])} s/lap.", r,
              values={"a.slope_sec_per_lap": a["slope_sec_per_lap"], "b.slope_sec_per_lap": c["slope_sec_per_lap"]})
    if (r := R("get_tyre_degradation")):
        if r.data.get("slope_sec_per_lap") is not None:
            d = r.data
            b.say(f"{b.name(d['driver'])}'s {d['compound']} tyres are losing {_f(d['slope_sec_per_lap'])} s per lap after fuel correction, "
                  f"from {d['sample_laps']} laps.", r, values={"slope_sec_per_lap": d["slope_sec_per_lap"], "sample_laps": d["sample_laps"]})
        else:
            b.unanswered.append("No degradation estimate has been recorded for this driver yet.")
    if (r := R("get_pit_window_assessment")):
        d = r.data
        if d.get("net_time_saving_sec") is not None:
            b.say(f"The pit-window model gives {b.name(d['driver'])} a net saving of {_f(d['net_time_saving_sec'])} s "
                  f"(+/- {_f(d['uncertainty_sec'])} s) for a stop under {d['neutralisation_mode']}, with calibration {d['calibration_status']}.", r,
                  values={"net_time_saving_sec": d["net_time_saving_sec"], "uncertainty_sec": d["uncertainty_sec"]})
            b.caveats.append("Assumptions: " + "; ".join(d.get("assumptions") or ["see calibration status"]))
        else:
            b.unanswered.append("No pit-window evaluation is recorded for this driver.")
    if (r := R("explain_assessment_status")) and r.data.get("status"):
        d = r.data
        b.say(f"{b.name(d['driver'])}'s assessment is {d['status']}: the rule is that {d['rule']}.", r, values={"status": d["status"]})
        if d.get("reasons"):
            b.say(f"The recorded reasons are {', '.join(dict.fromkeys(str(x).split(':')[0] for x in d['reasons']))}.", r)
    if (r := R("get_fusion_findings")) and r.data.get("items"):
        types = sorted({i["type"] for i in r.data["items"]})
        noun = "agent finding" if r.data["total_items"] == 1 else "agent findings"
        b.say(f"It is built from {r.data['total_items']} {noun} ({', '.join(types)}).", r, values={"total_items": r.data["total_items"]})
    if (r := R("get_sia_verdict")):
        c = r.data.get("state_counts") or {}
        if c:
            parts = ", ".join(f"{v} {k.lower()}" for k, v in sorted(c.items()))
            b.say(f"For contract {r.data['contract_id']}, SIA holds {parts} decisions in this scope.", r, values={f"state_counts.{k}": v for k, v in c.items()})
        else:
            b.unanswered.append("SIA has no decision for that contract and scope yet.")
    if (r := R("get_race_control_timeline") or R("get_session_event_window")):
        items = r.data.get("items") or []
        if items:
            kinds = r.data.get("event_types") or []
            b.say(f"{r.data['total_items']} race-control events are recorded ({', '.join(kinds[:5])}).", r, values={"total_items": r.data["total_items"]})
    if (r := R("get_neutralisation_impact")) and r.data.get("items"):
        b.say(f"{b.name(r.data['driver'])} has {r.data['total_items']} recorded neutralisation exposures.", r, values={"total_items": r.data["total_items"]})
    if (r := R("get_evidence_references")) and r.data.get("items"):
        b.say(f"{r.data['total_items']} evidence items are recorded for {b.name(r.data['driver'])}.", r, values={"total_items": r.data["total_items"]})


class DeterministicEngine:
    name = "deterministic"

    def __init__(self, mode: AnalysisMode = AnalysisMode.DETERMINISTIC) -> None:
        self.mode = mode

    async def run(self, request: AnalystRequest, snapshot: EvidenceSnapshot, policy: Policy, cancel: asyncio.Event,
                  record: ExecutionRecord, fallback_reason: str | None = None) -> ExecutionRecord:
        record.analysis_mode = self.mode
        record.as_of = snapshot.as_of.as_dict()
        lc = Lifecycle(on_change=lambda s: record.emit("state", s.value))

        async def body() -> None:
            lc.to(State.INTERPRETING)
            intent, entities = interpret(request, snapshot)
            record.intent, record.entities = intent.value, entities.as_dict()
            if intent == IntentClass.OUT_OF_SCOPE:
                return _abstain(record, lc, snapshot, "OUT_OF_SCOPE", "That is outside what I can answer about this session.", fallback_reason)
            if entities.clarification:
                return _clarify(record, lc, snapshot, entities.clarification, fallback_reason)
            lc.to(State.PLANNING)
            try:
                plan = Plan(plan_id=f"tmpl-{intent.value.lower()}", steps=plan_for_compound(intent, request, entities, snapshot))
            except NeedClarification as nc:
                return _clarify(record, lc, snapshot, nc.c, fallback_reason)
            record.plan_id, record.plan = plan.plan_id, plan.model_dump()
            record.emit("plan", record.plan)
            runner = PlanRunner(snapshot, policy, cancel, record)
            lc.to(State.EXECUTING)
            results = await runner.run_plan(plan)
            lc.to(State.REVIEWING)
            verdict, why = review(results)
            failed_first = why
            while verdict == "replan" and record.replans < policy.max_replans:
                record.replans += 1
                lc.to(State.REPLANNING)
                steps = [s.model_copy(update={"tool_id": REPLAN_FALLBACK[s.tool_id], "args": {"driver": s.args.get("driver") or s.args.get("driver_a")}, "depends_on": []})
                         for s in plan.steps if s.tool_id in REPLAN_FALLBACK]
                if not steps:
                    break
                plan = Plan(plan_id=f"{plan.plan_id}-r{record.replans}", steps=steps)
                record.emit("plan", plan.model_dump())
                lc.to(State.EXECUTING)
                results = {**results, **{f"r{record.replans}{k}": v for k, v in (await runner.run_plan(plan)).items()}}
                lc.to(State.REVIEWING)
                verdict, why = review({k: v for k, v in results.items() if k.startswith(f"r{record.replans}")})
            if verdict in {"abstain", "replan"}:
                return _abstain(record, lc, snapshot, why or "INSUFFICIENT_EVIDENCE", "I can't establish that from the available evidence.", fallback_reason)
            b = Builder(snapshot)
            render(intent, results, b)
            if record.replans:  # the original step failed: say so, never present the fallback as the answer
                b.unanswered.append(f"The requested comparison could not be computed ({failed_first}); only the underlying evidence is shown.")
            draft = b.draft("PARTIAL" if verdict == "partial" or b.unanswered else "ANSWERED")
            lc.to(State.VALIDATING)
            checked, errors = validate(draft, runner.trace, snapshot)
            record.validation_errors = errors
            if errors or checked is None:
                return _abstain(record, lc, snapshot, "VALIDATION_FAILED", "I can't give a verified answer to that.", fallback_reason)
            record.answer = finalize(checked, runner.trace, snapshot, self.mode, record.execution_id, fallback_reason)
            if checked.status == "ABSTAIN":
                record.abstain_reason = "INSUFFICIENT_EVIDENCE"
                lc.to(State.ABSTAINED)
            else:
                lc.to(State.COMPLETED)
            _finish(record, lc, lc.state, None)

        return await guarded(record, lc, policy, cancel, body)


def interpret(request: AnalystRequest, snapshot: EvidenceSnapshot) -> tuple[IntentClass, Entities]:
    from pulse.analyst.conversation.context import TurnContext, apply_followup, other_race

    intent, _hits = classify(request.question)
    if intent != IntentClass.OUT_OF_SCOPE and other_race(request.question, snapshot):
        intent = IntentClass.OUT_OF_SCOPE  # v1: a thread is bound to one session; no cross-race answers
    entities = resolve(request.question, snapshot, carry=request.carry)
    if request.carry_intent and intent not in {IntentClass.OUT_OF_SCOPE}:  # a follow-up ("what about driver 4?")
        if intent == IntentClass.UNKNOWN:
            intent = IntentClass(request.carry_intent)
        apply_followup(request.question, entities, TurnContext(carry=request.carry, carry_intent=request.carry_intent))
    sub = request.subject
    if sub is not None:  # a pinned subject pre-resolves entities; it never invents them
        if sub.driver is not None and sub.driver in snapshot.driver_numbers() and not entities.drivers:
            entities.drivers = [sub.driver]
            entities.resolved_from["drivers"] = f"pinned subject {sub.kind}"
            entities.clarification = None if entities.clarification and entities.clarification.get("reason") == "NEEDS_DRIVER" else entities.clarification
        if sub.lap is not None and entities.lap_from is None:
            entities.lap_from = entities.lap_to = sub.lap
        if sub.contract_id and not entities.contract_id:
            entities.contract_id = sub.contract_id
        if intent in {IntentClass.UNKNOWN, IntentClass.COMPOUND} or (intent == IntentClass.DRIVER_PACE and sub.kind != "lap"):
            intent = {"assessment": IntentClass.ASSESSMENT_EXPLAIN, "integrity_cell": IntentClass.INTEGRITY_EXPLAIN, "stint": IntentClass.STINT_COMPARE,
                      "lap": IntentClass.DRIVER_PACE, "driver": IntentClass.DRIVER_PACE, "finding": IntentClass.EVIDENCE_LOOKUP,
                      "race_control_event": IntentClass.RACE_CONTROL}[sub.kind] if intent != IntentClass.DRIVER_PACE else intent
    if intent == IntentClass.UNKNOWN:
        entities.clarification = entities.clarification or {"reason": "NEEDS_CLARIFICATION", "question": "I can answer questions like these:",
                                                            "options": EXAMPLES}
    return intent, entities


def plan_for_compound(intent: IntentClass, request: AnalystRequest, e: Entities, snap: EvidenceSnapshot) -> list[PlanStep]:
    if intent != IntentClass.COMPOUND:
        return plan_for(intent, e, snap)
    _, hits = classify(request.question)
    steps: list[PlanStep] = []
    for h in hits[:2]:
        for st in plan_for(h, e, snap):
            steps.append(st.model_copy(update={"step_id": f"s{len(steps) + 1}",
                                               "depends_on": [f"s{len(steps)}"] if st.depends_on else []}))
    if not steps:  # nothing in this message names the parts: ask, never build an empty plan
        raise NeedClarification({"reason": "NEEDS_CLARIFICATION", "question": "I can answer questions like these:", "options": EXAMPLES})
    return steps[:8]


def _abstain(record: ExecutionRecord, lc: Lifecycle, snap: EvidenceSnapshot, reason: str, text: str, fallback_reason: str | None,
             clarification: dict | None = None) -> None:
    record.abstain_reason = reason
    draft = DraftAnswer(status="ABSTAIN", narrative=text, clarification=Clarification(**clarification) if clarification else None)
    record.answer = finalize(draft, [], snap, record.analysis_mode, record.execution_id, fallback_reason)
    _finish(record, lc, State.ABSTAINED, reason)


def _clarify(record: ExecutionRecord, lc: Lifecycle, snap: EvidenceSnapshot, c: dict, fallback_reason: str | None) -> None:
    _abstain(record, lc, snap, "NEEDS_CLARIFICATION", c.get("question", "Can you clarify?"), fallback_reason,
             {"reason": c.get("reason", "NEEDS_CLARIFICATION"), "question": c.get("question", ""), "options": c.get("options", [])})
