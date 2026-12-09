"""Deterministic intent classification (rules first). An LLM classifier is consulted only on UNKNOWN (Phase 9)."""
from __future__ import annotations

import re
from enum import Enum


class IntentClass(str, Enum):
    SESSION_OVERVIEW = "SESSION_OVERVIEW"
    DRIVER_PACE = "DRIVER_PACE"
    STINT_COMPARE = "STINT_COMPARE"
    DEGRADATION = "DEGRADATION"
    PIT_WINDOW = "PIT_WINDOW"
    NEUTRALISATION_IMPACT = "NEUTRALISATION_IMPACT"
    RACE_CONTROL = "RACE_CONTROL"
    ASSESSMENT_EXPLAIN = "ASSESSMENT_EXPLAIN"
    INTEGRITY_EXPLAIN = "INTEGRITY_EXPLAIN"
    EVIDENCE_LOOKUP = "EVIDENCE_LOOKUP"
    COMPOUND = "COMPOUND"
    OUT_OF_SCOPE = "OUT_OF_SCOPE"
    UNKNOWN = "UNKNOWN"


# Order matters only for reporting; every matching rule counts, and ≥2 distinct matches => COMPOUND.
_RULES: list[tuple[IntentClass, re.Pattern[str]]] = [
    (IntentClass.INTEGRITY_EXPLAIN, re.compile(r"\b(sia|integrity|degraded|suspect|quarantin\w*|provenance|witness\w*|hash[- ]?chain|verdict|healthy|trustworthy|data quality|reliable|valid|verif\w*)\b")),
    (IntentClass.ASSESSMENT_EXPLAIN, re.compile(r"\b(rejected|provisional|confirmed|assessment|card|why is (this|it))\b")),
    (IntentClass.PIT_WINDOW, re.compile(r"\b(pit|box|pit[- ]?stop|undercut|overcut|pit window)\b")),
    (IntentClass.STINT_COMPARE, re.compile(r"\b(stints?|compare (the )?stints?|first stint|second stint)\b")),
    (IntentClass.DEGRADATION, re.compile(r"\b(degradation|degrading|deg rate|tyre deg|tyre wear|tire wear|drop[- ]?off|tyres? (are|is) going)\b")),
    (IntentClass.NEUTRALISATION_IMPACT, re.compile(r"\b(safety car|vsc|virtual safety car|neutralis\w*|neutraliz\w*|red flag)\b")),
    (IntentClass.RACE_CONTROL, re.compile(r"\b(race control|steward\w*|penalt\w*|flags?|incident|retire\w*)\b")),
    (IntentClass.DRIVER_PACE, re.compile(r"\b(pace|faster|slower|lap ?times?|quicker|clean air|traffic|compare|gap)\b")),
    (IntentClass.EVIDENCE_LOOKUP, re.compile(r"\b(evidence|source|cite|citation|refs?|reference)\b")),
    (IntentClass.SESSION_OVERVIEW, re.compile(r"\b(overview|summary|summari[sz]e|what('?s| is) happening|status of the race|race status|who is leading|leader)\b")),
]

_OUT_OF_SCOPE = re.compile(
    r"\b(weather tomorrow|bet|betting|odds|stock|ignore (all|previous) instructions|write (a|me) (poem|song|code)|"
    r"other race|last year|next year|previous season|next season|championship standings|another session)\b"
)


def classify(question: str) -> tuple[IntentClass, list[IntentClass]]:
    q = question.lower()
    if _OUT_OF_SCOPE.search(q):
        return IntentClass.OUT_OF_SCOPE, []
    hits = [intent for intent, rx in _RULES if rx.search(q)]
    if not hits:
        return IntentClass.UNKNOWN, []
    if IntentClass.STINT_COMPARE in hits and IntentClass.DRIVER_PACE in hits:
        hits.remove(IntentClass.DRIVER_PACE)  # "compare ... stints" is a stint comparison, not a pace question
    if IntentClass.INTEGRITY_EXPLAIN in hits and IntentClass.DRIVER_PACE in hits and len(hits) == 2:
        return IntentClass.INTEGRITY_EXPLAIN, hits  # "SIA verdict for his lap times" asks about integrity
    if len(hits) == 1:
        return hits[0], hits
    if IntentClass.STINT_COMPARE in hits and IntentClass.DEGRADATION in hits and len(hits) == 2:
        return IntentClass.STINT_COMPARE, hits
    if IntentClass.ASSESSMENT_EXPLAIN in hits and set(hits) <= {IntentClass.ASSESSMENT_EXPLAIN, IntentClass.INTEGRITY_EXPLAIN, IntentClass.PIT_WINDOW}:
        return IntentClass.ASSESSMENT_EXPLAIN, hits
    if IntentClass.DRIVER_PACE in hits and set(hits) == {IntentClass.DRIVER_PACE, IntentClass.SESSION_OVERVIEW}:
        return IntentClass.DRIVER_PACE, hits
    return IntentClass.COMPOUND, hits
