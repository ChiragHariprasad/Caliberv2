"""Number extraction and display-rounding equality for grounding checks (V2, V3)."""
from __future__ import annotations

import re
from typing import Any, Iterable

MARKER = re.compile(r"\[\[(c\d{1,3})\]\]")
NUMBER = re.compile(r"(?<![\w.])[-+]?\d+(?:\.\d+)?(?![\w.]*\])")


def strip_markers(text: str) -> str:
    return MARKER.sub("", text)


def numbers_in(text: str) -> list[str]:
    """Numbers stated in prose, excluding citation markers like [[c3]]."""
    return NUMBER.findall(strip_markers(text))


def decimals(token: str) -> int:
    return len(token.split(".")[1]) if "." in token else 0


def matches(token: str, candidates: Iterable[float]) -> bool:
    """A stated number matches a source value if equal after rounding the source to the stated precision."""
    x = float(token)
    d = decimals(token)
    tol = 0.5 * 10 ** (-d) + 1e-9
    return any(abs(x - c) <= tol or abs(abs(x) - abs(c)) <= tol for c in candidates)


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
