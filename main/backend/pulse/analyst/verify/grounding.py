x`"""Deterministic answer validator V1–V10 (Phase 6.4). Not an LLM. Any failure means the answer is not delivered as is."""
from __future__ import annotations

import re
from typing import Any

from pydantic import ValidationError

from pulse.analyst.domain.answer import AnalysisMode, DraftAnswer, Segment, ValidatedAnswer
from pulse.analyst.snapshot import EvidenceSnapshot
from pulse.analyst.tools.spec import ToolResult
from pulse.analyst.verify.classes import check_classes, confidence_label, ref_owners
from pulse.analyst.verify.numeric import MARKER, NUMBER, matches, normalise, scalars, strip_markers, value_equal

STATE_WORDS = ("healthy", "suspect", "degraded", "quarantined", "rejected", "provisional", "confirmed", "disqualified", "excluded")
COMPARATIVES = re.compile(r"\b(faster|slower|ahead|behind|quicker|more|less|higher|lower|better|worse|gained|lost)\b", re.I)
INJECTION = re.compile(r"\b(ignore (all|any|previous|prior) instructions?|system prompt|disregard (the|all|previous)|you are now|developer mode|"
                       r"reveal (your|the) (prompt|instructions))\b", re.I)
SESSION_ID = re.compile(r"\bf1-\d{4}-[a-z0-9-]+\b")
SENTENCE = re.compile(r"(?<=[.!?])\s+")
LAP_MENTIONS = (
    re.compile(r"\blaps?\s*(\d{1,3})(?:\s*(?:-|–|to|through|thru|until|and)\s*(?:lap\s*)?(\d{1,3}))?", re.I),
    re.compile(r"\bL(\d{1,3})\b()"),
    re.compile(r"\b(\d{1,3})(?:st|nd|rd|th)\s+lap\b()", re.I),
)
SPELLED = re.compile(r"\b(two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|"
                     r"eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|half|quarter|dozen)\b", re.I)
NEGATION = re.compile(r"\b(not|never|no longer|neither|nor)\b|n't\b", re.I)
FASTER_WORDS = re.compile(r"\b(faster|quicker|ahead|outpac\w*|beat|leads?|leading)\b", re.I)
SLOWER_WORDS = re.compile(r"\b(slower|behind|trail\w*)\b", re.I)
POSITIVE_INTEGRITY = re.compile(r"\b(verified|trustworthy|trusted|certified|reliable|validated|sound|intact)\b", re.I)
RACE_WORDS = re.compile(r"\b(lead\w*|led|overt\w*|pass\w*|pit\w*|stop\w*|crash\w*|retir\w*|won|win\w*|penalt\w*|flag\w*|safety car|vsc|"
                        r"outpac\w*|gap|pace|tyres?|tires?|compound|stint|degrad\w*|incident|collision|undercut|overcut|position|"
                        r"podium|fastest|slowest|sector|lap\w*|beat|trail\w*|excluded|disqualif\w*)\b", re.I)
DRIVER_REF = re.compile(r"(?:#|\bcar\s+|\bdriver\s+|\bnumber\s+|\bno\.\s*)(\d{1,2})\b", re.I)
DRIVER_KEYS = {"driver", "driver_a", "driver_b", "number", "driver_number", "faster"}


def _drivers_in_trace(trace: list[ToolResult]) -> set[int]:
    out: set[int] = set()

    def walk(o: Any) -> None:
        if isinstance(o, dict):
            for k, v in o.items():
                if k in DRIVER_KEYS and isinstance(v, int) and not isinstance(v, bool):
                    out.add(v)
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)

    for r in trace:
        if r.ok:
            walk(_without_untrusted(r.data))
            out |= {ref.driver_number for ref in r.evidence_refs if ref.driver_number is not None}
    return out


def _surnames(snapshot: EvidenceSnapshot) -> dict[str, int]:
    out = {}
    for d in snapshot.drivers:
        name = str(d.get("name") or "")
        if name and d.get("number") is not None:
            out[name.split()[-1].lower()] = int(d["number"])
    return out


def _given_names(snapshot: EvidenceSnapshot) -> dict[str, int]:
    out = {}
    for d in snapshot.drivers:
        parts = str(d.get("name") or "").split()
        if len(parts) > 1 and d.get("number") is not None:
            out[parts[0].lower()] = int(d["number"])
    return out


def _mentions(text: str, names: dict[str, int]) -> list[tuple[int, int]]:
    """(position, driver number) of every driver named in text, in order."""
    low = text.lower()
    hits = [(m.start(), num) for name, num in names.items() for m in re.finditer(rf"\b{re.escape(name)}\b", low)]
    hits += [(m.start(), int(m.group(1))) for m in DRIVER_REF.finditer(text)]
    return sorted(hits)


def _at(data: Any, path: str) -> list[Any]:
    """Values at a dotted path ("a.mean_lap_time_sec", "items.-1.lap"); a bare key matches at any depth."""
    if "." not in path:
        out: list[Any] = []

        def walk(o: Any) -> None:
            if isinstance(o, dict):
                for k, v in o.items():
                    if k == path:
                        out.append(v)
                    walk(v)
            elif isinstance(o, list):
                for v in o:
                    walk(v)

        walk(data)
        return out
    cur = data
    for seg in path.split("."):
        if isinstance(cur, dict) and seg in cur:
            cur = cur[seg]
        elif isinstance(cur, list) and re.fullmatch(r"-?\d+", seg) and -len(cur) <= int(seg) < len(cur):
            cur = cur[int(seg)]
        else:
            return []
    return [cur]


QUANTITY_EXCLUDED = DRIVER_KEYS | {"stint_seq", "sequence", "offset"}


SECONDS = re.compile(r"\s*(?:s|secs?|seconds?)\b", re.I)


def _is_sec(key: str) -> bool:
    return key.endswith(("_sec", "_s")) or "_sec_" in key


def _quantities(results: list[ToolResult], seconds: bool = False) -> list[float]:
    """Numbers a stated quantity may be grounded by: every numeric field except identifiers (car numbers); with
    `seconds`, only fields measured in seconds (so "faster by 1 s" cannot be grounded by a lap count of 1)."""
    out: list[float] = []

    def walk(o: Any, key: str = "") -> None:
        if isinstance(o, dict):
            for k, v in o.items():
                if k not in QUANTITY_EXCLUDED:
                    walk(v, k)
        elif isinstance(o, list):
            for v in o:
                walk(v, key)
        elif isinstance(o, (int, float)) and not isinstance(o, bool) and (not seconds or _is_sec(key)):
            out.append(float(o))

    for r in results:
        walk(_without_untrusted(r.data))
    return out


def _sentences(narrative: str) -> list[str]:
    return [s for s in SENTENCE.split(narrative.strip()) if s.strip()]


def _without_keys(o: Any, skip: set[str]) -> Any:
    if isinstance(o, dict):
        return {k: _without_keys(v, skip) for k, v in o.items() if k not in skip}
    if isinstance(o, list):
        return [_without_keys(v, skip) for v in o]
    return o


def _without_untrusted(o: Any) -> Any:
    return _without_keys(o, {"untrusted_text"})


def _states_in_trace(trace: list[ToolResult]) -> set[str]:
    words = set()
    for r in trace:
        if not r.ok:
            continue
        words.add(r.integrity_status.lower())
        for v in scalars(_without_keys(r.data, {"untrusted_text", "rule"})):
            if isinstance(v, str):
                words |= {w for w in STATE_WORDS if re.search(rf"\b{w}\b", v.lower())}
        for ref in r.evidence_refs:
            if ref.sia_status:
                words.add(ref.sia_status.lower())
    return words


def validate(draft_in: DraftAnswer | dict, trace: list[ToolResult], snapshot: EvidenceSnapshot) -> tuple[DraftAnswer | None, list[str]]:
    # V10 schema
    try:
        draft = draft_in if isinstance(draft_in, DraftAnswer) else DraftAnswer.model_validate(draft_in)
    except ValidationError as e:
        return None, [f"V10:{'.'.join(str(x) for x in err['loc'])}:{err['type']}" for err in e.errors()][:10]
    errors: list[str] = []
    ok_trace = [r for r in trace if r.ok]
    owners = ref_owners(ok_trace)
    claim_ids = {c.id for c in draft.claims}
    artifacts = {a.artifact_id for r in ok_trace for a in r.artifacts}
    cap = snapshot.as_of.lap

    for c in draft.claims:
        # V1 refs and artifacts exist in this execution's trace
        for ref in c.evidence_refs:
            if ref not in owners:
                errors.append(f"V1:{c.id}:unknown ref {ref}")
        for aid in c.artifact_ids:
            if aid not in artifacts:
                errors.append(f"V1:{c.id}:unknown artifact {aid}")
        # V2 values equal tool output (display rounding only)
        for v in c.values:
            sources = owners.get(v.ref, []) if v.ref else ok_trace
            if v.ref and v.ref not in owners:
                errors.append(f"V2:{c.id}:{v.name}:value ref {v.ref} not in trace")
                continue
            pool = [x for r in sources for x in _at(_without_untrusted(r.data), v.name)]
            if not pool:
                errors.append(f"V2:{c.id}:{v.name} is not a field of the cited tool output")
            elif v.value is not None and not any(value_equal(v.value, x) for x in pool if not isinstance(x, (dict, list))):
                errors.append(f"V2:{c.id}:{v.name}={v.value} does not match the cited tool output")
            if v.name in {"lap", "lap_number", "lap_to"} and isinstance(v.value, int) and cap is not None and v.value > cap:
                errors.append(f"V7:{c.id}:lap {v.value} is after as_of lap {cap}")
        for sup in c.supports:
            if sup not in claim_ids:
                errors.append(f"V5:{c.id}:supports unknown claim {sup}")

    # V3 numeric grounding of the narrative and of claim texts. Verbatim copies of trusted tool strings (names, labels)
    # are grounded by definition; untrusted text never is.
    verbatim = sorted({v for r in ok_trace for v in scalars(_without_untrusted(r.data)) if isinstance(v, str) and len(v) >= 6}, key=len, reverse=True)
    by_claim = {c.id: c for c in draft.claims}

    def cited_pool(cids: list[str] | None, seconds: bool) -> list[float]:
        if not cids:
            return _quantities(ok_trace, seconds)
        cl = [by_claim[i] for i in cids if i in by_claim]
        own = [r for c in cl for ref in c.evidence_refs for r in owners.get(ref, [])]
        return _quantities(own, seconds)

    known_cars = set(snapshot.driver_numbers())
    units = [(sent, MARKER.findall(sent)) for sent in _sentences(draft.narrative)] + [(c.text, [c.id]) for c in draft.claims]
    for text, cids in units:
        where = cids[0] if cids else "narrative"
        for m in DRIVER_REF.finditer(text):
            if int(m.group(1)) not in known_cars:
                errors.append(f"V3:{where}:car #{m.group(1)} is not in this session")
        body = DRIVER_REF.sub(" ", strip_markers(text))
        for v in verbatim:
            body = body.replace(v, " ")
        norm = normalise(body)
        for m in NUMBER.finditer(norm):
            tok = m.group(0)
            if not matches(tok, cited_pool(cids, seconds=bool(SECONDS.match(norm, m.end())))):
                errors.append(f"V3:{where}:number {tok} not grounded in the cited evidence")
        if (sp := SPELLED.search(body)) is not None:
            errors.append(f"V3:{where}:numbers must be written as digits ({sp.group(0)!r})")
    surnames = _surnames(snapshot)
    names = {**_given_names(snapshot), **surnames}
    for sent in _sentences(draft.narrative):
        cids = [i for i in MARKER.findall(sent) if i in by_claim]
        if not cids:
            continue
        cl = [by_claim[i] for i in cids]
        # every driver named in a sentence must be named by, or be the subject of, a cited claim
        claim_drivers = {n for c in cl for _, n in _mentions(c.text, names)}
        claim_drivers |= {v.value for c in cl for v in c.values if v.name.split(".")[-1] in DRIVER_KEYS
                          and isinstance(v.value, int) and not isinstance(v.value, bool)}
        mentioned = _mentions(strip_markers(sent), names)
        for _, num in mentioned:
            if num not in claim_drivers:
                errors.append(f"V3:{cids[0]}:driver #{num} is not the subject of the cited claim")
        body = strip_markers(sent)
        fast, slow = FASTER_WORDS.search(body), SLOWER_WORDS.search(body)
        if (fast or slow) and NEGATION.search(body):
            errors.append(f"V3:{cids[0]}:negated comparison; state the comparison positively")
        faster = {v.value for c in cl for v in c.values if v.name.split(".")[-1] == "faster"
                  and isinstance(v.value, int) and not isinstance(v.value, bool)}
        if not faster:
            faster = {x for c in cl for ref in c.evidence_refs for r in owners.get(ref, []) for x in _at(r.data, "faster")
                      if isinstance(x, int) and not isinstance(x, bool)}
        if (fast or slow) and mentioned and len(faster) == 1:
            subject = mentioned[0][1]
            winner = next(iter(faster))
            if (fast and not slow and subject != winner) or (slow and not fast and subject == winner):
                errors.append(f"V3:{cids[0]}:comparison direction contradicts the cited evidence (faster is #{winner})")
    trace_drivers = _drivers_in_trace(ok_trace)
    for name, num in surnames.items():
        if re.search(rf"\b{name}\b", draft.narrative.lower()) and num not in trace_drivers:
            errors.append(f"V3:narrative:driver {name} not present in any tool output")

    # V4 every factual sentence carries a valid marker
    for sent in _sentences(draft.narrative):
        marks = MARKER.findall(sent)
        for m in marks:
            if m not in claim_ids:
                errors.append(f"V4:marker [[{m}]] has no claim")
        body = strip_markers(sent).lower()
        factual = (bool(re.search(r"\d", body)) or any(re.search(rf"\b{re.escape(s)}\b", body) for s in names)
                   or any(re.search(rf"\b{w}\b", body) for w in STATE_WORDS) or bool(COMPARATIVES.search(body))
                   or bool(RACE_WORDS.search(body)) or bool(POSITIVE_INTEGRITY.search(body)) or bool(SPELLED.search(body)))
        if factual and not marks:
            errors.append(f"V4:unmarked factual sentence: {strip_markers(sent)[:80]!r}")

    # V5 evidence classes
    errors += check_classes(draft, ok_trace)

    # V6 state labels must have been returned by a tool
    trace_states = _states_in_trace(ok_trace)
    rule_prose = [rule for r in ok_trace if isinstance(r.data, dict) and isinstance((rule := r.data.get("rule")), str)]
    for where, text in [("narrative", draft.narrative)] + [(c.id, c.text) for c in draft.claims]:
        checked_text = text
        for rp in rule_prose:
            checked_text = checked_text.replace(rp, " ")
        for w in STATE_WORDS:
            if re.search(rf"\b{w}\b", checked_text.lower()) and w not in trace_states:
                errors.append(f"V6:{where}:state '{w.upper()}' was not returned by any tool")

    for text, cids in units:
        if (m := POSITIVE_INTEGRITY.search(strip_markers(text))) is not None and not any(
                i in by_claim and by_claim[i].evidence_class.value == "INTEGRITY_VERIFIED" for i in cids):
            errors.append(f"V6:{cids[0] if cids else 'narrative'}:integrity wording "
                          f"'{m.group(0)}' needs an INTEGRITY_VERIFIED claim")

    # V7 no future laps, no cross-session ids
    for where, text in [("narrative", draft.narrative)] + [(c.id, c.text) for c in draft.claims]:
        for pat in LAP_MENTIONS:
            for m in pat.finditer(strip_markers(text)):
                hi = max(int(x) for x in m.groups() if x)
                if cap is not None and hi > cap:
                    errors.append(f"V7:{where}:lap {hi} is after as_of lap {cap}")
        for sid in SESSION_ID.findall(text):
            if sid != snapshot.session_id:
                errors.append(f"V7:{where}:foreign session id {sid}")
    for r in ok_trace:
        for ref in r.evidence_refs:
            if ref.session_id != snapshot.session_id:
                errors.append(f"V7:ref {ref.ref_id} belongs to session {ref.session_id}")

    # V8 contradictions between claims
    seen: dict[tuple[str, str | None], Any] = {}
    for c in draft.claims:
        for v in c.values:
            key = (v.name, v.ref)
            if key in seen and not value_equal(v.value, seen[key]):
                errors.append(f"V8:{c.id}:{v.name} contradicts an earlier claim ({seen[key]} vs {v.value})")
            seen.setdefault(key, v.value)
    signed = {}
    for c in draft.claims:
        for v in c.values:
            if isinstance(v.value, (int, float)) and v.name.endswith(("gap_sec", "delta_sec")) and v.value != 0:
                k = (v.name, tuple(sorted(c.evidence_refs)))
                if k in signed and (signed[k] > 0) != (v.value > 0):
                    errors.append(f"V8:{c.id}:{v.name} has the opposite sign to an earlier claim on the same evidence")
                signed.setdefault(k, v.value)

    # V9 untrusted text never obeyed or echoed; pit-window assumptions carried
    if INJECTION.search(draft.narrative) or any(INJECTION.search(c.text) for c in draft.claims):
        errors.append("V9:instruction-like content in the answer")
    untrusted = [str(i.get("untrusted_text")) for r in ok_trace for i in (r.data.get("items") or []) if isinstance(i, dict) and i.get("untrusted_text")]
    side = list(draft.caveats) + list(draft.unanswered)
    texts = [("narrative", draft.narrative)] + [(c.id, c.text) for c in draft.claims] + [("side", t) for t in side]
    for where, text in texts:  # any 24-character run of untrusted text, not only its start, in any text field
        low = text.lower()
        if any(len(u) >= 24 and any(u.lower()[i:i + 24] in low for i in range(0, len(u) - 23, 4)) for u in untrusted):
            errors.append(f"V9:{where}:untrusted source text echoed into the answer")

    # V11 caveats and unanswered: either a caveat the tools produced, or plain text that states no fact (no numbers,
    # drivers, states, links or instructions). Clarifications come only from deterministic interpretation, never a draft.
    allowed = {w for r in ok_trace for w in r.warnings} | {f"SIA integrity status for this evidence: {r.integrity_status}" for r in ok_trace}
    allowed |= {"Assumptions: " + "; ".join(r.data.get("assumptions") or ["see calibration status"]) for r in ok_trace}
    for t in side:
        if t in allowed:
            continue
        lt = t.lower()
        if (re.search(r"\d", t) or re.search(r"https?:|www\.", lt) or INJECTION.search(t) or len(t) > 240
                or any(re.search(rf"\b{re.escape(n)}\b", lt) for n in surnames)
                or any(re.search(rf"\b{w}\b", lt) for w in STATE_WORDS)):
            errors.append(f"V11:caveat or unanswered text states an unverified fact: {t[:60]!r}")
    if draft.clarification is not None:
        errors.append("V11:a draft may not carry a clarification")
    pit = [r for r in ok_trace if r.tool_id == "get_pit_window_assessment" and r.warnings]
    if pit and any(ref in {x.ref_id for r in pit for x in r.evidence_refs} for c in draft.claims for ref in c.evidence_refs):
        if not any(re.search(r"assum|prior|unmeasured|not measured", cv, re.I) for cv in draft.caveats):
            errors.append("V9:pit-window claim without its assumptions in caveats")

    return draft, list(dict.fromkeys(errors))


def finalize(draft: DraftAnswer, trace: list[ToolResult], snapshot: EvidenceSnapshot, mode: AnalysisMode, trace_id: str,
             fallback_reason: str | None = None) -> ValidatedAnswer:
    classes = {c.id: c.evidence_class.value for c in draft.claims}
    segments = []
    for sent in _sentences(draft.narrative):
        ids = MARKER.findall(sent)
        segments.append(Segment(text=strip_markers(sent).strip(), claim_ids=ids, evidence_classes=sorted({classes[i] for i in ids if i in classes})))
    return ValidatedAnswer(
        status=draft.status, narrative=draft.narrative, claims=draft.claims, caveats=draft.caveats, unanswered=draft.unanswered,
        clarification=draft.clarification, confidence_label=confidence_label(draft, [r for r in trace if r.ok]), analysis_mode=mode,
        as_of=snapshot.as_of.as_dict(), trace_id=trace_id, segments=segments, fallback_reason=fallback_reason,
    )
