"""EvidenceSnapshot: an immutable as-of view of one run/session, built at request time.

Tools read only from a snapshot. A pinned `as_of_lap` removes every finding, assessment and SIA revision
recorded after the first evidence of a later lap (no future leakage).
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Iterable

from pulse.analyst.access import AnalystDataAccess

_VERDICT_KEYS = (
    "decision_instance_id", "contract", "scope", "integrity_state", "finality_status", "decision_maturity",
    "resolution_maturity", "diagnosis", "witnesses", "witness_set", "knowledge_time", "revision", "content_hash",
    "assessment_hash", "prev_hash", "roles",
)


def ts(value: str | None) -> datetime:
    """ISO timestamps from Pydantic and SIA differ in format; compare parsed instants, never strings."""
    return datetime.fromisoformat(str(value).replace("Z", "+00:00"))


def notice_key(n: dict[str, Any]) -> str:
    """Official notices have no unique id (notice_id is truncated upstream): key them by content."""
    from pulse.analyst.domain.evidence import content_hash

    return f"notice-{content_hash(n)[:12]}"


def finding_lap(f: dict[str, Any]) -> int | None:
    res = f.get("result") or {}
    for k in ("lap_number", "lap", "current_lap"):
        v = res.get(k)
        if isinstance(v, int) and not isinstance(v, bool):
            return v
    return None


def verdict_lap(v: dict[str, Any]) -> int | None:
    lap = (v.get("scope") or {}).get("lap_number")
    try:
        return int(lap) if lap is not None else None
    except (TypeError, ValueError):
        return None


@dataclass(frozen=True)
class AsOf:
    lap: int | None
    event_time: str | None
    sequence: int
    pinned: bool

    def as_dict(self) -> dict[str, Any]:
        return {"lap": self.lap, "event_time": self.event_time, "sequence": self.sequence, "pinned": self.pinned}


@dataclass(frozen=True)
class EvidenceSnapshot:
    session_id: str
    run_id: str
    as_of: AsOf
    session: dict[str, Any]
    metadata: dict[str, Any] | None
    drivers: tuple[dict[str, Any], ...]
    findings: tuple[dict[str, Any], ...]
    assessment_history: tuple[dict[str, Any], ...]
    verdicts: tuple[dict[str, Any], ...]
    integrity_summary: dict[str, Any]
    chain_status: dict[str, Any]
    notices: tuple[dict[str, Any], ...]
    built_at_monotonic: float = field(default_factory=time.monotonic)

    # --- lookups (pure) ------------------------------------------------
    def driver_numbers(self) -> list[int]:
        return sorted(int(d["number"]) for d in self.drivers if d.get("number") is not None)

    def driver(self, number: int) -> dict[str, Any] | None:
        return next((d for d in self.drivers if d.get("number") == number), None)

    def findings_of(self, types: Iterable[str], driver: int | None = None) -> list[dict[str, Any]]:
        wanted = set(types)
        return [
            f for f in self.findings
            if f.get("finding_type") in wanted and (driver is None or (f.get("subject") or {}).get("driver_number") == driver)
        ]

    def latest_assessment(self, driver: int) -> dict[str, Any] | None:
        hist = self.assessments_for(driver)
        return hist[-1] if hist else None

    def assessments_for(self, driver: int) -> list[dict[str, Any]]:
        return [a for a in self.assessment_history if (a.get("subject") or {}).get("driver_number") == driver]

    def ref_index(self) -> dict[str, str]:
        """Every id a tool may cite → its kind. Used to prove citations resolve to real ids."""
        idx: dict[str, str] = {}
        for f in self.findings:
            idx[f["finding_id"]] = "finding"
        for a in self.assessment_history:
            idx[f"{a['assessment_id']}@v{a.get('assessment_version', 1)}"] = "assessment"
        for v in self.verdicts:
            if v.get("decision_instance_id"):
                idx[str(v["decision_instance_id"])] = "decision"
        seq = self.as_of.sequence
        for key in ("session", "metadata", "integrity-summary", *(f"driver-{n}" for n in self.driver_numbers()),
                    *(notice_key(n) for n in self.notices)):
            idx[f"state:{key}@{seq}"] = "state"
        return idx


def build_snapshot(access: AnalystDataAccess, as_of_lap: int | None = None) -> EvidenceSnapshot:
    session = access.session()
    current_lap = session.get("lap") if isinstance(session.get("lap"), int) else None
    pinned = as_of_lap is not None and (current_lap is None or as_of_lap < current_lap)
    findings = access.findings()
    history = access.assessment_history()
    verdicts = [{k: v.get(k) for k in _VERDICT_KEYS if k in v} for v in access.verdicts()]
    cutoff: str | None = None
    if pinned:
        later = [ts(f["as_of_event_time"]) for f in findings if (finding_lap(f) or -1) > as_of_lap]
        cut = min(later) if later else None
        cutoff = cut.isoformat() if cut else None
        if cut is not None:
            findings = [f for f in findings if ts(f["as_of_event_time"]) < cut]
            history = [a for a in history if ts(a["as_of_event_time"]) < cut]
        findings = [f for f in findings if (finding_lap(f) or 0) <= as_of_lap]
        pinned_verdicts = []
        for v in verdicts:
            lap = verdict_lap(v)
            if lap is not None and lap > as_of_lap:
                continue
            if cutoff is not None and v.get("decision_instance_id"):
                past = access.verdict_as_of(str(v["decision_instance_id"]), cutoff)
                if past is None:
                    continue
                v = {k: past.get(k) for k in _VERDICT_KEYS if k in past}
            pinned_verdicts.append(v)
        verdicts = pinned_verdicts
    chains = access.verify_chains()
    failed = sorted(k for k, s in chains.items() if s != "OK")
    last_time = max((f["as_of_event_time"] for f in findings), key=ts, default=None)
    cut_at = ts(cutoff) if cutoff else None
    # A notice without a parseable time cannot be shown to precede a pinned cutoff: drop it from pinned views.
    notices = tuple(n for n in access.notices() if cut_at is None or (n.get("timestamp_utc") and ts(n["timestamp_utc"]) < cut_at))
    return EvidenceSnapshot(
        session_id=access.session_id(),
        run_id=access.run_id(),
        as_of=AsOf(lap=as_of_lap if pinned else current_lap, event_time=last_time, sequence=access.sequence(), pinned=pinned),
        session=session,
        metadata=access.session_metadata(),
        drivers=tuple({k: v for k, v in d.items() if k not in ("history", "momentumHistory")} for d in access.drivers()),
        findings=tuple(findings),
        assessment_history=tuple(history),
        verdicts=tuple(verdicts),
        integrity_summary=access.integrity_summary(),
        chain_status={"decisions": len(chains), "verified": len(chains) - len(failed), "failed": failed[:50]},
        notices=notices,
    )
