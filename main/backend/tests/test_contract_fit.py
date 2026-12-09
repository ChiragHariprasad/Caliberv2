"""Phase 2 (CH-30, S-3, S-4, S-5): SIA contracts fit the data they judge.

Measured on full Silverstone 2023 before the change: 954 of 970 lap_time decisions DEGRADED,
0 driver_position decisions, 29 of 36 pit-window assessments REJECTED. The DEGRADED state came
from a 30 s freshness limit on a completed lap time (a one-off record that never "ages"); the
COMMON_CAUSE_EXPOSURE label was only the precedence pick among the warnings, not the cause.
"""
from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from pulse.contracts import EventEnvelope
from pulse.integrity.agent import IntegrityAgent
from pulse.integrity.contracts import get_contract_by_id

T0 = datetime(2023, 7, 9, 14, 0, tzinfo=UTC)


def _env(eid: str, etype: str, payload: dict, dn: int | None = None, t_ms: int = 0,
         provider: str = "OPENF1", interp: str = "OBSERVED") -> EventEnvelope:
    return EventEnvelope.model_validate({
        "event_id": eid, "event_type": etype,
        "source": {"provider": provider, "adapter": "openf1_laps", "source_record_id": eid, "capture_id": "c"},
        "run": {"run_id": "r", "session_instance_id": "s", "mode": "REPLAY"},
        "session": {"season": 2023, "meeting_id": "m", "session_id": "s"},
        "time": {"event_time_utc": (T0 + timedelta(milliseconds=t_ms)).isoformat(), "session_elapsed_ms": t_ms},
        "subject": {"driver_number": dn}, "payload": payload, "quality": {"interpretation": interp},
    })


async def _run(events: list[EventEnvelope]) -> dict[tuple[str, str], dict]:
    agent = IntegrityAgent()

    async def _sink(_f) -> None:
        return None

    agent.emit_finding = _sink
    for e in events:
        await agent.on_event("t", "k", e)
    out = {}
    for v in agent.get_all_verdicts():
        sc = v.get("scope") or {}
        out[((v.get("contract") or {}).get("id"), sc.get("driver_id"))] = v
    return out


def _race(provider: str = "OPENF1", interp: str = "OBSERVED") -> list[EventEnvelope]:
    ev = [_env("start", "SESSION_STARTED", {}, t_ms=0)]
    ev.append(_env("lap-4-1", "LAP_COMPLETED", {"lap": 1, "lap_time_seconds": 96.874, "position": 1},
                   dn=4, t_ms=96_874, provider=provider, interp=interp))
    # 1 Hz position stream for the same driver: must not open a decision per sample (S-3)
    ev += [_env(f"pos-{i}", "POSITION_UPDATE", {"position": 1, "lap": 2}, dn=4, t_ms=97_000 + i * 1000) for i in range(30)]
    # time moves on (another driver's laps) well past every slot deadline
    ev += [_env(f"lap-16-{n}", "LAP_COMPLETED", {"lap": n, "lap_time_seconds": 97.0, "position": 2},
                dn=16, t_ms=97_500 + (n - 1) * 97_000) for n in range(1, 6)]
    return ev


@pytest.mark.asyncio
async def test_completed_observed_lap_is_healthy_after_finality() -> None:
    v = (await _run(_race()))[("lap_time", "4")]
    assert v["integrity_state"] == "HEALTHY", v["primary_binding_witness"]
    assert v["finality_status"] in {"FINAL", "FINALIZED"}


@pytest.mark.asyncio
async def test_position_is_judged_once_per_driver_lap_not_per_sample() -> None:
    verdicts = await _run(_race())
    pos = [k for k in verdicts if k[0] == "driver_position"]
    assert ("driver_position", "4") in verdicts
    assert verdicts[("driver_position", "4")]["integrity_state"] == "HEALTHY"
    assert len(pos) == 2  # drivers 4 and 16, latest lap each; the 30 samples opened nothing


@pytest.mark.asyncio
async def test_simulated_lap_never_becomes_healthy() -> None:
    v = (await _run(_race(provider="CALIBRE_SIM", interp="SIMULATED")))[("lap_time", "4")]
    assert v["integrity_state"] != "HEALTHY"


def test_one_off_records_do_not_age_but_streams_still_do() -> None:
    """Lap times, end-of-lap positions and per-slot weather readings are records: they do not age."""
    assert not get_contract_by_id("lap_time")["roles"]["lap_record"]["freshness"]
    assert not get_contract_by_id("driver_position")["roles"]["position_report"]["freshness"]
    # Merge decision (docs/20-merge-reconciliation.md): a weather reading is one reading per slot, timed by the
    # slot deadline, not by an age limit that made every finalised decision DEGRADED.
    assert not get_contract_by_id("weather_observation")["roles"]["weather_reading"]["freshness"]


@pytest.mark.asyncio
async def test_session_elapsed_lap_atoms_resolve_to_utc_without_illegal_time_class() -> None:
    """S-5: lap atoms are SESSION_ELAPSED; the contract wants ABSOLUTE_UTC. The conversion is legal via the
    session_t0 reference fact, so this is a declared dependency (S:PULSE_PIPELINE), not a mismatch."""
    v = (await _run(_race()))[("lap_time", "4")]
    assert not any("ILLEGAL_TIME_CLASS" in w for w in v.get("witness_set") or [])
    assert "PULSE_PIPELINE" in v["source_origins"]
