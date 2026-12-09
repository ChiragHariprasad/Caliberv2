"""Session tools: summary, metadata, race status, race-control timeline (text returned as untrusted data)."""
from __future__ import annotations

from pydantic import Field, model_validator

from pulse.analyst.domain.evidence import EvidenceClass, ref_for_finding, ref_for_state
from pulse.analyst.snapshot import EvidenceSnapshot, notice_key, ts
from pulse.analyst.tools.spec import Partial, ToolInput, ToolSpec, untrusted

RACE_CONTROL_TYPES = {"RACE_EVENT_LIFECYCLE", "STEWARD_ACTION", "DRIVER_RETIREMENT"}


class NoArgs(ToolInput):
    pass


def lap_at(snapshot: EvidenceSnapshot, event_time: str) -> int | None:
    """Race lap in progress at an instant: highest lap any driver had completed by then, plus one.
    Derived only from recorded A3 lap findings."""
    t = ts(event_time)
    done = [f["result"]["lap_number"] for f in snapshot.findings_of({"PACE_DEVIATION"})
            if isinstance((f.get("result") or {}).get("lap_number"), int) and ts(f["as_of_event_time"]) <= t]
    return (max(done) + 1) if done else 1


def _get_session_summary(s: EvidenceSnapshot, _: NoArgs) -> Partial:
    ses = s.session
    return Partial(
        data={
            "session_id": s.session_id,
            "session_name": ses.get("sessionName"),
            "lap": ses.get("lap"),
            "total_laps": ses.get("totalLaps"),
            "status": ses.get("status"),
            "data_regime": ses.get("dataRegime"),
            "driver_count": len(s.drivers),
            "leader": next(({"driver": d.get("number"), "name": d.get("name")} for d in s.drivers if d.get("position") == 1), None),
            "integrity_overall": s.integrity_summary.get("overall_state"),
            "integrity_state_counts": s.integrity_summary.get("state_distribution"),
            "assessment_count": len({a["assessment_id"] for a in s.assessment_history}),
        },
        refs=[ref_for_state(s.session_id, "session", s.as_of.sequence, ses),
              ref_for_state(s.session_id, "integrity-summary", s.as_of.sequence, s.integrity_summary, source="agent-06-integrity")],
        evidence_class=EvidenceClass.DIRECT_OBSERVATION,
        integrity_status=s.integrity_summary.get("overall_state") or "UNKNOWN",
    )


def _get_session_metadata(s: EvidenceSnapshot, _: NoArgs) -> Partial:
    m = s.metadata or {}
    keys = ("grand_prix_name", "season", "circuit_id", "session_type", "total_laps", "data_regime",
            "dataset_classification", "source_provenance", "declared_source_origins", "is_synthetic")
    return Partial(data={k: m.get(k) for k in keys}, evidence_class=EvidenceClass.DIRECT_OBSERVATION,
                   refs=[ref_for_state(s.session_id, "metadata", s.as_of.sequence, m, source="SessionRegistry")] if m else [],
                   warnings=[] if m else ["SESSION_NOT_IN_REGISTRY"])


def _get_race_status(s: EvidenceSnapshot, _: NoArgs) -> Partial:
    ses = s.session
    lc = s.findings_of({"RACE_EVENT_LIFECYCLE"})
    last = lc[-1] if lc else None
    return Partial(
        data={
            "lap": s.as_of.lap,
            "total_laps": ses.get("totalLaps"),
            "status": ses.get("status") if not s.as_of.pinned else None,
            "last_race_event": (last or {}).get("result", {}).get("event_type"),
            "last_race_event_lifecycle": (last or {}).get("result", {}).get("lifecycle"),
        },
        refs=[ref_for_state(s.session_id, "session", s.as_of.sequence, ses)] + ([ref_for_finding(last)] if last else []),
        evidence_class=EvidenceClass.DIRECT_OBSERVATION,
        warnings=["LIVE_STATUS_HIDDEN_FOR_PINNED_AS_OF"] if s.as_of.pinned else [],
    )


