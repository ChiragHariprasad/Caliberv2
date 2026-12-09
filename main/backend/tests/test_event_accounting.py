"""Phase 1: every agent input ends in exactly one EventDisposition with a declared reason."""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest

from pulse.agents.base import AccountingGapError, EventDisposition
from pulse.agents.fusion import ConsequenceFusionEngine
from pulse.agents.vehicle_response import VehicleResponseAgent
from pulse.contracts import Finding, FindingStatus, Interpretation, Subject
from pulse.integrity.agent import IntegrityAgent
from pulse.simulator.scenarios import create_envelope
from pulse.stream.bus import PulseEventBus

from test_runtime_agent_dispatch import OfflineBroker, _dispatch, runtime  # noqa: F401  (fixture reuse)

REPO = Path(__file__).resolve().parents[3]


def _bus() -> PulseEventBus:
    return PulseEventBus(broker=OfflineBroker())


def _lap(i: int, **payload: Any):
    base = {"lap_number": i, "lap_time_seconds": 90.0 + i * 0.05, "compound": "MEDIUM", "stint_id": 1,
            "position": 1, "interval_sec": 5.0, "total_laps": 58}
    base.update(payload)
    return create_envelope(event_id=f"acc-lap-{i}-{len(payload)}", event_type="LAP_COMPLETED",
                           elapsed_ms=i * 90_000, driver_number=16, payload=base)


def _disp(agent, disposition: EventDisposition) -> dict[str, int]:
    return agent.get_accounting()["dispositions"].get(disposition.value, {})


async def test_processed_and_filtered_dispositions() -> None:
    vr = VehicleResponseAgent(bus=_bus())
    await vr.on_event("t", "k", _lap(2))
    await vr.on_event("t", "k", create_envelope("acc-w", "WEATHER_OBSERVATION", 1000, payload={"air_temp_c": 20}))
    assert _disp(vr, EventDisposition.PROCESSED) == {"FINDING_EMITTED": 1}
    assert _disp(vr, EventDisposition.FILTERED_AS_IRRELEVANT) == {"OUT_OF_CONTRACT_TOPIC": 1}
    vr.assert_accounting()


async def test_rejected_missing_lap_time_and_missing_driver() -> None:
    vr = VehicleResponseAgent(bus=_bus())
    await vr.on_event("t", "k", _lap(3, lap_time_seconds=None))
    await vr.on_event("t", "k", create_envelope("acc-nodrv", "LAP_COMPLETED", 1000, payload={"lap_time_seconds": 90.0}))
    assert _disp(vr, EventDisposition.REJECTED) == {"MISSING_LAP_TIME": 1, "NO_DRIVER_SUBJECT": 1}
    vr.assert_accounting()


async def test_failed_disposition_on_exception(monkeypatch: pytest.MonkeyPatch) -> None:
    vr = VehicleResponseAgent(bus=_bus())

    def boom(*_a: Any, **_k: Any) -> Any:
        raise RuntimeError("estimator failure")

    monkeypatch.setattr(vr.pace_estimator, "predict_baseline", boom)
    await vr.on_event("t", "k", _lap(4))
    assert _disp(vr, EventDisposition.FAILED) == {"EXCEPTION": 1}
    assert vr.failures == 1
    vr.assert_accounting()


def _finding(fid: str, **kw: Any) -> Finding:
    data = dict(finding_id=fid, agent_id="agent-03-vehicle-response", finding_type="PACE_DEVIATION",
                session_id="s1", run_id="r1", subject=Subject(driver_number=16), trigger_event_id="e1",
                as_of_event_time="2026-05-24T14:00:00Z", model_version="1", assessment_status=FindingStatus.PROVISIONAL, interpretation=Interpretation.DERIVED,
                result={"pace_delta_sec": 0.1, "baseline_status": "STINT_ROLLING_CALIBRATED", "clean_air": True},
                evidence_refs=["e1"])
    data.update(kw)
    return Finding(**data)


async def test_fusion_duplicate_invalid_and_session_level() -> None:
    fu = ConsequenceFusionEngine(bus=_bus())
    f = _finding("f-dup")
    await fu.on_finding("t", "k", f)
    await fu.on_finding("t", "k", f)
    await fu.on_finding("t", "k", {"finding_id": "bad", "nonsense": True})
    await fu.on_finding("t", "k", _finding("f-sess", subject=Subject()))
    assert _disp(fu, EventDisposition.DUPLICATE) == {"DUPLICATE_INPUT": 1}
    assert _disp(fu, EventDisposition.REJECTED) == {"INVALID_PAYLOAD": 1}
    assert _disp(fu, EventDisposition.PROCESSED) == {"FINDING_EMITTED": 1, "SESSION_LEVEL_CONTEXT": 1}
    fu.assert_accounting()


