"""Tool contract (Phase 5.3): typed inputs, bounded outputs, never raises into the engine."""
from __future__ import annotations

import asyncio
import json
import re
import time
from dataclasses import dataclass, field
from typing import Any, Callable

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from pulse.analyst.domain.evidence import EvidenceClass, EvidenceRef
from pulse.analyst.snapshot import EvidenceSnapshot

MAX_OUTPUT_BYTES = 4096
UNTRUSTED_MAX = 240
_CTRL = re.compile(r"[\x00-\x1f\x7f<>`]")

STATE_RANK = {"HEALTHY": 0, "SUSPECT": 1, "UNKNOWN": 2, "DEGRADED": 3}


def untrusted(text: Any) -> str | None:
    """Untrusted source text: control chars and markup stripped, capped. Always returned as data, never instructions."""
    if text is None:
        return None
    import unicodedata

    # Unicode format characters (bidi overrides, zero-width) can hide or reorder text: drop them.
    clean = "".join(ch for ch in str(text) if unicodedata.category(ch) != "Cf")
    return _CTRL.sub(" ", clean)[:UNTRUSTED_MAX].strip()


def worst_state(states: list[str | None]) -> str:
    known = [s for s in states if s]
    if not known:
        return "UNKNOWN"
    return max(known, key=lambda s: STATE_RANK.get(s, 2))


