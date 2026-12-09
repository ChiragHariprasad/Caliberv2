"""Phase 3 regression fixtures: SIA verdict semantics on runtime contracts and Fusion's state table."""
from __future__ import annotations

from typing import Any

import pytest

from pulse.agents.fusion import ConsequenceFusionEngine
from pulse.contracts import Finding, FindingStatus, Interpretation, Subject
from pulse.integrity.agent import IntegrityAgent
from pulse.simulator.scenarios import create_envelope
from pulse.stream.bus import PulseEventBus

from test_runtime_agent_dispatch import OfflineBroker

SID = "sim-2026-monaco"


def _env(eid: str, et: str, ms: int, provider: str = "PULSE_SYNTHETIC_SIM", **kw: Any):
    e = create_envelope(eid, et, ms, **kw)
    # The shared helper now labels envelopes SIMULATED (P1-02); real providers carry OBSERVED evidence.
    interp = "SIMULATED" if "SIM" in provider else "OBSERVED"
    return e.model_copy(update={"source": e.source.model_copy(update={"provider": provider}),
                                "quality": e.quality.model_copy(update={"interpretation": interp})})


async def _drive(ia: IntegrityAgent, events: list) -> None:
    for e in events:
        await ia.on_event("t", "k", e)


# Real timing (one FOM lineage): simulated providers are graded LOW and never reach HEALTHY (P1-02).
def _lap(eid: str, ms: int, lap: int, secs: float, provider: str = "OPENF1", driver: int = 16):
    return _env(eid, "LAP_COMPLETED", ms, provider, driver_number=driver,
                payload={"lap_number": lap, "lap_time_seconds": secs})


def _advance(ms: int):
    # A late weather reading advances the knowledge clock past every lap slot cutoff.
    return _env(f"adv-{ms}", "WEATHER_OBSERVATION", ms, payload={"air_temp_c": 21.0})


def _verdict(ia: IntegrityAgent, iid: str) -> dict:
    v = ia.get_verdict(iid)
    assert v is not None, iid
    return v


def _codes(v: dict) -> set[str]:
    return {w["code"] for w in v.get("witnesses") or []}


@pytest.fixture
def ia():
    agent = IntegrityAgent(bus=PulseEventBus(broker=OfflineBroker()), wal_path=None, session_id=SID)
    yield agent
    agent.close()


async def test_single_origin_clean_lap_finalises_healthy(ia: IntegrityAgent) -> None:
    await _drive(ia, [_env("s0", "SESSION_STARTED", 0), _lap("l2", 180_000, 2, 90.1), _advance(900_000)])
    v = _verdict(ia, f"lap_time@{SID}|16|2")
    assert v["finality_status"] == "FINAL"
    assert v["integrity_state"] == "HEALTHY", (v["integrity_state"], _codes(v))
    assert "INDEPENDENCE_NOT_ESTABLISHED" in " ".join(v.get("limitations") or []) or "INFORMATIONAL_CORROBORATION_ONLY" in " ".join(v.get("limitations") or [])


async def test_single_origin_real_violation_is_degraded_with_witness(ia: IntegrityAgent) -> None:
    await _drive(ia, [_env("s0", "SESSION_STARTED", 0), _lap("l2", 180_000, 2, 400.0), _advance(900_000)])
    v = _verdict(ia, f"lap_time@{SID}|16|2")
    # Fault diagnosis attributes the bounds violation to the only origin and excludes it: fail closed,
    # with witnesses that explain the DEGRADED state.
    assert v["integrity_state"] == "DEGRADED"
    assert "EXCLUDED_FAULTY_ORIGIN" in _codes(v)
    assert v["diagnosis"]["result"] == "EXCLUDED_FAULTS" and v["diagnosis"]["excluded_items"]
    assert not v["primary_binding_witness"].startswith("COMMON_CAUSE_EXPOSURE")


async def test_multi_origin_agreeing_is_healthy(ia: IntegrityAgent) -> None:
    await _drive(ia, [_env("s0", "SESSION_STARTED", 0), _lap("l2a", 180_000, 2, 90.10),
                      _lap("l2b", 180_200, 2, 90.12, provider="FASTF1"), _advance(900_000)])
    v = _verdict(ia, f"lap_time@{SID}|16|2")
    assert v["integrity_state"] == "HEALTHY", _codes(v)


async def test_multi_origin_conflict_is_not_healthy(ia: IntegrityAgent) -> None:
    await _drive(ia, [_env("s0", "SESSION_STARTED", 0), _lap("l2a", 180_000, 2, 90.1),
                      _lap("l2b", 180_200, 2, 91.4, provider="FASTF1"), _advance(900_000)])
    v = _verdict(ia, f"lap_time@{SID}|16|2")
    assert v["integrity_state"] != "HEALTHY"
    assert _codes(v) & {"UNRESOLVED_CONFLICT", "EXCLUDED_FAULTY_ORIGIN", "DIAGNOSIS_AMBIGUOUS", "EXCLUDED_FAULTS"}


async def test_missing_reference_fact_is_not_degraded(ia: IntegrityAgent) -> None:
    # No lap time in payload -> no lap_start fact; the end-of-lap position (CH-30/S-3) has its own contract.
    await _drive(ia, [_env("s0", "SESSION_STARTED", 0),
                      _env("p", "LAP_COMPLETED", 120_000, provider="OPENF1", driver_number=16, payload={"position": 3, "lap_number": 2}),
                      _advance(900_000)])
    v = _verdict(ia, f"driver_position@{SID}|16|2")
    assert v["integrity_state"] == "HEALTHY", _codes(v)


