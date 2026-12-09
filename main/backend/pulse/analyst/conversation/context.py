"""Per-turn context from STRUCTURED thread state (Phase 10.3/10.4): resolved entities (with the turn that resolved them),
the pinned subject, and the previous turns' validated claims with refs — never raw prose.

Memory layers stay separate: request (AnalystRequest), execution (ExecutionRecord), thread (TurnState list, bounded),
session/driver facts (always re-read from the authoritative snapshot of THIS turn, never from memory). Prior claims are
context, not evidence: every turn re-fetches its own evidence, and a prior claim whose refs changed at the new as-of is
marked STALE and withheld."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

from pulse.analyst.conversation.thread import TurnState
from pulse.analyst.domain.evidence import EvidenceRef, content_hash
from pulse.analyst.domain.subject import SubjectRef
from pulse.analyst.entities import Entities
from pulse.analyst.snapshot import EvidenceSnapshot

MAX_CONTEXT_CHARS = 6000  # ~1500 tokens of prior claims for the LLM engine; refs are kept, text is cut first
FOLLOW_UP = re.compile(r"^\s*(and|what about|how about|same for|now|also|then)\b|\b(instead|as well|too)\??\s*$", re.I)
# "this/it/that" are not here: on a new topic they silently narrowed the answer to the last turn's driver and laps
PRONOUN = re.compile(r"\b(he|his|him|they|their|them|that driver|same driver)\b", re.I)
SUBJECT_WORDS = re.compile(r"\b(this|it|that|this card|this cell|this one)\b", re.I)

# Places other than the bound session. Cross-race questions are out of scope in v1 (ADR: one thread = one run).
VENUES = ("monaco", "las vegas", "silverstone", "monza", "spa", "suzuka", "bahrain", "jeddah", "melbourne", "imola", "miami",
          "barcelona", "montreal", "austria", "red bull ring", "hungaroring", "zandvoort", "singapore", "austin", "mexico",
          "interlagos", "sao paulo", "qatar", "lusail", "abu dhabi", "yas marina", "baku", "shanghai")
CROSS_RACE = re.compile(r"\b((last|previous|next) race(?!\s+control)|other races?|previous grand prix|last grand prix|every race|all races)\b", re.I)
YEAR = re.compile(r"\b(19[5-9]\d|20\d\d)\b")


def other_race(question: str, snapshot: EvidenceSnapshot) -> bool:
    q = question.lower()
    if CROSS_RACE.search(q):
        return True
    here = " ".join(str(snapshot.session.get(k) or "") for k in ("sessionName", "circuitId", "sessionId")).lower().replace("_", " ").replace("-", " ")
    here += " " + snapshot.session_id.lower().replace("-", " ")
    if any(y not in here for y in YEAR.findall(q)):  # "the 2019 Monaco GP" is another race even when bound to Monaco
        return True
    return any(re.search(rf"\b{v}\b", q) and v not in here for v in VENUES)


@dataclass
class TurnContext:
    carry: Entities | None = None
    carry_intent: str | None = None
    subject: SubjectRef | None = None
    prior_claims: list[dict[str, Any]] = field(default_factory=list)  # non-stale, for the LLM prompt (refs kept)
    stale_claims: list[dict[str, str]] = field(default_factory=list)  # {turn, claim, reason}


def _index(snapshot: EvidenceSnapshot) -> dict[str, dict[str, Any]]:
    idx: dict[str, dict[str, Any]] = {}
    for f in snapshot.findings:
        idx[f"finding:{f.get('finding_id')}"] = f
    latest: dict[str, int] = {}
    for a in snapshot.assessment_history:
        idx[f"assessment:{a.get('assessment_id')}@v{a.get('assessment_version', 1)}"] = a
        latest[str(a.get("assessment_id"))] = max(latest.get(str(a.get("assessment_id")), 0), int(a.get("assessment_version", 1)))
    for v in snapshot.verdicts:
        idx[f"decision:{v.get('decision_instance_id')}"] = v
    idx["__latest_assessment__"] = latest  # type: ignore[assignment]
    return idx


def ref_still_valid(ref: EvidenceRef, snapshot: EvidenceSnapshot, idx: dict[str, Any], prior_lap: int | None) -> str | None:
    """None if the ref still says the same thing at this snapshot's as-of, else the reason it is stale."""
    if ref.kind == "finding":
        f = idx.get(f"finding:{ref.ref_id}")
        return None if f is not None and content_hash(f) == ref.content_hash else "FINDING_CHANGED_OR_GONE"
    if ref.kind == "assessment":
        a = idx.get(f"assessment:{ref.ref_id}")
        if a is None or content_hash(a) != ref.content_hash:
            return "ASSESSMENT_CHANGED_OR_GONE"
        if idx["__latest_assessment__"].get(str(ref.assessment_id), 0) > int(ref.ref_id.rsplit("@v", 1)[-1]):
            return "ASSESSMENT_SUPERSEDED"
        return None
    if ref.kind == "decision":
        v = idx.get(f"decision:{ref.ref_id}")
        return None if v is not None and content_hash(v) == ref.content_hash else "SIA_DECISION_CHANGED"
    if ref.kind == "state":  # live projected state is only valid at the lap it was read
        return None if prior_lap == snapshot.as_of.lap else "LIVE_STATE_MOVED_ON"
    return None


