"""Unit & pipeline integration tests for live F1 SignalR ingestion (merged from f1_live.py + f1_ui.py)."""
from __future__ import annotations

import base64
import json
import zlib
from unittest.mock import AsyncMock, patch

import pytest
from fastapi.testclient import TestClient

from pulse.agents.event_control import EventControlAgent
from pulse.agents.fusion import ConsequenceFusionEngine
from pulse.agents.track_state import TrackStateAgent
from pulse.agents.tyre_strategy import TyreStrategyAgent
from pulse.agents.vehicle_response import VehicleResponseAgent
from pulse.circuits import get_circuit
from pulse.contracts import RunMode
from pulse.integrity.agent import IntegrityAgent
from pulse.main import create_app
from pulse.sessions.registry import get_session_by_id
from pulse.state.store import get_state_store
from pulse.stream.live_service import LiveTimingService
from pulse.stream.live_timing import (
    F1LiveEnvelopeTranslator,
    F1LiveStateHub,
    RS,
    _decompress_z_payload,
    merge_f1_delta,
    parse_signalr_core_frames,
    parse_signalr_legacy_frames,
    resolve_circuit_from_session_info,
)


def test_lusail_circuit_and_live_session_registered() -> None:
    c = get_circuit("lusail")
    assert c is not None
    assert c.circuit_id == "lusail"
    assert c.length_meters == 5380.0
    assert len(c.centreline) >= 50
    assert get_circuit("Losail") is not None
    assert get_circuit("qatar") is not None

    meta = get_session_by_id("f1-live-current")
    assert meta is not None
    assert meta.availability_status == "AVAILABLE_LIVE"
    assert meta.data_regime == "PUBLIC"
    assert meta.is_synthetic is False


def test_merge_f1_delta_and_z_decompression() -> None:
    base = {"Lines": {"63": {"Sectors": [{"Value": "32.1", "Segments": [{"Status": 2048}]}]}}}
    patch_obj = {
        "Lines": {"63": {"GapToLeader": "LAP 29", "Sectors": {"0": {"Segments": {"1": {"Status": 2049}}}}}},
        "_deleted": ["stale"],
    }
    merged = merge_f1_delta(base, patch_obj)
    assert "_deleted" not in merged
    assert merged["Lines"]["63"]["GapToLeader"] == "LAP 29"
    assert merged["Lines"]["63"]["Sectors"][0]["Segments"][1]["Status"] == 2049

    comp = zlib.compressobj(wbits=-15)
    raw_bytes = json.dumps({"Cars": {"63": {"Channels": {"0": 295}}}}).encode("utf-8")
    deflated = comp.compress(raw_bytes) + comp.flush()
    b64 = base64.b64encode(deflated).decode("ascii")
    decoded = _decompress_z_payload("CarData.z", b64)
    assert decoded["Cars"]["63"]["Channels"]["0"] == 295


def test_signalr_core_and_legacy_parsers() -> None:
    core_raw = (
        json.dumps({"type": 3, "invocationId": "1", "result": {"LapCount": {"CurrentLap": 30, "TotalLaps": 57}}})
        + RS
        + json.dumps({"type": 1, "target": "feed", "arguments": ["TrackStatus", {"Status": "6", "Message": "VSCDeployed"}, "2026-11-29T16:50:00Z"]})
        + RS
    )
    core_frames = parse_signalr_core_frames(core_raw)
    assert len(core_frames) == 2
    assert core_frames[0][0] == "snapshot" and core_frames[0][1] == "LapCount"
    assert core_frames[1][0] == "update" and core_frames[1][1] == "TrackStatus"

    legacy_raw = json.dumps({
        "I": "1",
        "R": {"SessionStatus": {"Status": "Started"}},
        "M": [{"H": "Streaming", "M": "feed", "A": ["WeatherData", {"AirTemp": "25.0", "TrackTemp": "29.1"}, "2026-11-29T16:51:00Z"]}],
    })
    leg_frames = parse_signalr_legacy_frames(legacy_raw)
    assert len(leg_frames) == 2
    assert leg_frames[0][1] == "SessionStatus"
    assert leg_frames[1][1] == "WeatherData"


def test_resolve_circuit_mapping() -> None:
    assert resolve_circuit_from_session_info({"Meeting": {"Location": "Lusail", "Circuit": {"ShortName": "Lusail"}}}) == "lusail"
    assert resolve_circuit_from_session_info({"Meeting": {"Location": "Yas Island", "Circuit": {"ShortName": "Yas Marina Circuit"}}}) == "yas_marina"
    assert resolve_circuit_from_session_info({"Meeting": {"Country": {"Name": "Great Britain"}}}) == "silverstone"