async def test_integrity_no_role_mapping_and_heartbeat_policy() -> None:
    ia = IntegrityAgent(bus=_bus(), wal_path=None, session_id="sim-2026-monaco")
    await ia.on_event("t", "k", create_envelope("acc-pit", "PIT_ENTRY", 1000, driver_number=16))
    # CH-30/S-3: 1 Hz POSITION_UPDATE samples are no longer evidence (position is judged per driver-lap);
    # the heartbeat throttle still applies to repeated healthy speed samples.
    for i, ms in enumerate((2000, 3000)):
        spd = create_envelope(f"acc-spd-{i}", "CAR_TELEMETRY", ms, driver_number=16,
                              payload={"speed_kph": 80.0, "lap_number": 2})
        # Only healthy (observed) heartbeats are throttled; the helper defaults to SIMULATED.
        await ia.on_event("t", "k", spd.model_copy(update={"quality": spd.quality.model_copy(update={"interpretation": "OBSERVED"})}))
    acc = ia.get_accounting()
    assert acc["dispositions"]["FILTERED_AS_IRRELEVANT"] == {"NO_ROLE_MAPPING": 1}
    assert acc["dispositions"]["IGNORED_BY_POLICY"] == {"HEARTBEAT_THROTTLED": 1}
    assert acc["received"] == 3 and acc["gap"] == 0
    ia.close()


def test_gap_and_undeclared_reason_are_detected() -> None:
    vr = VehicleResponseAgent(bus=_bus())
    vr.record_input("x")
    with pytest.raises(AccountingGapError):
        vr.assert_accounting()
    vr.record_outcome("NO_FINDING", reason="MADE_UP_REASON")
    with pytest.raises(AccountingGapError):
        vr.assert_accounting()


def test_deferred_disposition_has_no_runtime_path() -> None:
    """DEFERRED is declared for completeness; no agent defers today (documented in EVENT_ACCOUNTING.md)."""
    src = "\n".join(p.read_text(encoding="utf-8") for p in (REPO / "main/backend/pulse").rglob("*.py"))
    assert "EventDisposition.DEFERRED" not in src.replace("DEFERRED = \"DEFERRED\"", "")


def test_api_store_and_runtime_accounting_agree(runtime: Any, monkeypatch: pytest.MonkeyPatch) -> None:  # noqa: F811
    import pulse.api.router as router_module
    monkeypatch.setattr(router_module, "get_state_store", lambda: runtime.store)
    for i in range(1, 4):
        _dispatch(runtime, _lap(i))
    _dispatch(runtime, create_envelope("acc-vsc", "VSC_DEPLOYED", 400_000, driver_number=16))
    run_id = runtime.store.current_run_id
    api = runtime.client.get(f"/api/runs/{run_id}/accounting").json()
    store = runtime.store.get_accounting()
    metrics = runtime.client.get("/api/agents/metrics").json()
    assert api == json.loads(json.dumps(store))
    for aid, agent in runtime.store.agents.items():
        acc = agent.get_accounting()
        assert acc["gap"] == 0, acc
        assert api["agents"][aid]["dispositions"] == acc["dispositions"] == metrics[aid]["dispositions"]
        assert metrics[aid]["accounting_gap"] == 0
    assert runtime.client.get("/api/runs/not-a-run/accounting").status_code == 404


@pytest.mark.parametrize("session_id", ["f1-2023-las-vegas", "f1-2026-monaco-sim"])
def test_full_replay_has_zero_accounting_gaps(session_id: str, tmp_path: Path) -> None:
    out = tmp_path / "replay.json"
    env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    subprocess.run([sys.executable, str(REPO / "main/scripts/golden_replay.py"), session_id, str(out)],
                   check=True, cwd=REPO, env=env, capture_output=True, timeout=1500)
    data = json.loads(out.read_text(encoding="utf-8"))
    assert len(data["agents"]) == 6
    for aid, agent in data["agents"].items():
        acc = agent["accounting"]
        assert acc["gap"] == 0 and acc["unpaired_outcomes"] == 0, (aid, acc)
        assert acc["received"] == sum(sum(r.values()) for r in acc["dispositions"].values())
        assert not any(r.startswith("UNDECLARED:") for d in acc["dispositions"].values() for r in d), acc