def _carry_entities(turns: list[TurnState]) -> tuple[Entities | None, str | None, int]:
    for i in range(len(turns) - 1, -1, -1):
        t = turns[i]
        e = t.entities or {}
        if t.intent and t.intent not in {"OUT_OF_SCOPE", "UNKNOWN"} and (e.get("drivers") or e.get("stints") or e.get("lap_from") or e.get("contract_id")):
            return Entities(drivers=list(e.get("drivers") or []), lap_from=e.get("lap_from"), lap_to=e.get("lap_to"), compound=e.get("compound"),
                            contract_id=e.get("contract_id"), stints=list(e.get("stints") or [])), t.intent, t.resolved_at_turn
    return None, None, -1


def build_context(turns: list[TurnState], question: str, snapshot: EvidenceSnapshot, subject: SubjectRef | None) -> TurnContext:
    ctx = TurnContext()
    if not turns:
        return ctx
    carry, intent, at = _carry_entities(turns)
    last = turns[-1]
    if last.needs_clarification and last.intent and last.intent not in {"OUT_OF_SCOPE", "UNKNOWN"}:
        # the user is answering our clarification question: keep its intent, take entities from this message
        ctx.carry, ctx.carry_intent = Entities(resolved_from={"carry_turn": str(last.resolved_at_turn)}), last.intent
        carry = None
    if carry is not None:
        carry.resolved_from = {"carry_turn": str(at)}
        ctx.carry = carry
        if (FOLLOW_UP.search(question) or PRONOUN.search(question) or re.search(r"\b(previous|next) stint\b", question, re.I)) \
                and intent != "COMPOUND":  # a two-part question cannot be re-asked part by part: re-interpret instead
            ctx.carry_intent = intent
    if subject is None:  # a pinned subject stays pinned for "this/it" follow-ups
        pinned = next((t.subject for t in reversed(turns) if t.subject is not None), None)
        if pinned is not None and SUBJECT_WORDS.search(question):
            ctx.subject = pinned
    idx = _index(snapshot)
    budget = MAX_CONTEXT_CHARS
    for t in reversed(turns):  # newest first; older turns are dropped first when over budget
        for c in t.claims:
            reason = next((r for r in (ref_still_valid(ref, snapshot, idx, t.as_of_lap) for ref in c["refs"]) if r), None)
            if reason:
                ctx.stale_claims.append({"turn": t.execution_id, "claim": c["id"], "reason": reason})
                continue
            refs = [r.ref_id for r in c["refs"]]
            cost = len(c["text"]) + sum(len(r) for r in refs) + 40
            if cost > budget:
                text = c["text"][: max(0, budget - sum(len(r) for r in refs) - 40)]
                if not text:
                    continue
                cost = budget
            else:
                text = c["text"]
            ctx.prior_claims.append({"turn": t.resolved_at_turn, "claim": c["id"], "text": text, "evidence_class": c["evidence_class"], "refs": refs})
            budget -= cost
    ctx.prior_claims.reverse()
    return ctx


def apply_followup(question: str, entities: Entities, ctx: TurnContext) -> None:
    """Resolve "what about driver 4?" / "and on the previous stint?" against the carried, structured state.
    Mutates `entities` (from this question) in place; records how each carried entity was resolved."""
    c = ctx.carry
    if c is None or ctx.carry_intent is None:
        return
    q = question.lower()
    if entities.drivers and len(c.drivers) == 2 and len(entities.drivers) == 1 and entities.drivers[0] not in c.drivers:
        entities.drivers = [c.drivers[0], entities.drivers[0]]  # keep the reference driver, swap the comparison
        entities.resolved_from["drivers"] = f"turn {c.resolved_from.get('carry_turn')}: kept #{c.drivers[0]}, new #{entities.drivers[1]}"
    elif not entities.drivers and c.drivers:
        entities.drivers = list(c.drivers)
        entities.resolved_from["drivers"] = f"carried from turn {c.resolved_from.get('carry_turn')}"
    m = re.search(r"\b(previous|next) stint\b", q)
    if m and c.stints:
        s = c.stints[-1] + (-1 if m.group(1) == "previous" else 1)
        if s >= 1:
            entities.stints = [s]
            entities.resolved_from["stints"] = f"{m.group(1)} of stint {c.stints[-1]} (turn {c.resolved_from.get('carry_turn')})"
        else:  # never silently fall back to the default stint 1 vs 2 comparison
            entities.clarification = {"reason": "NO_SUCH_STINT", "question": f"There is no stint before stint {c.stints[-1]}. Which stint do you mean?",
                                      "options": [f"Compare stint {c.stints[-1]} and stint {c.stints[-1] + 1}"]}
    elif not entities.stints and c.stints:
        entities.stints = list(c.stints)
        entities.resolved_from["stints"] = f"carried from turn {c.resolved_from.get('carry_turn')}"
    if entities.lap_from is None and c.lap_from is not None:
        entities.lap_from, entities.lap_to = c.lap_from, c.lap_to
        entities.resolved_from["laps"] = f"carried from turn {c.resolved_from.get('carry_turn')}"
    if entities.contract_id is None and c.contract_id:
        entities.contract_id = c.contract_id
    if entities.clarification and entities.clarification.get("reason") == "NEEDS_DRIVER" and entities.drivers:
        entities.clarification = None