async def test_post_finality_evidence_is_quarantined_not_verdict_changing(ia: IntegrityAgent) -> None:
    await _drive(ia, [_env("s0", "SESSION_STARTED", 0),
                      _env("p1", "LAP_COMPLETED", 120_000, provider="OPENF1", driver_number=16, payload={"position": 3, "lap_number": 2}),
                      _advance(900_000),
                      _env("p2", "LAP_COMPLETED", 901_000, provider="OPENF1", driver_number=16, payload={"position": 9, "lap_number": 2})])
    v = _verdict(ia, f"driver_position@{SID}|16|2")
    assert v["integrity_state"] == "HEALTHY"
    assert any(q["code"] == "POST_FINALITY_QUARANTINED" for q in ia.engine.quarantined_items)
    assert ia.get_accounting()["dispositions"]["REJECTED"]["ATOM_QUARANTINED"] == 1


# ---------------------------------------------------------------- Fusion state table


def _bus() -> PulseEventBus:
    return PulseEventBus(broker=OfflineBroker())


def _alert(fid: str, contract: str, scope: dict, state: str, codes: list[str] | None = None, version: int = 1) -> Finding:
    return Finding(
        finding_id=fid, finding_version=version, agent_id="agent-06-integrity", finding_type="INTEGRITY_ASSESSMENT",
        session_id="s", run_id="r", subject=Subject(driver_number=1), trigger_event_id="e",
        as_of_event_time="2026-05-24T14:00:00Z", model_version="1", interpretation=Interpretation.DERIVED,
        assessment_status=FindingStatus.PROVISIONAL,
        result={"integrity_state": state, "contract_id": contract, "scope": scope, "finality_status": "FINAL"},
        reason_codes=codes or [], evidence_refs=["e"],
    )


def _pace(fid: str, driver: int, lap: int) -> Finding:
    return Finding(
        finding_id=fid, agent_id="agent-03-vehicle-response", finding_type="PACE_DEVIATION", session_id="s", run_id="r",
        subject=Subject(driver_number=driver), trigger_event_id=f"ev-{fid}", as_of_event_time="2026-05-24T14:00:00Z",
        model_version="1", interpretation=Interpretation.DERIVED, assessment_status=FindingStatus.PROVISIONAL,
        result={"lap_number": lap, "pace_delta_sec": 0.4, "baseline_status": "STINT_ROLLING_CALIBRATED",
                "clean_air": True, "clean_air_status": "CLEAN_AIR_CONFIRMED", "baseline_sample_count": 6},
        evidence_refs=[f"ev-{fid}"],
    )


def _lapscope(d: int, lap: int) -> dict:
    return {"session_id": "s", "driver_id": str(d), "lap_number": str(lap)}


async def _status_after(alerts: list[Finding], pace: Finding) -> Any:
    fu = ConsequenceFusionEngine(bus=_bus())
    for a in alerts:
        await fu.on_finding("t", "k", a)
    await fu.on_finding("t", "k", pace)
    return fu._scoped_assessments[("s", pace.subject.driver_number)]


async def test_degraded_on_same_lap_rejects() -> None:
    a = await _status_after([_alert("a", "lap_time", _lapscope(7, 5), "DEGRADED", ["CONSTRAINT_VIOLATION"])], _pace("p", 7, 5))
    assert a.status == FindingStatus.REJECTED
    assert any(r.startswith("SIA_INTEGRITY_DEGRADED") for r in a.uncertainty["integrity_reasons"])


async def test_degraded_other_lap_other_driver_or_unrelated_contract_does_not_reject() -> None:
    alerts = [
        _alert("a1", "lap_time", _lapscope(7, 4), "DEGRADED"),
        _alert("a2", "lap_time", _lapscope(8, 5), "DEGRADED"),
        _alert("a3", "weather_observation", {"session_id": "s"}, "DEGRADED"),
        _alert("a4", "lap_time", _lapscope(7, 5), "HEALTHY"),
    ]
    a = await _status_after(alerts, _pace("p", 7, 5))
    assert a.status != FindingStatus.REJECTED
    assert a.uncertainty["evidence_coverage"] == 1.0


async def test_unknown_and_suspect_are_provisional_with_reason_never_rejected_or_confirmed() -> None:
    a = await _status_after([_alert("a", "lap_time", _lapscope(7, 5), "UNKNOWN", ["MISSING_REFERENCE_FACT"])], _pace("p", 7, 5))
    assert a.status == FindingStatus.PROVISIONAL
    assert any(r.startswith("SIA_INTEGRITY_UNKNOWN:insufficient_evidence") for r in a.uncertainty["integrity_reasons"])
    b = await _status_after([_alert("b", "lap_time", _lapscope(7, 5), "SUSPECT", ["WITHIN_UNCERTAINTY"])], _pace("q", 7, 5))
    assert b.status == FindingStatus.PROVISIONAL
    assert any(r.startswith("SIA_INTEGRITY_SUSPECT") for r in b.uncertainty["integrity_reasons"])


async def test_missing_sia_evidence_reports_coverage_zero_and_no_confidence() -> None:
    a = await _status_after([], _pace("p", 7, 5))
    assert a.status != FindingStatus.CONFIRMED
    assert a.uncertainty["evidence_coverage"] == 0.0
    assert a.uncertainty["confidence_basis"] == "unavailable"
    assert "confidence_score" not in a.uncertainty
