"""Temporal and finite-sample checks for the live rolling prediction interval."""
import pytest

from pulse.analytics.pace_and_tyre import RollingCleanAirPaceEstimator


def train(estimator, driver, lap, seconds):
    prediction = estimator.predict_baseline("s", driver, lap, "M", 1, 5)
    estimator.observe_lap("s", driver, lap, seconds, stint_id=1, compound="M",
                          clean_air=True, prior_prediction=prediction)
    return prediction


def test_same_and_future_lap_errors_cannot_change_radius():
    est = RollingCleanAirPaceEstimator(enable_track_evo=False, enable_fuel_comp=False)
    for driver in (1, 2):
        for lap in range(2, 17):
            train(est, driver, lap, 90.0)
    before = est.predict_baseline("s", 1, 20, "M", 1, 5)
    assert before.interval_status == "CALIBRATED"
    for lap in (20, 21):
        train(est, 2, lap, 190.0)
    after = est.predict_baseline("s", 1, 20, "M", 1, 5)
    assert (after.baseline_sec, after.ci95_high_sec, after.calibration_samples) == (
        before.baseline_sec, before.ci95_high_sec, before.calibration_samples)
    # Exactly 28 prior scores on lap 22. ceil(.95 * 29) = 28, so the
    # largest score determines the radius. Large misses must not be trimmed.
    later = est.predict_baseline("s", 1, 22, "M", 1, 5)
    assert later.calibration_samples == 28
    assert later.ci95_high_sec - later.baseline_sec == pytest.approx(100)
    est.reset("s")
    assert est.predict_baseline("s", 1, 23, "M", 1, 5).interval_status == "UNCALIBRATED"


def test_finite_sample_rank_and_sparse_fallback():
    est = RollingCleanAirPaceEstimator(enable_track_evo=False, enable_fuel_comp=False,
                                       calibration_window=40, calibration_minimum=19)
    for lap in range(2, 23):
        before = train(est, 1, lap, 90+lap/100)
        assert before.interval_status == "UNCALIBRATED"
    p = est.predict_baseline("s", 1, 23, "M", 1, 30)
    assert p.calibration_group == "M"
    assert p.calibration_samples == 19
    assert p.interval_status == "CALIBRATED"
    half = (p.ci95_high_sec - p.ci95_low_sec) / 2.0
    assert p.uncertainty_sec == round(half / 1.96, 3)


def test_calibrated_uncertainty_sec_and_evo_causality_and_multi_session_lru():
    from pulse.analytics.pace_and_tyre import MAX_SESSIONS, FuelCompensatedDegradationModel, PitWindowStrategySimulator

    # Causality with enable_track_evo=True + large lap jump + enable_compound_effects=False
    est = RollingCleanAirPaceEstimator(enable_track_evo=True, enable_compound_effects=False)
    for drv in range(1, 7):
        for lap in range(2, 12):
            p = est.predict_baseline("s", drv, lap, "M", 1, lap)
            est.observe_lap("s", drv, lap, 90.0 + drv * 0.01, stint_id=1, compound="M", clean_air=True, prior_prediction=p)
    before = est.predict_baseline("s", 1, 12, "M", 1, 12)
    assert before.interval_status == "CALIBRATED"
    for drv in range(2, 7):
        p_fut = est.predict_baseline("s", drv, 12, "S", 1, 12)
        est.observe_lap("s", drv, 12, 95.0, stint_id=1, compound="S", clean_air=True, prior_prediction=p_fut)
    after = est.predict_baseline("s", 1, 12, "M", 1, 12)
    assert (after.baseline_sec, after.ci95_low_sec, after.ci95_high_sec, after.uncertainty_sec) == (
        before.baseline_sec, before.ci95_low_sec, before.ci95_high_sec, before.uncertainty_sec
    )
    # Large corrupt lap jump must stay bounded in _track_evo_index.
    est.observe_lap("s", 1, 5000, 90.0, stint_id=1, compound="M", clean_air=True, prior_prediction=None)
    assert len(est._track_evo_index["s"]) <= 300

    # Multi-session LRU bound across all 3 estimator classes.
    deg = FuelCompensatedDegradationModel()
    pit = PitWindowStrategySimulator()
    for i in range(MAX_SESSIONS + 10):
        sid = f"sess-{i}"
        p = est.predict_baseline(sid, 1, 2, "M", 1, 2)
        est.observe_lap(sid, 1, 2, 90.0, stint_id=1, compound="M", clean_air=True, prior_prediction=p)
        deg.observe_lap(sid, 1, 2, 90.0, compound="M", tyre_age=2, stint_id=1)
        pit.update_driver_state(sid, 1, position=1, gap_to_leader_sec=0.0, interval_sec=0.0)
    assert len(est._sessions) <= MAX_SESSIONS and len(deg._stints) <= MAX_SESSIONS and len(pit._field_state) <= MAX_SESSIONS


