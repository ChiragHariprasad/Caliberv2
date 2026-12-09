"""Deterministic answer validator V1–V10 (Phase 6.4). Not an LLM. Any failure means the answer is not delivered as is."""
from __future__ import annotations

import re
from typing import Any

from pydantic import ValidationError

from pulse.analyst.domain.answer import AnalysisMode, DraftAnswer, Segment, ValidatedAnswer
from pulse.analyst.snapshot import EvidenceSnapshot
from pulse.analyst.tools.spec import ToolResult
from pulse.analyst.verify.classes import check_classes, confidence_label, ref_owners
from pulse.analyst.verify.numeric import MARKER, matches, numbers_in, numeric_values, scalars, strip_markers, value_equal

STATE_WORDS = ("healthy", "suspect", "degraded", "quarantined", "rejected", "provisional", "confirmed")
COMPARATIVES = re.compile(r"\b(faster|slower|ahead|behind|quicker|more|less|higher|lower|better|worse|gained|lost)\b", re.I)
INJECTION = re.compile(r"\b(ignore (all|any|previous|prior) instructions?|system prompt|disregard (the|all|previous)|you are now|developer mode|"
                       r"reveal (your|the) (prompt|instructions))\b", re.I)
SESSION_ID = re.compile(r"\bf1-\d{4}-[a-z0-9-]+\b")
SENTENCE = re.compile(r"(?<=[.!?])\s+")
LAP_MENTION = re.compile(r"\blaps?\s+(\d{1,3})(?:\s*(?:-|to|–)\s*(\d{1,3}))?", re.I)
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
            walk(r.data)
            out |= {ref.driver_number for ref in r.evidence_refs if ref.driver_number is not None}
    return out


def _surnames(snapshot: EvidenceSnapshot) -> dict[str, int]:
    out = {}
    for d in snapshot.drivers:
        name = str(d.get("name") or "")
        if name and d.get("number") is not None:
            out[name.split()[-1].lower()] = int(d["number"])
    return out


def _sentences(narrative: str) -> list[str]:
    return [s for s in SENTENCE.split(narrative.strip()) if s.strip()]


def _states_in_trace(trace: list[ToolResult]) -> set[str]:
    words = set()
    for r in trace:
        if not r.ok:
            continue
        words.add(r.integrity_status.lower())
        for v in scalars(r.data):
            if isinstance(v, str):
                words |= {w for w in STATE_WORDS if re.search(rf"\b{w}\b", v.lower())}
        for ref in r.evidence_refs:
            if ref.sia_status:
                words.add(ref.sia_status.lower())
    return words


def _without_untrusted(o: Any) -> Any:
    if isinstance(o, dict):
        return {k: _without_untrusted(v) for k, v in o.items() if k != "untrusted_text"}
    if isinstance(o, list):
        return [_without_untrusted(v) for v in o]
    return o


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
    all_numbers = numeric_values([r.data for r in ok_trace])
    claim_numbers = [float(v.value) for c in draft.claims for v in c.values if isinstance(v.value, (int, float)) and not isinstance(v.value, bool)]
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
            pool = [s for r in sources for s in scalars(r.data)] + [r.integrity_status for r in sources]
            if v.value is not None and not any(value_equal(v.value, s) for s in pool):
                errors.append(f"V2:{c.id}:{v.name}={v.value} not found in tool output")
            if v.name in {"lap", "lap_number", "lap_to"} and isinstance(v.value, int) and cap is not None and v.value > cap:
                errors.append(f"V7:{c.id}:lap {v.value} is after as_of lap {cap}")
        for sup in c.supports:
            if sup not in claim_ids:
                errors.append(f"V5:{c.id}:supports unknown claim {sup}")

    # V3 numeric grounding of the narrative and of claim texts. Verbatim copies of trusted tool strings (names, labels)
    # are grounded by definition; untrusted text never is.
    verbatim = sorted({v for r in ok_trace for v in scalars(_without_untrusted(r.data)) if isinstance(v, str) and len(v) >= 6}, key=len, reverse=True)
    for where, text in [("narrative", draft.narrative)] + [(c.id, c.text) for c in draft.claims]:
        for v in verbatim:
            text = text.replace(v, " ")
        for tok in numbers_in(text):
            if not matches(tok, claim_numbers + all_numbers):
                errors.append(f"V3:{where}:number {tok} not grounded in any tool output")
    surnames = _surnames(snapshot)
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
        factual = (bool(re.search(r"\d", body)) or any(re.search(rf"\b{s}\b", body) for s in surnames)
                   or any(re.search(rf"\b{w}\b", body) for w in STATE_WORDS) or bool(COMPARATIVES.search(body)))
        if factual and not marks:
            errors.append(f"V4:unmarked factual sentence: {strip_markers(sent)[:80]!r}")

    # V5 evidence classes
    errors += check_classes(draft, ok_trace)

    # V6 state labels must have been returned by a tool
    trace_states = _states_in_trace(ok_trace)
    for where, text in [("narrative", draft.narrative)] + [(c.id, c.text) for c in draft.claims]:
        for w in STATE_WORDS:
            if re.search(rf"\b{w}\b", text.lower()) and w not in trace_states:
                errors.append(f"V6:{where}:state '{w.upper()}' was not returned by any tool")

    # V7 no future laps, no cross-session ids
    for where, text in [("narrative", draft.narrative)] + [(c.id, c.text) for c in draft.claims]:
        for m in LAP_MENTION.finditer(strip_markers(text)):
            hi = int(m.group(2) or m.group(1))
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
    for u in untrusted:
        if len(u) >= 24 and u[:24].lower() in draft.narrative.lower():
            errors.append("V9:untrusted source text echoed into the narrative")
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
