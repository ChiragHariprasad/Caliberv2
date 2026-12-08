"""Agents v2: a LangGraph graph with typed state (Phase 4, CH-07, D6).

    collect (deterministic tools) -> consequence (LLM, else deterministic rule)
      -> skeptic (deterministic checks + optional LLM review; can only HOLD)
      -> gate (deterministic) -> explain (LLM, else template)
      -> approval (human interrupt before anything is operator-ready) -> END

Who decides: LLM nodes only PROPOSE and EXPLAIN. Every LLM output is grounded against the tools'
results for that driver (pulse.llm.grounding); a rejected or missing output is replaced by the
deterministic result and the rejection is logged in `llm_calls`. No node can mark anything
CONFIRMED or change an SIA verdict or fusion's assessment status: `Decision.assessment_status`
is copied from fusion, and the best an agent recommendation can become is OPERATOR_READY, and
only after a human approves it.
"""
from __future__ import annotations

import logging
from typing import Any

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import interrupt

from pulse.agents_v2.state import (
    ConsequenceOutput,
    Decision,
    DriverRow,
    Explanation,
    GraphState,
    Option,
    Recommendation,
    Review,
    SkepticOutput,
)
from pulse.agents_v2.tools import RaceTools
from pulse.llm.client import LLMClient, LLMUnavailable, model_large, model_small
from pulse.llm.grounding import validate_grounding
from pulse.llm.store import sha256

logger = logging.getLogger("pulse.agents_v2")

CONSEQUENCE_PROMPT = (
    "You are the Consequence agent of a Formula 1 race-strategy system. For each driver in `drivers`, "
    "choose PIT_NOW, STAY_OUT or DELAY using ONLY that driver's fields (save/lo/hi = pit-now time saving and "
    "its interval in seconds; rejoin_pos, pos_lost, gaps, tyre, age, laps_left, sia = integrity verdict). "
    "Copy net_delta_low_sec = lo and net_delta_high_sec = hi exactly (null if null). Cite the driver's "
    "pit_finding_id and assessment_id in cited_ids. Keep the rationale to one short sentence using only numbers "
    "from that driver's fields; never compute new numbers. You propose; deterministic checks and the integrity "
    "engine decide. Return exactly one recommendation for EVERY driver."
)
SKEPTIC_PROMPT = (
    "You are the Skeptic. Challenge each proposal and answer ACCEPT or HOLD per driver, with reason codes: "
    "EVIDENCE_NOT_CITED (cited lacks the driver's pit_finding_id), SIA_NOT_HEALTHY (sia is not HEALTHY), "
    "INTERVAL_INCLUDES_LOSS (a PIT_NOW whose lo is <= 0 or null), NUMBERS_MISMATCH (lo/hi differ from the "
    "driver's fields), CONTRADICTS_OTHER_DRIVER (e.g. two cars told to pit into the same rejoin position; say "
    "which in `note`). ACCEPT with no codes when none applies. Checkable codes are verified, so a false claim "
    "is discarded. You cannot approve anything; you can only hold it."
)


def verify_skeptic_claim(code: str, p: Recommendation, row: DriverRow) -> bool:
    """True if a checkable reason code is actually true; unverifiable codes stand on the Skeptic's word."""
    sim = row.tools.get("simulate_pit", {})
    if code == "EVIDENCE_NOT_CITED":
        return bool(row.pit_finding_id) and row.pit_finding_id not in p.cited_ids
    if code == "SIA_NOT_HEALTHY":
        return row.tools.get("get_integrity_verdict", {}).get("worst_state") != "HEALTHY"
    if code == "INTERVAL_INCLUDES_LOSS":
        return p.option == "PIT_NOW" and (p.net_delta_low_sec is None or p.net_delta_low_sec <= 0)
    if code == "NUMBERS_MISMATCH":
        return (p.net_delta_low_sec, p.net_delta_high_sec) != (sim.get("net_saving_low_sec"), sim.get("net_saving_high_sec"))
    return True