class ToolInput(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    cursor: int = Field(default=0, ge=0, le=10_000)


class ArtifactSpec(BaseModel):
    model_config = ConfigDict(extra="forbid")
    artifact_id: str
    kind: str  # "table" | "series"
    title: str
    columns: list[str] = Field(default_factory=list)
    rows: list[list[Any]] = Field(default_factory=list)


class ToolResult(BaseModel):
    model_config = ConfigDict(extra="forbid")
    tool_id: str
    ok: bool
    data: dict[str, Any] = Field(default_factory=dict)
    evidence_refs: list[EvidenceRef] = Field(default_factory=list)
    integrity_status: str = "NOT_APPLICABLE"
    evidence_class: EvidenceClass = EvidenceClass.UNAVAILABLE
    warnings: list[str] = Field(default_factory=list)
    truncated: bool = False
    cursor: int | None = None
    artifacts: list[ArtifactSpec] = Field(default_factory=list)
    error_code: str | None = None
    message: str | None = None
    latency_ms: float = 0.0
    bytes: int = 0


class ToolError(Exception):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code


@dataclass(frozen=True)
class Partial:
    """What a handler returns; the runner turns it into a bounded ToolResult."""
    data: dict[str, Any]
    refs: list[EvidenceRef] = field(default_factory=list)
    integrity_status: str = "NOT_APPLICABLE"
    evidence_class: EvidenceClass = EvidenceClass.DETERMINISTIC_CALCULATION
    warnings: list[str] = field(default_factory=list)
    artifacts: list[ArtifactSpec] = field(default_factory=list)


@dataclass(frozen=True)
class ToolSpec:
    id: str
    description: str
    input_model: type[ToolInput]
    handler: Callable[[EvidenceSnapshot, Any], Partial]
    evidence_class_ceiling: EvidenceClass
    timeout_s: float = 2.0
    max_output_bytes: int = MAX_OUTPUT_BYTES
    permissions: frozenset[str] = frozenset({"read"})


def _validate_entities(snapshot: EvidenceSnapshot, args: BaseModel) -> None:
    drivers = set(snapshot.driver_numbers())
    for name in ("driver", "driver_a", "driver_b"):
        d = getattr(args, name, None)
        if d is not None and d not in drivers:
            raise ToolError("UNKNOWN_DRIVER", f"driver {d} is not in session {snapshot.session_id}")
    cap = snapshot.as_of.lap
    for name in ("lap", "lap_from", "lap_to"):
        lap = getattr(args, name, None)
        if lap is not None and cap is not None and lap > cap:
            raise ToolError("FUTURE_LAP", f"lap {lap} is after the as-of lap {cap}")


def _serialize(result: ToolResult) -> int:
    return len(result.model_dump_json(exclude_none=True).encode())  # the form sent to a model


def _item_ids(items: list) -> set[str]:
    return {str(v) for it in items if isinstance(it, dict) for v in it.values() if isinstance(v, str)}


def _paginate(spec: ToolSpec, result: ToolResult, cursor: int) -> ToolResult:
    """Items page from `cursor`. A page always holds at least one item and its next cursor always advances. Refs
    tied to items (their id appears in an item) are returned only for the items on the page; other refs are context."""
    items = result.data.get("items")
    if not isinstance(items, list):
        while _serialize(result) > spec.max_output_bytes:
            if len(result.evidence_refs) > 3:
                result.evidence_refs = result.evidence_refs[-3:]
            elif result.artifacts:
                result.artifacts = []
            else:
                return ToolResult(tool_id=spec.id, ok=False, error_code="OUTPUT_TOO_LARGE", message="result exceeds output cap")
            result.truncated = True
        return result
    linked = _item_ids(items)
    context = [r for r in result.evidence_refs if r.ref_id not in linked]
    by_id = {r.ref_id: r for r in result.evidence_refs if r.ref_id in linked}
    rest = items[cursor:]
    result.data["total_items"] = len(items)
    if cursor:
        result.data["offset"] = cursor
    size = len(rest)
    while True:
        page = rest[:size]
        shown = _item_ids(page)
        result.data["items"] = page
        result.evidence_refs = context + [r for rid, r in by_id.items() if rid in shown]
        result.cursor = cursor + size if cursor + size < len(items) else None
        result.truncated = result.cursor is not None or cursor > 0
        if _serialize(result) <= spec.max_output_bytes:
            return result
        if size > 1:
            size //= 2
        elif len(context) > 3:
            context = context[-3:]
        elif result.artifacts:
            result.artifacts = []
        else:
            return ToolResult(tool_id=spec.id, ok=False, error_code="OUTPUT_TOO_LARGE", message="one item exceeds output cap")


async def run_tool(spec: ToolSpec, snapshot: EvidenceSnapshot, raw_args: dict[str, Any]) -> ToolResult:
    t0 = time.perf_counter()
    try:
        args = spec.input_model.model_validate(raw_args)
        _validate_entities(snapshot, args)
        part: Partial = await asyncio.wait_for(asyncio.to_thread(spec.handler, snapshot, args), timeout=spec.timeout_s)
        cls = part.evidence_class
        from pulse.analyst.domain.evidence import CLASS_RANK

        if CLASS_RANK[cls] > CLASS_RANK[spec.evidence_class_ceiling]:
            cls = spec.evidence_class_ceiling
        if cls == EvidenceClass.INTEGRITY_VERIFIED and part.integrity_status != "HEALTHY":
            cls = EvidenceClass.DETERMINISTIC_CALCULATION
        result = ToolResult(
            tool_id=spec.id, ok=True, data=json.loads(json.dumps(part.data, default=str)), evidence_refs=part.refs,
            integrity_status=part.integrity_status, evidence_class=cls, warnings=part.warnings, artifacts=part.artifacts,
        )
        result = _paginate(spec, result, args.cursor)
    except ValidationError as e:
        result = ToolResult(tool_id=spec.id, ok=False, error_code="INVALID_ARGUMENT", message=str(e.errors(include_url=False, include_input=False))[:300])
    except ToolError as e:
        result = ToolResult(tool_id=spec.id, ok=False, error_code=e.code, message=str(e))
    except asyncio.TimeoutError:
        result = ToolResult(tool_id=spec.id, ok=False, error_code="TIMEOUT", message=f"exceeded {spec.timeout_s}s")
    except Exception as e:  # never raise into the engine
        result = ToolResult(tool_id=spec.id, ok=False, error_code="TOOL_FAILURE", message=type(e).__name__)
    result.latency_ms = round((time.perf_counter() - t0) * 1000, 3)
    result.bytes = _serialize(result)
    return result
