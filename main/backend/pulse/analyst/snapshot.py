"""EvidenceSnapshot: an immutable as-of view of one run/session, built at request time.

Tools read only from a snapshot. A pinned `as_of_lap` removes every finding, assessment and SIA revision
recorded after the first evidence of a later lap (no future leakage).
"""
from __future__ import annotations

import re
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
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


def _int_lap(v: Any) -> int | None:
    if isinstance(v, bool):
        return None
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return int(f) if f.is_integer() and f > 0 else None


def finding_lap(f: dict[str, Any]) -> int | None:
    """The lap a finding is about: result lap fields, else the SIA decision scope (a string, e.g. "4" or "4.0")."""
    res = f.get("result") or {}
    for k in ("lap_number", "lap", "current_lap"):
        lap = _int_lap(res.get(k))
        if lap is not None:
            return lap
    scope = res.get("scope")
    return _int_lap(scope.get("lap_number")) if isinstance(scope, dict) else None


def verdict_lap(v: dict[str, Any]) -> int | None:
    return _int_lap((v.get("scope") or {}).get("lap_number"))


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
    # (lap, ISO time the race first had evidence of that lap completing), ascending; laps <= as_of.lap only.
    lap_ends: tuple[tuple[int, str], ...] = ()
    built_at_monotonic: float = field(default_factory=time.monotonic)

    # --- lookups (pure) ------------------------------------------------
    def lap_at(self, when: str | None) -> int | None:
        """Race lap in progress at `when`: one more than the last lap completed strictly before it."""
        if not when or not self.lap_ends:
            return None
        t = ts(when)
        done = [lap for lap, end in self.lap_ends if ts(end) < t]
        lap = (max(done) + 1) if done else 1
        return min(lap, self.as_of.lap) if self.as_of.lap else lap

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


_DRIVER_STATIC = ("number", "name", "initials", "team", "teamColor")
# Names come from the external entry-list feed but are quoted by tools as trusted strings, so they are reduced to what
# a real name or team needs (letters, digits, space, . ' & -; 40 chars). Anything else cannot reach a prompt as markup.
_NAME_JUNK = re.compile(r"[^\w .'&-]+")
_NAME_CUT = re.compile(r"[<>\"{}\[\]\u202e:].*$")


def _clean_name(v: Any) -> Any:
    if not isinstance(v, str):
        return v
    return " ".join(_NAME_JUNK.sub(" ", _NAME_CUT.sub("", v)).split())[:40]
_SESSION_STATIC = ("sessionId", "sessionName", "sessionType", "circuitId", "totalLaps", "sourceProvenance",
                   "datasetClassification", "dataRegime", "isSynthetic", "licenceReference", "timingBaseline")


def lap_index(findings: list[dict[str, Any]], verdicts: list[dict[str, Any]]) -> dict[int, datetime]:
    """Earliest time any lap-scoped evidence (A3 lap findings, SIA decision scopes) refers to each lap: the moment
    the leader completed it. The store keeps no lap timeline, so this is derived from authoritative evidence."""
    out: dict[int, datetime] = {}
    for f in findings:
        lap, when = finding_lap(f), f.get("as_of_event_time")
        if lap is not None and when:
            t = ts(when)
            if lap not in out or t < out[lap]:
                out[lap] = t
    # Ends must be monotonic: a lap cannot end before an earlier lap ended.
    latest = None
    for lap in sorted(out, reverse=True):
        if latest is not None and out[lap] > latest:
            out[lap] = latest
        latest = out[lap]
    return out


def build_snapshot(access: AnalystDataAccess, as_of_lap: int | None = None) -> EvidenceSnapshot:
    """As of lap N = what PULSE knew when the leader completed lap N (one rule for every kind of evidence).
    Live projections that cannot be reconstructed for that moment (positions, tyres, gaps, session status, the
    integrity summary) are reduced to static identity fields, never shown as if they were the past."""
    session = access.session()
    current_lap = session.get("lap") if isinstance(session.get("lap"), int) else None
    pinned = as_of_lap is not None and (current_lap is None or as_of_lap < current_lap)
    findings = access.findings()
    history = access.assessment_history()
    verdicts = [{k: v.get(k) for k in _VERDICT_KEYS if k in v} for v in access.verdicts()]
    notices = list(access.notices())
    drivers = [{k: _clean_name(v) if k in ("name", "initials", "team") else v for k, v in d.items()
                if k not in ("history", "momentumHistory")} for d in access.drivers()]
    integrity_summary = access.integrity_summary()
    laps = lap_index(findings, verdicts)
    cutoff: str | None = None
    if pinned:
        later = [t for lap, t in laps.items() if lap > as_of_lap]
        cut, inclusive = (laps[as_of_lap], True) if as_of_lap in laps else ((min(later), False) if later else (None, False))
        if cut is None:  # no lap-scoped evidence at or after N: nothing can be placed in time; show nothing
            cut, inclusive = datetime.min.replace(tzinfo=timezone.utc), False
        known = (lambda t: t <= cut) if inclusive else (lambda t: t < cut)
        cutoff = cut.isoformat()
        findings = [f for f in findings if known(ts(f["as_of_event_time"])) and (finding_lap(f) or 0) <= as_of_lap]
        history = [a for a in history if known(ts(a["as_of_event_time"]))]
        notices = [n for n in notices if n.get("timestamp_utc") and known(ts(n["timestamp_utc"]))]
        pinned_verdicts = []
        for v in verdicts:
            lap = verdict_lap(v)
            if lap is not None and lap > as_of_lap:
                continue
            past = access.verdict_as_of(str(v["decision_instance_id"]), cutoff) if v.get("decision_instance_id") else None
            if past is None:
                continue
            pinned_verdicts.append({k: past.get(k) for k in _VERDICT_KEYS if k in past})
        verdicts = pinned_verdicts
        drivers = [{k: d.get(k) for k in _DRIVER_STATIC if k in d} for d in drivers]
        session = {**{k: session.get(k) for k in _SESSION_STATIC if k in session}, "lap": as_of_lap}
        dist: dict[str, int] = {}
        for v in verdicts:
            st = str(v.get("integrity_state") or "UNKNOWN")
            dist[st] = dist.get(st, 0) + 1
        worst = next((x for x in ("DEGRADED", "UNKNOWN", "SUSPECT", "HEALTHY") if dist.get(x)), None)
        integrity_summary = {"overall_state": worst, "state_distribution": dist, "decision_count": len(verdicts),
                             "reconstructed_as_of": cutoff}
    chains = access.verify_chains()
    failed = sorted(k for k, st in chains.items() if st != "OK")
    last_time = cutoff if pinned else max((f["as_of_event_time"] for f in findings), key=ts, default=None)
    as_of_lap_eff = as_of_lap if pinned else current_lap
    lap_ends = tuple((lap, laps[lap].isoformat()) for lap in sorted(laps) if as_of_lap_eff is None or lap <= as_of_lap_eff)
    return EvidenceSnapshot(
        session_id=access.session_id(),
        run_id=access.run_id(),
        as_of=AsOf(lap=as_of_lap_eff, event_time=last_time, sequence=access.sequence(), pinned=pinned),
        session=session,
        metadata=access.session_metadata(),
        drivers=tuple(drivers),
        findings=tuple(findings),
        assessment_history=tuple(history),
        verdicts=tuple(verdicts),
        integrity_summary=integrity_summary,
        chain_status={"decisions": len(chains), "verified": len(chains) - len(failed), "failed": failed[:50]},
        notices=tuple(notices),
        lap_ends=lap_ends,
    )