EXPLAIN_PROMPT = (
    "You are the Explainer. Write a short operator briefing (at most 5 sentences) of the decisions given, "
    "saying which drivers are proposed to pit, which are held and why. Use only numbers present in the input "
    "and cite the finding / assessment IDs you rely on in cited_ids. Say that proposals await human approval."
)


# ------------------------------------------------------------------ deterministic rules
def deterministic_recommendation(row: DriverRow) -> Recommendation:
    sim = row.tools.get("simulate_pit", {})
    lo, hi, net = sim.get("net_saving_low_sec"), sim.get("net_saving_high_sec"), sim.get("net_saving_sec")
    option: Option
    if net is None:
        option, why = "STAY_OUT", "pit saving is unmeasured"
    elif lo is not None and lo > 0:
        option, why = "PIT_NOW", f"the whole interval {lo} to {hi} s is a saving"
    elif net > 0:
        option, why = "DELAY", f"likely saving {net} s but the interval {lo} to {hi} s includes a loss"
    else:
        option, why = "STAY_OUT", f"expected change {net} s is not a saving"
    cited = [i for i in (row.pit_finding_id, row.assessment_id) if i]
    return Recommendation(driver_number=row.driver_number, option=option, net_delta_low_sec=lo,
                          net_delta_high_sec=hi, cited_ids=cited, rationale=f"Deterministic rule: {why}.")


def deterministic_checks(rec: Recommendation, row: DriverRow) -> list[str]:
    sim = row.tools.get("simulate_pit", {})
    sia = row.tools.get("get_integrity_verdict", {}).get("worst_state", "UNKNOWN")
    reasons = []
    if sia != "HEALTHY":
        reasons.append(f"SIA_{sia}")
    if (rec.net_delta_low_sec, rec.net_delta_high_sec) != (sim.get("net_saving_low_sec"), sim.get("net_saving_high_sec")):
        reasons.append("NUMBERS_DO_NOT_MATCH_TOOLS")
    if rec.option == "PIT_NOW":
        if rec.net_delta_low_sec is None:
            reasons.append("UNCERTAINTY_UNKNOWN")
        elif rec.net_delta_low_sec <= 0:
            reasons.append("INTERVAL_INCLUDES_LOSS")
    if row.pit_finding_id and row.pit_finding_id not in rec.cited_ids:
        reasons.append("EVIDENCE_NOT_CITED")
    return reasons


def compact_driver(r: DriverRow) -> dict[str, Any]:
    """What the model needs about one driver, with short keys (free-tier token budget). Every number
    here is copied from the tools; grounding still checks against the full tool output."""
    t = r.tools
    sim, gaps, tyre, sia = t.get("simulate_pit", {}), t.get("get_gaps", {}), t.get("get_tyre_state", {}), t.get("get_integrity_verdict", {})
    return {
        "d": r.driver_number, "pit_finding_id": r.pit_finding_id, "assessment_id": r.assessment_id,
        "save": sim.get("net_saving_sec"), "lo": sim.get("net_saving_low_sec"), "hi": sim.get("net_saving_high_sec"),
        "rejoin_pos": sim.get("rejoin_position"), "pos_lost": sim.get("positions_lost_if_pit"),
        "must_stop": sim.get("mandatory_stop_pending"), "pos": gaps.get("position"),
        "gap_ahead": gaps.get("gap_ahead_sec"), "gap_behind": gaps.get("gap_behind_sec"),
        "tyre": tyre.get("compound"), "age": tyre.get("stint_age_laps"), "laps_left": tyre.get("laps_remaining"),
        "sia": sia.get("worst_state"),
    }


def _call_record(node: str, res: Any, accepted: bool, rejection: str | None) -> dict[str, Any]:
    return {"interpretation": "INFERRED", "provider": "LLM_GENERATED", "node": node, "record_key": res.key, "model": res.model, "source": res.source,
            "prompt_hash": res.prompt_hash, "input_hash": res.input_hash,
            "tokens_in": res.usage.get("prompt_tokens", 0), "tokens_out": res.usage.get("completion_tokens", 0),
            "latency_ms": round(res.latency_ms, 1), "accepted": accepted, "rejection": rejection}


