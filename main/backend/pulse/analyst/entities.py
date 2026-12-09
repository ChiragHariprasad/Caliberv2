"""Deterministic entity resolution against the session at `as_of`. Ambiguity is never guessed: it is returned
with the options so the execution can end as ABSTAINED(NEEDS_CLARIFICATION)."""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from pulse.analyst.snapshot import EvidenceSnapshot

COMPOUNDS = {"soft": "S", "softs": "S", "medium": "M", "mediums": "M", "hard": "H", "hards": "H",
             "inter": "I", "inters": "I", "intermediate": "I", "intermediates": "I", "wet": "W", "wets": "W"}
CONTRACT_WORDS = {"lap time": "lap_time", "lap_time": "lap_time", "sector": "sector_time", "position": "driver_position",
                  "weather": "weather_observation", "pit speed": "pit_speed", "pit lane speed": "pit_speed"}
ORDINALS = {"first": 1, "second": 2, "third": 3, "fourth": 4, "1st": 1, "2nd": 2, "3rd": 3, "4th": 4}


@dataclass
class Entities:
    drivers: list[int] = field(default_factory=list)
    lap_from: int | None = None
    lap_to: int | None = None
    compound: str | None = None
    contract_id: str | None = None
    stints: list[int] = field(default_factory=list)
    resolved_from: dict[str, str] = field(default_factory=dict)  # entity -> how/evidence ref
    clarification: dict | None = None  # {"reason", "question", "options"}

    def as_dict(self) -> dict:
        return {"drivers": self.drivers, "lap_from": self.lap_from, "lap_to": self.lap_to, "compound": self.compound,
                "contract_id": self.contract_id, "stints": self.stints, "resolved_from": self.resolved_from}


def _driver_index(s: EvidenceSnapshot) -> list[dict]:
    out = []
    for d in s.drivers:
        name = str(d.get("name") or "")
        out.append({"number": d.get("number"), "name": name, "surname": name.split()[-1].lower() if name else "",
                    "initials": str(d.get("initials") or ""), "position": d.get("position")})
    return out


def _resolve_drivers(q: str, raw: str, s: EvidenceSnapshot, e: Entities) -> None:
    idx = _driver_index(s)
    numbers = {d["number"] for d in idx}
    found: list[int] = []
    # "driver 1 and 44", "cars 1, 4 and 16": every number in a list that follows a driver/car word is a driver
    listed = []
    for m in re.finditer(r"(?:\bdrivers?|\bcars?|\bno\.|\bnumber|#)\s*(\d{1,2})((?:\s*(?:,|\band\b|&|\bvs\.?|\bversus\b)\s*(?:drivers?|cars?|#)?\s*\d{1,2}\b)*)", q):
        listed += [m.group(1)] + re.findall(r"\d{1,2}", m.group(2))
    for tok in listed:
        n = int(tok)
        if n not in numbers:
            e.clarification = {"reason": "UNKNOWN_DRIVER", "question": f"There is no car #{n} in this session. Which driver did you mean?",
                               "options": [f"#{d['number']} {d['name']}" for d in idx][:20]}
            return
        found.append(n)
        e.resolved_from[f"driver:{n}"] = "number"
    for m in re.finditer(r"\bp(\d{1,2})\b", q):
        pos = int(m.group(1))
        hit = [d for d in idx if d["position"] == pos]
        if hit:
            found.append(hit[0]["number"])
            e.resolved_from[f"driver:{hit[0]['number']}"] = f"position P{pos} at as_of"
    if re.search(r"\b(the )?leader\b|\bleading\b", q):
        hit = [d for d in idx if d["position"] == 1]
        if hit:
            found.append(hit[0]["number"])
            e.resolved_from[f"driver:{hit[0]['number']}"] = "position P1 at as_of"
    words = set(re.findall(r"[a-z]+", q))
    for d in idx:
        if d["surname"] and d["surname"] in words:
            same = [x for x in idx if x["surname"] == d["surname"]]
            if len(same) > 1:
                e.clarification = {"reason": "AMBIGUOUS_DRIVER", "question": f"Which {d['surname'].title()}?",
                                   "options": [f"#{x['number']} {x['name']}" for x in same]}
                return
            found.append(d["number"])
            e.resolved_from[f"driver:{d['number']}"] = "surname"
    for tok in re.findall(r"\b[A-Z]{2,3}\b", raw):
        hit = [d for d in idx if d["initials"] == tok]
        if len(hit) == 1:
            found.append(hit[0]["number"])
            e.resolved_from[f"driver:{hit[0]['number']}"] = "code"
    e.drivers = list(dict.fromkeys(found))