@pytest.mark.asyncio
async def test_vehicle_response_p1_parity_and_calibrated_emission_transition(monkeypatch):
    from datetime import UTC, datetime

    from pulse.agents.vehicle_response import VehicleResponseAgent
    from pulse.contracts import (
        Completeness,
        EventEnvelope,
        EventTime,
        Interpretation,
        Quality,
        RunContext,
        RunMode,
        SessionRef,
        SourceRef,
        Subject,
    )
    from pulse.state.store import StateStore
    from pulse.stream.bus import PulseEventBus
    from test_runtime_agent_dispatch import OfflineBroker

    store = StateStore()
    monkeypatch.setattr("pulse.state.store.get_state_store", lambda: store)
    vr = VehicleResponseAgent(bus=PulseEventBus(broker=OfflineBroker()))

    def _lap_evt(lap: int, pos: int, interval: float | None, sec: float = 90.0) -> EventEnvelope:
        return EventEnvelope(
            event_id=f"e-{lap}-{pos}",
            event_type="LAP_COMPLETED",
            source=SourceRef(provider="openf1", adapter="test", source_record_id=f"s-{lap}", capture_id="c1"),
            run=RunContext(run_id="r1", session_instance_id="s-p1", mode=RunMode.SIMULATED),
            session=SessionRef(season=2024, meeting_id="m", session_id="s-p1", session_type="RACE"),
            time=EventTime(event_time_utc=datetime(2024, 7, 7, 14, lap % 60, 0, tzinfo=UTC)),
            subject=Subject(driver_number=44),
            payload={"lap_number": lap, "lap_time_seconds": sec, "position": pos, "interval": interval, "compound": "M", "tyre_age": lap, "stint_id": 1},
            quality=Quality(interpretation=Interpretation.OBSERVED, completeness=Completeness.COMPLETE),
        )

    # Laps 2..4 in P2 with tight interval (0.8s), then P1 with interval=None; 19 scored clean laps are needed to calibrate.
    for lap in range(2, 30):
        pos = 2 if lap <= 4 else 1
        iv = 0.8 if lap <= 4 else None
        await vr.on_event("t", "k", _lap_evt(lap, pos, iv, sec=90.0 + (lap % 3) * 0.1))

    # P1 must NOT remain poisoned by stale driver_intervals=0.8, and CALIBRATED transition must emit immediately.
    assert all(dn != 44 for (_, dn) in vr.model._intervals)  # shared PaceTyreModel holds intervals now
    calibrated_findings = [f for f in store.findings if (f.result or {}).get("interval_status") == "CALIBRATED"]
    assert calibrated_findings, "VehicleResponseAgent must emit when interval_status becomes CALIBRATED"
    latest_u = calibrated_findings[-1].uncertainty
    half = (latest_u["ci95_high_sec"] - latest_u["ci95_low_sec"]) / 2.0
    assert latest_u["uncertainty_sec"] == round(half / 1.96, 3)

    # Also test analyst get_uncertainty_details returns UNCALIBRATED_INTERVAL warning when uncalibrated vs empty warnings when calibrated
    from types import SimpleNamespace
    from pulse.analyst.domain.subject import SubjectRef
    from pulse.analyst.snapshot import build_snapshot
    from pulse.analyst.tools.integrity import _get_uncertainty_details, FindingRefInput

    class _MinAccess:
        def __init__(self, f_list):
            self._f = f_list
        def session_id(self): return "s-p1"
        def run_id(self): return "r1"
        def session(self): return {"total_laps": 50, "current_lap": 25}
        def drivers(self): return [{"number": 44, "name": "Hamilton"}]
        def findings(self): return [f.model_dump(mode="json") for f in self._f]
        def assessments(self): return []
        def assessment_history(self): return []
        def verdicts(self): return []
        def verdict_as_of(self, instance_id, knowledge_time): return None
        def integrity_summary(self): return {}
        def verify_chains(self): return {}
        def sequence(self): return 0
        def session_metadata(self): return None
        def timeline(self): return []
        def notices(self): return []
        def sia_summary(self): return {}
        def sia_verdicts(self): return []
        def sia_events(self): return []
        def checkpoints(self): return []

    snap_uncal = build_snapshot(_MinAccess(store.findings[:1]))
    res_uncal = _get_uncertainty_details(snap_uncal, FindingRefInput(driver=44))
    assert "UNCALIBRATED_INTERVAL" in res_uncal.warnings
    snap_cal = build_snapshot(_MinAccess(store.findings))
    res_cal = _get_uncertainty_details(snap_cal, FindingRefInput(driver=44))
    assert res_cal.warnings == [] and res_cal.data["items"][0]["uncertainty_sec"] == latest_u["uncertainty_sec"]

