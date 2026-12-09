"""Phase 2: scope-indexed alert store, lifecycle, session close and lookup cost."""
from __future__ import annotations

import time

from pulse.agents.fusion import ConsequenceFusionEngine
from pulse.agents.fusion_state import AlertIndex, Dependency, canonical_scope
from pulse.contracts import Finding, FindingStatus, Interpretation, Subject
from pulse.state.store import StateStore
from pulse.stream.bus import PulseEventBus

from test_runtime_agent_dispatch import OfflineBroker


def _scope(s: str, d: int | None, lap: int | None = None) -> dict:
    out = {"session_id": s}
    if d is not None:
        out["driver_id"] = str(d)
    if lap is not None:
        out["lap_number"] = str(lap)
    return out


def test_keys_never_collapse_scope_and_revisions_supersede_only_same_key() -> None:
    idx = AlertIndex()
    for s in ("s1", "s2"):
        for d in (1, 2):
            for c in ("lap_time", "driver_position"):
                for lap in (1, 2, 3):
                    assert idx.upsert(s, c, _scope(s, d, lap), 1, {"verdict": "HEALTHY"})
    assert len(idx) == 2 * 2 * 2 * 3
    assert not idx.upsert("s1", "lap_time", _scope("s1", 1, 1), 1, {"verdict": "DEGRADED"})  # equal revision
    assert idx.upsert("s1", "lap_time", _scope("s1", 1, 1), 2, {"verdict": "DEGRADED"})
    e = idx.get("s1", "lap_time", _scope("s1", 1, 1))
    assert e.latest["verdict"] == "DEGRADED" and e.revision_count == 2 and len(e.history) == 1
    assert idx.get("s1", "lap_time", _scope("s1", 1, 2)).latest["verdict"] == "HEALTHY"
    assert canonical_scope({"b": 1, "a": None, "c": "x"}) == (("b", "1"), ("c", "x"))


def test_history_is_bounded() -> None:
    idx = AlertIndex(k_history=8)
    for r in range(1, 50):
        idx.upsert("s", "lap_time", _scope("s", 1, 1), r, {"verdict": "HEALTHY"})
    e = idx.get("s", "lap_time", _scope("s", 1, 1))
    assert len(e.history) == 8 and e.revision_count == 49 and e.latest["revision"] == 49


def test_healthy_sibling_never_masks_degraded() -> None:
    idx = AlertIndex()
    idx.upsert("s", "lap_time", _scope("s", 7, 5), 1, {"verdict": "DEGRADED"})
    idx.upsert("s", "lap_time", _scope("s", 7, 6), 3, {"verdict": "HEALTHY"})
    idx.upsert("s", "driver_position", _scope("s", 7, 5), 4, {"verdict": "HEALTHY"})
    dep = Dependency("s", "7", frozenset({"lap_time", "driver_position"}), frozenset({"5", "6"}))
    verdicts = sorted(e.latest["verdict"] for e in idx.applicable(dep))
    assert verdicts == ["DEGRADED", "HEALTHY", "HEALTHY"]


def test_scope_coverage_excludes_other_drivers_laps_and_contracts() -> None:
    idx = AlertIndex()
    idx.upsert("s", "lap_time", _scope("s", 7, 5), 1, {"verdict": "DEGRADED"})
    idx.upsert("s", "lap_time", _scope("s", 8, 6), 1, {"verdict": "DEGRADED"})
    idx.upsert("s", "weather_observation", _scope("s", None), 1, {"verdict": "DEGRADED"})
    idx.upsert("other", "lap_time", _scope("other", 8, 6), 1, {"verdict": "DEGRADED"})
    dep = Dependency("s", "8", frozenset({"lap_time"}), frozenset({"6"}))
    assert [e.scope for e in idx.applicable(dep)] == [_scope("s", 8, 6)]
    weather_dep = Dependency("s", "8", frozenset({"weather_observation"}))
    assert [e.contract_id for e in idx.applicable(weather_dep)] == ["weather_observation"]


def test_active_alerts_never_evicted_and_closed_beyond_retention_are() -> None:
    idx = AlertIndex(n_closed_sessions=2)
    for s in ("a", "b", "c", "live"):
        idx.upsert(s, "lap_time", _scope(s, 1, 1), 1, {"verdict": "HEALTHY"})
    for s in ("a", "b", "c"):
        idx.close_session(s)
    assert idx.get("a", "lap_time", _scope("a", 1, 1)) is None  # oldest closed evicted
    assert idx.get("b", "lap_time", _scope("b", 1, 1)).state == "CLOSED"
    assert idx.get("live", "lap_time", _scope("live", 1, 1)).state == "ACTIVE"
    assert idx.stats() == {"alerts": 3, "active": 1, "closed": 2, "closed_sessions_retained": 2}


