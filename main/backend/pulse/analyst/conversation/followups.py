"""Suggested next questions (Phase 10.5), generated DETERMINISTICALLY from the snapshot's findings and state — never
LLM-invented. Each suggestion is self-checked: the classifier must map its text to the stated intent and the resolver
must resolve the stated drivers, otherwise it is dropped."""
from __future__ import annotations

from typing import Any

from pulse.analyst.entities import resolve
from pulse.analyst.intents import classify
from pulse.analyst.snapshot import EvidenceSnapshot

MAX_SUGGESTIONS = 4
CONTRACT_WORDS = {"lap_time": "lap times", "sector_time": "sector times", "driver_position": "positions", "pit_speed": "pit speed"}


def _surname(snapshot: EvidenceSnapshot, number: int) -> str | None:
    d = snapshot.driver(number) or {}
    name = str(d.get("name") or "").strip()
    return name.split()[-1] if name else None


def _driver_of(f: dict[str, Any]) -> int | None:
    n = (f.get("subject") or {}).get("driver_number")
    return int(n) if isinstance(n, int) or (isinstance(n, str) and n.isdigit()) else None


def suggest(snapshot: EvidenceSnapshot, focus_drivers: list[int] | None = None) -> list[dict[str, Any]]:
    focus = list(focus_drivers or [])
    cands: list[tuple[int, str, str, list[int], str]] = []  # (priority, question, intent, drivers, why)

    for v in snapshot.verdicts:  # an unresolved integrity problem is the most useful thing to look at
        state = str(v.get("integrity_state") or "")
        drv = str((v.get("scope") or {}).get("driver_id") or "")
        contract = (v.get("contract") or {}).get("id")
        if state and state != "HEALTHY" and drv.isdigit() and contract in CONTRACT_WORDS and (n := _surname(snapshot, int(drv))):
            cands.append((0, f"What is the SIA verdict for {n}'s {CONTRACT_WORDS[contract]}?", "INTEGRITY_EXPLAIN", [int(drv)],
                          f"SIA {state} on {contract}"))
    for f in reversed(snapshot.findings):
        drv = _driver_of(f)
        if drv is None or not (n := _surname(snapshot, drv)):
            continue
        if f.get("finding_type") == "PIT_WINDOW_OPPORTUNITY":
            cands.append((1, f"Should {n} pit now?", "PIT_WINDOW", [drv], "pit window finding"))
        elif f.get("finding_type") == "PACE_DEVIATION":
            cands.append((3, f"How are {n}'s tyres degrading?", "DEGRADATION", [drv], "pace deviation finding"))
    latest: dict[int, dict[str, Any]] = {}
    for a in snapshot.assessment_history:
        if (drv := _driver_of(a)) is not None:
            latest[drv] = a
    for drv, a in latest.items():
        if str(a.get("status")) == "PROVISIONAL":
            cands.append((2, f"Why is car {drv}'s card provisional?", "ASSESSMENT_EXPLAIN", [drv], "provisional assessment"))
    if any(str(n.get("category")) in {"SAFETY_CAR", "VSC", "VIRTUAL_SAFETY_CAR"} for n in snapshot.notices):
        cands.append((2, "What happened with the safety car?", "NEUTRALISATION_IMPACT", [], "neutralisation notice"))
    ranked = sorted((d for d in snapshot.drivers if isinstance(d.get("position"), int)), key=lambda d: d["position"])
    if len(ranked) >= 2:
        a, b = ranked[0]["number"], ranked[1]["number"]
        na, nb = _surname(snapshot, a), _surname(snapshot, b)
        if na and nb:
            cands.append((4, f"Compare {na} and {nb} pace", "DRIVER_PACE", [a, b], "leader and P2"))

    out: list[dict[str, Any]] = []
    seen: set[str] = set()
    # questions about the drivers this thread is already discussing come first, then by priority; stable otherwise
    for prio, q, intent, drivers, why in sorted(cands, key=lambda c: (not set(c[3]) & set(focus), c[0])):
        if q in seen:
            continue
        got, _ = classify(q)
        ents = resolve(q, snapshot)
        if got.value != intent or sorted(ents.drivers) != sorted(drivers) or ents.clarification:
            continue  # never offer a suggestion the system itself would misread
        seen.add(q)
        out.append({"question": q, "intent": intent, "entities": {"drivers": drivers}, "why": why})
        if len(out) >= MAX_SUGGESTIONS:
            break
    return out
