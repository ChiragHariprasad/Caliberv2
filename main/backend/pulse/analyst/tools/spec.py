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
    return _CTRL.sub(" ", str(text))[:UNTRUSTED_MAX].strip()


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
    return len(result.model_dump_json().encode())


def _paginate(spec: ToolSpec, result: ToolResult, cursor: int) -> ToolResult:
    items = result.data.get("items")
    if isinstance(items, list):
        result.data["items"] = items[cursor:]
        result.data["total_items"] = len(items)
        if cursor:
            result.data["offset"] = cursor
    while _serialize(result) > spec.max_output_bytes:
        page = result.data.get("items")
        if isinstance(page, list) and page:
            keep = len(page) // 2
            result.data["items"] = page[:keep]
            result.cursor = cursor + keep
        elif len(result.evidence_refs) > 3:
            result.evidence_refs = result.evidence_refs[-3:]  # newest refs; full list is reachable by paging items
        elif result.artifacts:
            result.artifacts = []
        else:
            return ToolResult(tool_id=spec.id, ok=False, error_code="OUTPUT_TOO_LARGE", message="result exceeds output cap")
        result.truncated = True
        if isinstance(result.data.get("items"), list):
            shown = {str(v) for it in result.data["items"] if isinstance(it, dict) for v in it.values()}
            kept = [r for r in result.evidence_refs if r.ref_id in shown]
            if kept or result.data["items"] == []:
                result.evidence_refs = kept or result.evidence_refs[-3:]
    return result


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