def _sc_lap(s: EvidenceSnapshot) -> tuple[int, str] | None:
    from pulse.analyst.tools.session import lap_at

    for f in s.findings_of({"RACE_EVENT_LIFECYCLE", "DRIVER_EVENT_EXPOSURE"}):
        ev = str((f.get("result") or {}).get("event_type") or "")
        if "SAFETY_CAR" in ev or ev == "VSC" or "VSC" in ev:
            lap = lap_at(s, f["as_of_event_time"])
            if lap is not None:
                return lap, f["finding_id"]
    return None


def _resolve_laps(q: str, s: EvidenceSnapshot, e: Entities) -> None:
    cap = s.as_of.lap
    m = re.search(r"\blaps?\s+(\d{1,3})\s*(?:-|to|and|–)\s*(?:lap\s+)?(\d{1,3})\b", q) or re.search(r"\bbetween laps?\s+(\d{1,3})\s+and\s+(\d{1,3})\b", q)
    if m:
        e.lap_from, e.lap_to = sorted((int(m.group(1)), int(m.group(2))))
        e.resolved_from["laps"] = "absolute"
    elif (m := re.search(r"\blast\s+(\d{1,2})\s+laps\b", q)) and cap:
        n = int(m.group(1))
        e.lap_from, e.lap_to = max(1, cap - n + 1), cap
        e.resolved_from["laps"] = f"last {n} laps relative to as_of lap {cap}"
    elif m := re.search(r"\blap\s+(\d{1,3})\b", q):
        e.lap_from = e.lap_to = int(m.group(1))
        e.resolved_from["laps"] = "absolute"
    elif m := re.search(r"\b(after|since|before)\s+the\s+(safety car|vsc|virtual safety car)\b", q):
        sc = _sc_lap(s)
        if sc is None:
            e.clarification = {"reason": "UNRESOLVED_EVENT_REFERENCE", "question": "No safety car or VSC is recorded up to this point. Which laps do you mean?",
                               "options": ["last 5 laps", f"laps 1-{cap or 1}"]}
            return
        lap, ref = sc
        if m.group(1) == "before":
            e.lap_from, e.lap_to = 1, max(1, lap - 1)
        else:
            e.lap_from, e.lap_to = lap, cap or lap
        e.resolved_from["laps"] = f"{m.group(1)} neutralisation at lap {lap} (ref {ref})"
    if cap is not None and e.lap_to is not None and e.lap_to > cap:
        e.clarification = {"reason": "FUTURE_LAP", "question": f"Lap {e.lap_to} has not happened yet at lap {cap}. Use laps up to {cap}?",
                           "options": [f"laps {max(1, cap - 4)}-{cap}", f"lap {cap}"]}


def resolve(question: str, s: EvidenceSnapshot, carry: Entities | None = None) -> Entities:
    q = question.lower()
    e = Entities()
    _resolve_drivers(q, question, s, e)
    if e.clarification:
        return e
    _resolve_laps(q, s, e)
    for w, c in COMPOUNDS.items():
        if re.search(rf"\b{w}\b", q):
            e.compound = c
            break
    for w, c in CONTRACT_WORDS.items():
        if w in q:
            e.contract_id = c
            break
    stint_phrase = re.findall(r"((?:\b(?:first|second|third|fourth|1st|2nd|3rd|4th)\b(?:\s*(?:,|and|&|vs\.?|versus|to)\s*(?:the\s+)?)?)+)\s+stints?\b", q)
    e.stints = [ORDINALS[w] for phrase in stint_phrase for w in re.findall(r"\b(?:first|second|third|fourth|1st|2nd|3rd|4th)\b", phrase)]
    e.stints += [int(n) for n in re.findall(r"\bstint\s+(\d)\b", q)]
    if carry is not None:  # follow-up carry-over from structured thread state (Phase 10)
        if not e.drivers and carry.drivers and re.search(r"\b(he|his|him|they|their|them|that driver|same driver)\b", q):
            e.drivers = list(carry.drivers)
            e.resolved_from["drivers"] = "carried from previous turn"
        if e.lap_from is None and carry.lap_from is not None and re.search(r"\b(same laps|those laps|that window|then)\b", q):
            e.lap_from, e.lap_to = carry.lap_from, carry.lap_to
            e.resolved_from["laps"] = "carried from previous turn"
    return e