def _rc_items(s: EvidenceSnapshot, lap_from: int | None, lap_to: int | None) -> tuple[list[dict], list]:
    items, refs = [], []
    for f in s.findings_of(RACE_CONTROL_TYPES):
        lap = lap_at(s, f["as_of_event_time"])
        if lap_from is not None and lap is not None and lap < lap_from:
            continue
        if lap_to is not None and lap is not None and lap > lap_to:
            continue
        res = f.get("result") or {}
        items.append({
            "ref": f["finding_id"],
            "lap": lap,
            "type": f["finding_type"],
            "event_type": res.get("event_type"),
            "lifecycle": res.get("lifecycle"),
            "driver": (f.get("subject") or {}).get("driver_number"),
            "untrusted_text": untrusted(next((res[k] for k in ("message", "detail", "decision", "reason", "location", "title") if res.get(k)), None)),
        })
        refs.append(ref_for_finding(f))
    for n in s.notices:  # official race-control notices: their text is untrusted data
        lap = lap_at(s, n["timestamp_utc"]) if n.get("timestamp_utc") else None
        if (lap_from is not None and lap is not None and lap < lap_from) or (lap_to is not None and lap is not None and lap > lap_to):
            continue
        ref = ref_for_state(s.session_id, notice_key(n), s.as_of.sequence, n, source="OfficialNotices")
        items.append({
            "ref": ref.ref_id,
            "lap": lap,
            "type": "OFFICIAL_NOTICE",
            "event_type": n.get("category"),
            "lifecycle": n.get("flag"),
            "driver": None,
            "untrusted_text": untrusted(" - ".join(str(n[k]) for k in ("title", "detail") if n.get(k)) or None),
        })
        refs.append(ref)
    order = sorted(range(len(items)), key=lambda i: (items[i]["lap"] is None, items[i]["lap"] or 0))
    return [items[i] for i in order], [refs[i] for i in order]


def _get_race_control_timeline(s: EvidenceSnapshot, _: NoArgs) -> Partial:
    items, refs = _rc_items(s, None, None)
    kinds = sorted({str(i["event_type"] or i["type"]) for i in items})
    return Partial(data={"event_types": kinds, "items": items}, refs=refs[-8:], evidence_class=EvidenceClass.DIRECT_OBSERVATION)


class LapWindow(ToolInput):
    lap_from: int = Field(ge=1, le=200)
    lap_to: int = Field(ge=1, le=200)

    @model_validator(mode="after")
    def _order(self) -> "LapWindow":
        if self.lap_to < self.lap_from:
            raise ValueError("lap_to must be >= lap_from")
        return self


def _get_session_event_window(s: EvidenceSnapshot, a: LapWindow) -> Partial:
    items, refs = _rc_items(s, a.lap_from, a.lap_to)
    kinds = sorted({str(i["event_type"] or i["type"]) for i in items})
    return Partial(data={"lap_from": a.lap_from, "lap_to": a.lap_to, "event_types": kinds, "items": items}, refs=refs[-8:],
                   evidence_class=EvidenceClass.DIRECT_OBSERVATION)


TOOLS = [
    ToolSpec("get_session_summary", "Session, lap, status, leader and integrity overview", NoArgs, _get_session_summary, EvidenceClass.DIRECT_OBSERVATION),
    ToolSpec("get_session_metadata", "Registry metadata: event, provenance, declared source origins", NoArgs, _get_session_metadata, EvidenceClass.DIRECT_OBSERVATION),
    ToolSpec("get_race_status", "Current lap, status and last race-control lifecycle event", NoArgs, _get_race_status, EvidenceClass.DIRECT_OBSERVATION),
    ToolSpec("get_race_control_timeline", "Race-control events with lap (text is untrusted data)", NoArgs, _get_race_control_timeline, EvidenceClass.DIRECT_OBSERVATION),
    ToolSpec("get_session_event_window", "Race-control events within a lap window", LapWindow, _get_session_event_window, EvidenceClass.DIRECT_OBSERVATION),
]
