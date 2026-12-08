"""Phase 2 (CH-10): one pace/tyre model, and corroboration counted by model lineage."""
from __future__ import annotations

from datetime import UTC, datetime
from unittest.mock import AsyncMock

import pytest

from pulse.agents.fusion import ConsequenceFusionEngine
from pulse.agents.tyre_strategy import TyreStrategyAgent
from pulse.agents.vehicle_response import VehicleResponseAgent
from pulse.analytics.pace_tyre_model import LINEAGE, PaceTyreModel
from pulse.contracts import Finding, FindingStatus, Interpretation, Subject
from tests.test_integrity import make_test_envelope


def _lap(dn: int, lap: int, sec: float):
    return make_test_envelope(
        f"lap-{dn}-{lap}", "LAP_COMPLETED",
        {"lap": lap, "last_lap_seconds": sec, "position": 1, "compound": "M", "stint": 1, "tyre_age": lap},
        driver_number=dn, elapsed_ms=lap * 90_000,
    )


@pytest.mark.asyncio
async def test_both_agents_share_one_model_and_each_lap_is_observed_once() -> None:
    model = PaceTyreModel()
    vr, ty = VehicleResponseAgent(model=model), TyreStrategyAgent(model=model)
    for lap in range(2, 8):
        env = _lap(1, lap, 90.0 + 0.05 * lap)
        await vr.on_event("t", "k", env)
        await ty.on_event("t", "k", env)
    assert vr.pace_estimator is ty.pace_tracker is model.pace
    assert model.pace.get_clean_air_summary(make_test_envelope("x", "X", {}).session.session_id, 1)["CLEAN_AIR_CONFIRMED"] == 6


@pytest.mark.asyncio
async def test_missing_lap_number_is_not_replaced_by_a_default_lap() -> None:
    """P-5: the agents used to assume lap 2 (vehicle response) or lap 1 (tyre strategy)."""
    model = PaceTyreModel()
    vr, ty = VehicleResponseAgent(bus=AsyncMock(), model=model), TyreStrategyAgent(model=model)
    env = make_test_envelope("nolap", "LAP_COMPLETED", {"last_lap_seconds": 90.0, "position": 1}, driver_number=1)
    await vr.on_event("t", "k", env)
    await ty.on_event("t", "k", env)
    assert model._laps == {}  # nothing learned from an unplaceable lap
    finding = vr.bus.publish.call_args[0][2]
    assert finding.result["lap_number"] is None
    assert ty.insufficient_data_outcomes == 1


@pytest.mark.asyncio
async def test_pit_exit_and_tyre_fitted_for_one_stop_open_one_stint() -> None:
    model = PaceTyreModel()
    ty = TyreStrategyAgent(model=model)
    sid = make_test_envelope("x", "X", {}).session.session_id
    await ty.on_event("t", "k", make_test_envelope("pe", "PIT_ENTRY", {"lap": 33}, driver_number=1))
    await ty.on_event("t", "k", make_test_envelope("px", "PIT_EXIT", {"lap": 34}, driver_number=1))
    await ty.on_event("t", "k", make_test_envelope("tf", "TYRE_FITTED", {"lap": 33, "compound": "SOFT"}, driver_number=1))
    stint = model.deg.get_active_stint(sid, 1)
    assert stint["stint_id"] == 1 and stint["compound"] == "S"
    assert (sid, 1, 33) in model._pit_in and (sid, 1, 34) in model._pit_out and (sid, 1, 33) not in model._pit_out


def _f(fid: str, agent: str, ftype: str, lineage: str | None, **res) -> Finding:
    return Finding(
        finding_id=fid, agent_id=agent, finding_type=ftype, session_id="s", run_id="r",
        subject=Subject(driver_number=7), as_of_event_time=datetime.now(UTC),
        interpretation=Interpretation.DERIVED, assessment_status=FindingStatus.CONFIRMED,
        result={"driver_number": 7, **({"model_lineage": lineage} if lineage else {}), **res},
    )


@pytest.mark.asyncio
async def test_same_lineage_findings_do_not_corroborate_each_other() -> None:
    pace = dict(baseline_status="STINT_ROLLING_CALIBRATED", clean_air=True, baseline_sample_count=5, pace_delta_sec=0.1)
    fusion = ConsequenceFusionEngine(bus=AsyncMock())
    await fusion.on_finding("t", "s:7", _f("p", "agent-03-vehicle-response", "PACE_DEVIATION", LINEAGE, **pace))
    pit = _f("w", "agent-04-tyre-strategy", "PIT_WINDOW_OPPORTUNITY", LINEAGE)
    fusion._buf("s", 7).append(pit)
    assert fusion._has_positive_corroboration("s", 7, pit) == (False, False)

    # A pace finding from a different lineage is independent evidence.
    other = ConsequenceFusionEngine(bus=AsyncMock())
    await other.on_finding("t", "s:7", _f("p2", "agent-03-vehicle-response", "PACE_DEVIATION", "another-model", **pace))
    other._buf("s", 7).append(pit)
    assert other._has_positive_corroboration("s", 7, pit) == (False, True)


def test_runtime_uses_the_evaluated_conformal_interval() -> None:
    """CH-17: the agents' model uses the interval method the evaluation measured, not a fixed 2.6 sigma."""
    from pulse.analytics.pace_and_tyre import conformal_half_width

    assert PaceTyreModel().pace.conformal_intervals is True
    errs = [0.1 * i for i in range(1, 13)]  # 12 driver-stint errors: their 95% quantile wins
    assert conformal_half_width(0.5, 5, errs, []) == pytest.approx(1.145, abs=1e-3)


def test_runtime_interval_coverage_on_real_races_is_near_nominal() -> None:
    import importlib.util
    from pathlib import Path

    root = Path(__file__).resolve().parents[3]
    spec = importlib.util.spec_from_file_location("cov", root / "main/scripts/measure_interval_coverage.py")
    cov = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cov)
    n = inside = 0
    for race in ("f1-2023-austria", "f1-2024-united-states"):
        path = root / "captures" / race / "envelopes.jsonl"
        assert path.exists(), "capture not built: run python main/scripts/build_captures.py"
        m = cov.measure(path)
        n, inside = n + m["laps"], inside + m["coverage"] * m["laps"]
    assert n > 1000
    assert inside / n >= 0.93  # measured 0.936 on these two; the fixed 2.6-sigma width gave 0.908
