"""Grounding validator: an LLM output may only cite known IDs and state numbers the tools produced.

Checks, for every string and number in the output:
- cited IDs (fields named `cited_ids`/`evidence_ids`, or tokens that look like our IDs) must exist;
- every number (numeric fields, and numbers written inside free text) must match a number from the
  tool results within a tolerance, or be a small integer that also appears in the tool results
  (lap, position). Anything else is a fabricated figure and the whole output is rejected; the
  caller then falls back to its deterministic result and logs the rejection.
"""
from __future__ import annotations

import re
from collections.abc import Iterable
from dataclasses import dataclass, field
from typing import Any

from pydantic import BaseModel

_NUM = re.compile(r"(?<![\w.])[-+]?\d+(?:\.\d+)?(?![\w.])")
# Our ID shapes: findings, assessments, events, integrity decisions, LLM records.
_ID = re.compile(r"\b(?:f-[a-z]+-[0-9a-f]{6,}|finding-[\w-]+|impact-[\w.-]+-v\d+|integrity-[0-9a-f]{8,}|dec[-_][\w-]+)\b")


@dataclass
class GroundingReport:
    ok: bool
    unknown_ids: list[str] = field(default_factory=list)
    unmatched_numbers: list[float] = field(default_factory=list)

    @property
    def reason(self) -> str:
        parts = []
        if self.unknown_ids:
            parts.append(f"unknown ids {self.unknown_ids[:5]}")
        if self.unmatched_numbers:
            parts.append(f"numbers not from tools {self.unmatched_numbers[:5]}")
        return "; ".join(parts) or "ok"


def tool_numbers(obj: Any) -> list[float]:
    """Every number inside tool results (recursively), as floats."""
    out: list[float] = []
    if isinstance(obj, bool) or obj is None:
        return out
    if isinstance(obj, (int, float)):
        out.append(float(obj))
    elif isinstance(obj, str):
        out.extend(float(m) for m in _NUM.findall(obj))
    elif isinstance(obj, dict):
        for v in obj.values():
            out.extend(tool_numbers(v))
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            out.extend(tool_numbers(v))
    return out


def _walk(obj: Any, path: str = "") -> Iterable[tuple[str, Any]]:
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from _walk(v, f"{path}.{k}" if path else k)
    elif isinstance(obj, list):
        for v in obj:
            yield from _walk(v, path)
    else:
        yield path, obj


def validate_grounding(
    output: BaseModel | dict[str, Any],
    *,
    known_ids: set[str],
    tool_results: Any,
    abs_tol: float = 0.051,
    rel_tol: float = 0.01,
    exempt_fields: frozenset[str] = frozenset({"driver_number"}),
) -> GroundingReport:
    data = output.model_dump(mode="json") if isinstance(output, BaseModel) else output
    allowed = tool_numbers(tool_results)
    unknown: list[str] = []
    unmatched: list[float] = []

    def matches(x: float) -> bool:
        return any(abs(x - a) <= max(abs_tol, rel_tol * abs(a)) for a in allowed)

    for path, val in _walk(data):
        leaf = path.rsplit(".", 1)[-1]
        if leaf in ("cited_ids", "evidence_ids") and isinstance(val, str):
            if val not in known_ids:
                unknown.append(val)
            continue
        if leaf in exempt_fields:
            continue
        if isinstance(val, bool) or val is None:
            continue
        if isinstance(val, (int, float)):
            if not matches(float(val)):
                unmatched.append(float(val))
        elif isinstance(val, str):
            for tok in _ID.findall(val):
                if tok not in known_ids:
                    unknown.append(tok)
            for n in _NUM.findall(_ID.sub(" ", val)):
                if not matches(float(n)):
                    unmatched.append(float(n))
    return GroundingReport(ok=not unknown and not unmatched, unknown_ids=sorted(set(unknown)),
                           unmatched_numbers=unmatched)