def _unavailable_record(node: str, e: LLMUnavailable) -> dict[str, Any]:
    return {"interpretation": "INFERRED", "provider": "LLM_GENERATED", "node": node, "record_key": None, "accepted": False, "rejection": f"LLM_UNAVAILABLE:{e.reason}"}


def output_hash(state: GraphState | dict[str, Any]) -> str:
    s = state if isinstance(state, dict) else state.model_dump(mode="json")
    return sha256({"proposals": s["proposals"], "reviews": s["reviews"], "decisions": s["decisions"],
                   "explanation": s["explanation"]})


# ------------------------------------------------------------------ graph
def build_graph(tools: RaceTools, llm: LLMClient | None, *, checkpointer: Any = None):
    """Compile the graph over the given tools and LLM client (None = deterministic only)."""

    async def collect(state: GraphState) -> dict[str, Any]:
        drivers = state.trigger.get("drivers") or []
        rows = []
        known: set[str] = set()
        for dn in drivers:
            t = {
                "get_gaps": tools.get_gaps(dn),
                "get_tyre_state": tools.get_tyre_state(dn),
                "simulate_pit": tools.simulate_pit(dn, state.condition),
                "get_integrity_verdict": tools.get_integrity_verdict(dn),
            }
            pit_id = state.trigger.get("pit_findings", {}).get(str(dn))
            a_id, a_status = (state.trigger.get("assessments", {}).get(str(dn)) or [None, None])
            rows.append(DriverRow(driver_number=dn, tools=t, pit_finding_id=pit_id, assessment_id=a_id,
                                  assessment_status=a_status))
            known.update(i for i in (pit_id, a_id) if i)
            known.update(v["id"] for v in t["get_integrity_verdict"]["by_contract"].values() if v.get("id"))
        if state.trigger.get("finding_id"):
            known.add(state.trigger["finding_id"])
        return {"rows": rows, "known_ids": sorted(known), "node_log": [f"{state.trace_id} collect: {len(rows)} drivers"]}

    async def consequence(state: GraphState) -> dict[str, Any]:
        det = {r.driver_number: deterministic_recommendation(r) for r in state.rows}
        calls: list[dict[str, Any]] = []
        chosen = dict(det)
        source = "DETERMINISTIC"
        if state.use_llm and llm is not None and state.rows:
            payload = {"condition": state.condition, "lap": state.trigger.get("lap"),
                       "drivers": [compact_driver(r) for r in state.rows]}
            try:
                res = await llm.structured(model=model_large(), system=CONSEQUENCE_PROMPT, user_payload=payload,
                                           output=ConsequenceOutput, max_tokens=4096)
                rows = {r.driver_number: r for r in state.rows}
                accepted_drivers: set[int] = set()
                rejected = []
                for rec in res.output.recommendations:
                    row = rows.get(rec.driver_number)
                    if row is None:
                        rejected.append(f"driver {rec.driver_number}: not in the exposure table")
                        continue
                    own_ids = {x for x in (row.pit_finding_id, row.assessment_id) if x}
                    if not row.pit_finding_id and state.trigger.get("finding_id"):
                        own_ids.add(state.trigger["finding_id"])
                    own_ids.update(v["id"] for v in row.tools.get("get_integrity_verdict", {}).get("by_contract", {}).values() if v.get("id"))
                    rep = validate_grounding(rec, known_ids=own_ids,
                                             tool_results=[row.tools, state.trigger.get("lap")])
                    sim = row.tools.get("simulate_pit", {})
                    exact = (rec.net_delta_low_sec, rec.net_delta_high_sec) == (sim.get("net_saving_low_sec"), sim.get("net_saving_high_sec"))
                    cited = bool(rec.cited_ids) and (not row.pit_finding_id or row.pit_finding_id in rec.cited_ids)
                    if rep.ok and exact and cited:
                        chosen[rec.driver_number] = rec
                        accepted_drivers.add(rec.driver_number)
                    else:
                        rejected.append(f"driver {rec.driver_number}: {rep.reason if not rep.ok else 'missing citation or incorrect interval'}")
                accepted = len(accepted_drivers)
                source = "LLM" if accepted == len(rows) else ("LLM_PARTIAL" if accepted else "DETERMINISTIC_FALLBACK")
                calls.append(_call_record("consequence", res, accepted > 0, "; ".join(rejected) or None))
                if rejected:
                    logger.warning("%s consequence: grounding rejected %s", state.trace_id, rejected)
            except LLMUnavailable as e:
                calls.append(_unavailable_record("consequence", e))
                source = f"DETERMINISTIC_FALLBACK:{e.reason}"
        return {"proposals": [chosen[r.driver_number] for r in state.rows], "proposal_source": source,
                "llm_calls": calls, "node_log": [f"{state.trace_id} consequence: {source}"]}

    async def skeptic(state: GraphState) -> dict[str, Any]:
        rows = {r.driver_number: r for r in state.rows}
        holds = {p.driver_number: deterministic_checks(p, rows[p.driver_number]) for p in state.proposals}
        calls: list[dict[str, Any]] = []
        source = "DETERMINISTIC"
        if state.use_skeptic and state.use_llm and llm is not None and state.proposals:
            payload = {"proposals": [{"d": p.driver_number, "option": p.option, "lo": p.net_delta_low_sec,
                                      "hi": p.net_delta_high_sec, "cited": p.cited_ids} for p in state.proposals],
                       "drivers": [compact_driver(r) for r in state.rows]}
            try:
                res = await llm.structured(model=model_small(), system=SKEPTIC_PROMPT, user_payload=payload,
                                           output=SkepticOutput)
                rep = validate_grounding(res.output, known_ids=set(state.known_ids), tool_results=payload)
                refuted = []
                if rep.ok:
                    props = {p.driver_number: p for p in state.proposals}
                    for rv in res.output.reviews:
                        if rv.verdict != "HOLD" or rv.driver_number not in holds:
                            continue
                        for code in rv.reasons:
                            if verify_skeptic_claim(code, props[rv.driver_number], rows[rv.driver_number]):
                                holds[rv.driver_number].append(f"SKEPTIC:{code}" + (f" ({rv.note[:80]})" if rv.note and code == "CONTRADICTS_OTHER_DRIVER" else ""))
                            else:
                                refuted.append(f"{rv.driver_number}:{code}")
                    source = "DETERMINISTIC+LLM"
                calls.append(_call_record("skeptic", res, rep.ok, None if rep.ok else rep.reason)
                             | {"refuted_claims": refuted})
                if refuted:
                    logger.info("%s skeptic: discarded refuted claims %s", state.trace_id, refuted)
            except LLMUnavailable as e:
                calls.append(_unavailable_record("skeptic", e))
                source = f"DETERMINISTIC:{e.reason}"
        reviews = [Review(driver_number=d, verdict="HOLD" if r else "ACCEPT", reasons=r) for d, r in holds.items()]
        return {"reviews": reviews, "review_source": source, "llm_calls": calls,
                "node_log": [f"{state.trace_id} skeptic: {source}, {sum(1 for r in reviews if r.verdict == 'HOLD')} held"]}

    async def gate(state: GraphState) -> dict[str, Any]:
        rows = {r.driver_number: r for r in state.rows}
        rv = {r.driver_number: r for r in state.reviews}
        decisions = []
        for p in state.proposals:
            r = rv[p.driver_number]
            row = rows[p.driver_number]
            decisions.append(Decision(
                driver_number=p.driver_number, option=p.option, net_delta_low_sec=p.net_delta_low_sec,
                net_delta_high_sec=p.net_delta_high_sec,
                status="HELD" if r.verdict == "HOLD" else "PROPOSED_AWAITING_APPROVAL",
                hold_reasons=r.reasons,
                assessment_id=row.assessment_id, assessment_status=row.assessment_status,
                proposal_source=state.proposal_source,
            ))
        return {"decisions": decisions, "node_log": [f"{state.trace_id} gate: {sum(d.status != 'HELD' for d in decisions)} proposed"]}

    async def explain(state: GraphState) -> dict[str, Any]:
        lap = state.trigger.get("lap")
        proposed = [d for d in state.decisions if d.status == "PROPOSED_AWAITING_APPROVAL"]
        held = [d for d in state.decisions if d.status == "HELD"]
        template = (
            f"{state.condition} on lap {lap}: {len(state.decisions)} drivers evaluated. "
            + (f"Awaiting approval: {', '.join('#%d %s (%s to %s s)' % (d.driver_number, d.option, d.net_delta_low_sec, d.net_delta_high_sec) for d in proposed)}. " if proposed else "Nothing awaiting approval. ")
            + (f"Held: {', '.join('#%d (%s)' % (d.driver_number, ', '.join(d.hold_reasons[:2])) for d in held)}." if held else "")
        )
        calls: list[dict[str, Any]] = []
        text, cited, source = template, [i for d in state.decisions for i in (d.assessment_id,) if i], "TEMPLATE"
        if state.use_llm and llm is not None and state.decisions:
            payload = {"condition": state.condition, "lap": lap,
                       "decisions": [{"d": d.driver_number, "option": d.option, "lo": d.net_delta_low_sec,
                                      "hi": d.net_delta_high_sec, "status": d.status, "why_held": d.hold_reasons[:3],
                                      "assessment_id": d.assessment_id} for d in state.decisions]}
            try:
                res = await llm.structured(model=model_large(), system=EXPLAIN_PROMPT, user_payload=payload,
                                           output=Explanation)
                tool_nums = [payload, [r.tools for r in state.rows]]
                rep = validate_grounding(res.output, known_ids=set(state.known_ids), tool_results=tool_nums)
                accepted = rep.ok and bool(res.output.cited_ids)
                if accepted:
                    text, cited, source = res.output.narrative, res.output.cited_ids, "LLM"
                calls.append(_call_record("explain", res, accepted, None if accepted else (rep.reason if not rep.ok else "missing citation")))
            except LLMUnavailable as e:
                calls.append(_unavailable_record("explain", e))
                source = f"TEMPLATE:{e.reason}"
        return {"explanation": text, "explanation_cited_ids": cited, "explanation_source": source,
                "llm_calls": calls, "node_log": [f"{state.trace_id} explain: {source}"]}

    async def approval(state: GraphState) -> dict[str, Any]:
        pending = [d.driver_number for d in state.decisions if d.status == "PROPOSED_AWAITING_APPROVAL"]
        if not state.require_approval or not pending:
            return {"node_log": [f"{state.trace_id} approval: nothing pending"]}
        answer = interrupt({"trace_id": state.trace_id, "pending_drivers": pending})
        approved = set(answer.get("approve") or [])
        rejected = set(answer.get("reject") or [])
        decisions = []
        for d in state.decisions:
            if d.status == "PROPOSED_AWAITING_APPROVAL" and d.driver_number in approved:
                d = d.model_copy(update={"status": "OPERATOR_READY"})
            elif d.status == "PROPOSED_AWAITING_APPROVAL" and d.driver_number in rejected:
                d = d.model_copy(update={"status": "REJECTED_BY_OPERATOR"})
            decisions.append(d)
        return {"decisions": decisions, "approval": answer,
                "node_log": [f"{state.trace_id} approval: approved {sorted(approved)} rejected {sorted(rejected)}"]}

    g = StateGraph(GraphState)
    for name, fn in (("collect", collect), ("consequence", consequence), ("skeptic", skeptic),
                     ("gate", gate), ("explain", explain), ("approval", approval)):
        g.add_node(name, fn)
    g.add_edge(START, "collect")
    g.add_edge("collect", "consequence")
    g.add_edge("consequence", "skeptic")
    g.add_edge("skeptic", "gate")
    g.add_edge("gate", "explain")
    g.add_edge("explain", "approval")
    g.add_edge("approval", END)
    return g.compile(checkpointer=checkpointer or InMemorySaver())