def _integrity_finding(fid: str, session: str, scope: dict, version: int, state: str, trigger_driver: int) -> Finding:
    return Finding(
        finding_id=fid, finding_version=version, agent_id="agent-06-integrity", finding_type="INTEGRITY_ASSESSMENT",
        session_id=session, run_id="r", subject=Subject(driver_number=trigger_driver), trigger_event_id="e",
        as_of_event_time="2026-05-24T14:00:00Z", model_version="1", interpretation=Interpretation.DERIVED,
        assessment_status=FindingStatus.PROVISIONAL,
        result={"integrity_state": state, "contract_id": "lap_time", "scope": scope, "decision_instance_id": "x"},
        evidence_refs=["e"],
    )


async def test_decision_scope_not_trigger_subject_identifies_driver() -> None:
    fu = ConsequenceFusionEngine(bus=PulseEventBus(broker=OfflineBroker()))
    # Driver 16's event triggers a tick that revises driver 7's decision.
    await fu.on_finding("t", "k", _integrity_finding("i1", "s", _scope("s", 7, 3), 1, "DEGRADED", trigger_driver=16))
    assert fu._integrity_alerts_for("s", 16) == []
    assert [a["verdict"] for a in fu._integrity_alerts_for("s", 7)] == ["DEGRADED"]


async def test_close_session_releases_memory_and_store_keeps_full_history() -> None:
    store = StateStore()
    fu = ConsequenceFusionEngine(bus=PulseEventBus(broker=OfflineBroker()))
    from pulse.agents import fusion as fusion_module
    import pulse.state.store as store_module
    orig = store_module.get_state_store
    store_module.get_state_store = lambda: store
    try:
        for v in range(1, 21):
            f = Finding(
                finding_id=f"p{v}", agent_id="agent-03-vehicle-response", finding_type="PACE_DEVIATION",
                session_id="s", run_id="r", subject=Subject(driver_number=4), trigger_event_id=f"e{v}",
                as_of_event_time="2026-05-24T14:00:00Z", model_version="1", interpretation=Interpretation.DERIVED,
                assessment_status=FindingStatus.PROVISIONAL,
                result={"pace_delta_sec": 0.1 * v, "lap_number": v, "baseline_status": "STINT_ROLLING_CALIBRATED"},
                evidence_refs=[f"e{v}"],
            )
            await fu.on_finding("t", "k", f)
            await fu.on_finding("t", "k", _integrity_finding(f"i{v}", "s", _scope("s", 4, v), 1, "HEALTHY", 4))
    finally:
        store_module.get_state_store = orig
    assert fusion_module is not None
    assert len([a for a in fu.assessment_history if a.session_id == "s"]) == 20
    out = fu.close_session("s")
    assert out["versions_trimmed"] == 12 and out["buffered_findings_released"] > 0
    assert len([a for a in fu.assessment_history if a.session_id == "s"]) == fu.K_VERSIONS
    assert fu.closed_heads[("s", 4)]["version_count"] == 20 and len(fu.closed_heads[("s", 4)]["head_hash"]) == 64
    assert not [k for k in fu._correlation_buffer if k[0] == "s"]
    assert fu._integrity_alerts.stats()["closed"] == 20
    assert len(store.assessment_history) == 20  # authoritative per-session history is complete


def test_lookup_cost_is_sublinear_in_total_alerts() -> None:
    timings = {}
    for n in (1_000, 10_000, 100_000):
        idx = AlertIndex()
        drivers = 20
        for i in range(n):
            d = i % drivers
            idx.upsert("s", "lap_time", _scope("s", d, i // drivers), 1, {"verdict": "HEALTHY"})
        probe_idx = AlertIndex()
        for i in range(200):  # same per-driver load across sizes would be constant; here per-driver grows n/20
            probe_idx.upsert("s", "lap_time", _scope("s", 0, i), 1, {"verdict": "HEALTHY"})
        dep = Dependency("s", "999", frozenset({"lap_time"}))  # driver with no alerts: must not scan others
        t0 = time.perf_counter()
        for _ in range(2_000):
            idx.applicable(dep)
        timings[n] = time.perf_counter() - t0
    # A driver with no alerts costs the same regardless of how many alerts other drivers hold.
    assert timings[100_000] < timings[1_000] * 10, timings


def test_lap_scoped_lookup_independent_of_driver_history() -> None:
    timings = {}
    for laps in (100, 10_000):
        idx = AlertIndex()
        for lap in range(laps):
            idx.upsert("s", "lap_time", _scope("s", 1, lap), 1, {"verdict": "HEALTHY"})
        dep = Dependency("s", "1", frozenset({"lap_time"}), frozenset({"5", "6"}))
        assert len(idx.applicable(dep)) == 2
        t0 = time.perf_counter()
        for _ in range(2_000):
            idx.applicable(dep)
        timings[laps] = time.perf_counter() - t0
    assert timings[10_000] < timings[100] * 5, timings


def test_undeclared_contract_alert_fails_closed_for_contract_dependent_assessments() -> None:
    idx = AlertIndex()
    idx.upsert("s", "undeclared:x", _scope("s", 7), 1, {"verdict": "DEGRADED"})
    assert len(idx.applicable(Dependency("s", "7", frozenset({"lap_time"})))) == 1
    assert idx.applicable(Dependency("s", "7", frozenset())) == []  # no-contract dependency stays unaffected
    assert idx.applicable(Dependency("s", "8", frozenset({"lap_time"}))) == []  # other driver