@pytest.mark.asyncio
async def test_live_timing_service_feeds_agents_and_sia() -> None:
    store = get_state_store()
    store.switch_session("f1-live-current")
    ec = EventControlAgent()
    ts_agent = TrackStateAgent()
    vr = VehicleResponseAgent()
    ty = TyreStrategyAgent()
    fu = ConsequenceFusionEngine()
    ia = IntegrityAgent(wal_path=None, session_id="f1-live-current")
    for ag in (ec, ts_agent, vr, ty, fu, ia):
        store.register_agent(ag)

    emitted = []

    async def process_env(env):
        emitted.append(env)
        store.record_canonical_event(env)
        et = env.event_type.upper()
        if et in {"SESSION_STARTED", "TRACK_STATUS_GREEN", "VSC_DEPLOYED", "RACE_CONTROL_MESSAGE", "WEATHER_OBSERVATION"}:
            await ec.on_event("live", env.run.session_instance_id, env)
            await ts_agent.on_event("live", env.run.session_instance_id, env)
        if et == "LAP_COMPLETED":
            await vr.on_event("live", str(env.subject.driver_number), env)
            await ty.on_event("live", str(env.subject.driver_number), env)
        await ia.on_event("live", str(env.subject.driver_number or "track"), env)

    svc = LiveTimingService()
    svc.set_emitter(process_env)
    svc.translator.reset(session_id="f1-live-current", run_id="run-live-test")

    await svc.ingest_raw_frame("snapshot", "SessionInfo", {
        "Meeting": {"Key": 1301, "Name": "Qatar Grand Prix", "OfficialName": "QATAR GP 2026", "Location": "Lusail", "Circuit": {"ShortName": "Lusail"}},
        "Name": "Race", "Type": "Race", "StartDate": "2026-11-29T19:00:00", "GmtOffset": "03:00:00",
    })
    await svc.ingest_raw_frame("snapshot", "LapCount", {"CurrentLap": 28, "TotalLaps": 57})
    await svc.ingest_raw_frame("snapshot", "DriverList", {
        "63": {"RacingNumber": "63", "Tla": "RUS", "FullName": "George RUSSELL", "TeamName": "Mercedes", "TeamColour": "00D7B6"},
        "12": {"RacingNumber": "12", "Tla": "ANT", "FullName": "Kimi ANTONELLI", "TeamName": "Mercedes", "TeamColour": "00D7B6"},
    })
    await svc.ingest_raw_frame("snapshot", "TimingAppData", {
        "Lines": {
            "63": {"Stints": [{"Compound": "HARD", "TotalLaps": 15}]},
            "12": {"Stints": [{"Compound": "HARD", "TotalLaps": 14}]},
        }
    })
    await svc.ingest_raw_frame("snapshot", "TimingData", {
        "Lines": {
            "63": {"Position": "1", "Line": 1, "NumberOfLaps": 28, "GapToLeader": "LAP 28", "IntervalToPositionAhead": {"Value": "LAP 28"}, "LastLapTime": {"Value": "1:25.123"}, "Sectors": [{"Value": "31.5", "Segments": [{"Status": 2049}]}]},
            "12": {"Position": "2", "Line": 2, "NumberOfLaps": 28, "GapToLeader": "+2.500", "IntervalToPositionAhead": {"Value": "+2.500"}, "LastLapTime": {"Value": "1:25.410"}, "Sectors": [{"Value": "31.7", "Segments": [{"Status": 2048}]}]},
        }
    })
    await svc.ingest_raw_frame("update", "WeatherData", {"AirTemp": "25.1", "TrackTemp": "28.9", "Humidity": "58.8", "WindSpeed": "1.1", "Rainfall": "0"}, "2026-11-29T16:45:00Z")
    await svc.ingest_raw_frame("update", "TrackStatus", {"Status": "6", "Message": "VSCDeployed"}, "2026-11-29T16:45:05Z")
    await svc.ingest_raw_frame("update", "TimingData", {"Lines": {"63": {"NumberOfLaps": 29, "LastLapTime": {"Value": "1:24.999"}, "Speeds": {"ST": {"Value": "318"}}}}}, "2026-11-29T16:46:25Z")

    assert any(e.event_type == "SESSION_STARTED" for e in emitted)
    assert any(e.event_type == "SESSION_ENTRY_LIST" for e in emitted)
    assert any(e.event_type == "LAP_COMPLETED" and e.subject.driver_number == 63 for e in emitted)
    assert any(e.event_type == "VSC_DEPLOYED" for e in emitted)
    assert all(e.run.mode == RunMode.LIVE for e in emitted)
    assert store.projector.circuit_id == "lusail"
    assert store.projector.drivers[63]["lastLap"] == "1:24.999"
    assert ec.active_event_type == "VSC"
    assert ts_agent.current_weather["weather_observed"] is True
    assert len(ia.get_decisions()) >= 1
    assert all(v == "OK" for v in ia.verify_chains().values())
    assert len(svc.get_state_payload()["timingRows"]) == 2
    ia.close()


def test_live_api_endpoints_and_lusail_circuit_route(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PULSE_TRANSPORT_MODE", "MEMORY")
    monkeypatch.setenv("PULSE_SIA_WAL_PATH", "")
    monkeypatch.setenv("PULSE_API_KEY", "")
    monkeypatch.setenv("PULSE_REQUIRE_CONTROL_AUTH", "false")
    from pulse.config import get_settings
    get_settings.cache_clear()

    with patch("pulse.stream.live_service.stream_signalr_forever", new=AsyncMock(return_value=None)):
        app = create_app()
        with TestClient(app) as client:
            c_res = client.get("/api/circuit/lusail")
            assert c_res.status_code == 200
            assert c_res.json()["circuit_id"] == "lusail"

            st_res = client.get("/api/live/status")
            assert st_res.status_code == 200
            assert "status" in st_res.json()

            state_res = client.get("/api/live/state")
            assert state_res.status_code == 200
            assert "timingRows" in state_res.json()

            start_res = client.post("/api/live/start", json={"protocol": "auto"})
            assert start_res.status_code == 200
            assert start_res.json()["status"] == "success"

            stop_res = client.post("/api/live/stop")
            assert stop_res.status_code == 200
            assert stop_res.json()["live"]["running"] is False

            client.post("/api/sessions/select", json={"session_id": "f1-2026-monaco-sim"})
