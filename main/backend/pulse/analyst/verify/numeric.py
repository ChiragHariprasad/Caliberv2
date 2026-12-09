"""Number extraction and display-rounding equality for grounding checks (V2, V3)."""
from __future__ import annotations

import re
from typing import Any, Iterable

MARKER = re.compile(r"\[\[(c\d{1,3})\]\]")
NUMBER = re.compile(r"(?<![\w.])[-+]?(?:\d+(?:\.\d+)?|\.\d+)(?![\w.]*\])")
MIN_SEC = re.compile(r"\b(\d{1,2}):(\d{2}(?:\.\d+)?)\b")
PREFIXED = re.compile(r"\b[PL](\d{1,3})\b")


def normalise(text: str) -> str:
    """m:ss.xx -> seconds (same decimals); P7 / L4 -> the bare number, so every stated number is extracted."""
    def mss(m: re.Match) -> str:
        sec = int(m.group(1)) * 60 + float(m.group(2))
        return f"{sec:.{decimals(m.group(2))}f}"
    return PREFIXED.sub(r" \1", MIN_SEC.sub(mss, text))


def decimals(token: str) -> int:
    return len(token.split(".")[1]) if "." in token else 0


def strip_markers(text: str) -> str:
    return MARKER.sub("", text)


def numbers_in(text: str) -> list[str]:
    """Numbers stated in prose, excluding citation markers like [[c3]]."""
    return NUMBER.findall(normalise(strip_markers(text)))




def matches(token: str, candidates: Iterable[float]) -> bool:
    """A stated number matches a source value if equal after rounding the source to the stated precision. An unsigned
    number may state a magnitude; an explicitly signed one must carry the source's sign."""
    x = float(token)
    tol = 0.5 * 10 ** (-decimals(token.lstrip("+-"))) + 1e-9
    signed = token[:1] in "+-"
    return any(abs(x - c) <= tol or (not signed and abs(abs(x) - abs(c)) <= tol) for c in candidates)


def scalars(obj: Any) -> Iterable[Any]:
    if isinstance(obj, dict):
        for v in obj.values():
            yield from scalars(v)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            yield from scalars(v)
    else:
        yield obj


def numeric_values(obj: Any) -> list[float]:
    out = []
    for v in scalars(obj):
        if isinstance(v, bool):
            continue
        if isinstance(v, (int, float)):
            out.append(float(v))  # numbers inside strings (ids, hashes) never ground a stated number
    return out


def value_equal(stated: Any, source: Any) -> bool:
    if isinstance(stated, (int, float)) and not isinstance(stated, bool) and isinstance(source, (int, float)) and not isinstance(source, bool):
        return matches(repr(float(stated)) if isinstance(stated, float) else str(stated), [float(source)])
    return str(stated) == str(source)
