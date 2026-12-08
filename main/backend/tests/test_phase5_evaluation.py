"""Hand-checked labels for the evaluation scripts, with no external captures or API calls."""
import random

import pytest

from scripts import eval_consequences as ev
from scripts import sia_fault_injection as sia


def event(kind, ms, driver=None, **payload):
    return {"event_type": kind, "time": {"session_elapsed_ms": ms},
            "subject": {"driver_number": driver}, "payload": payload}


def test_mode_transition_never_counts_one_stop_twice():
    rows = [event("VSC_DEPLOYED", 0), event("SAFETY_CAR_DEPLOYED", 10),
            event("PIT_ENTRY", 10, 4), event("TRACK_STATUS_GREEN", 20), event("PIT_ENTRY", 20, 9)]
    assert [w["pitted"] for w in ev.windows_of(rows)] == [[], [4]]


def test_empty_pit_feed_does_not_create_negative_labels():
    assert ev.windows_of([event("RED_FLAG", 1), event("TRACK_STATUS_GREEN", 10)])[0]["pitted"] is None


def test_stop_saving_uses_field_controls_and_excludes_other_pitters():
    rows = [event("PIT_ENTRY", 10, 1, lap=4), event("PIT_EXIT", 20, 5, lap=5)]
    for d, sec in enumerate([96, 89, 90, 91, 110], start=1):
        rows += [event("LAP_COMPLETED", 20, d, lap=lap, lap_time_seconds=sec) for lap in (4, 5)]
    assert ev.actual_stop_saving(rows, 1, 0, 20, 20) == 8
    assert ev.actual_stop_saving(rows[:-4], 1, 0, 20, 20) is None


def test_coverage_uses_net_bounds_and_excludes_unobserved_stops():
    rows = [{"low": 8, "high": 10, "actual_saving_sec": x} for x in (8, 7, None)]
    assert ev.interval_metrics(rows) == {"n_stops_measured": 2, "coverage": 0.5, "median_width_sec": 2}


def test_unscored_probabilities_cannot_make_brier_look_perfect():
    rows = [{"pitted": True, "pred_pit": True, "p_favourable": None, "age_rule_pit": False}]
    assert ev.metrics(rows)["system"]["brier"] is None
    assert ev.metrics(rows)["baseline_tyre_age_rule"]["brier"] == 1


def test_cache_miss_is_excluded_from_llm_comparison():
    assert not ev.verified_variant("llm+skeptic", {"proposal_source": "LLM", "review_source": "DETERMINISTIC:REPLAY_MISS"})
    assert not ev.verified_variant("llm_no_skeptic", {"proposal_source": "DETERMINISTIC_FALLBACK:REPLAY_MISS"})
    assert ev.verified_variant("llm+skeptic", {"proposal_source": "LLM", "review_source": "DETERMINISTIC+LLM"})


def test_gap_evidence_reports_sequence_numbers_actually_omitted():
    events = sia.race(1, 3, "DROPPED_EVENTS", {(1, 2)}, random.Random(1))
    gaps = [e for e in events if e.event_type == "MISSING_DATA"]
    assert len(gaps) == 1
    assert gaps[0].payload["lost_seq"] == [2, 3, 4]


@pytest.mark.asyncio
async def test_stale_session_cannot_claim_recovery_without_a_detection():
    result = await sia.run_one("STALE_FEED", 1, 5, 0.1, 7)
    assert result["faulty_units"] == 1
    assert result["recovered"] == (result["detected"] and result["healthy_after_outage"])
    assert "precision" in result


@pytest.mark.asyncio
async def test_zero_rate_does_not_inject_a_fault():
    result = await sia.run_one("UNIT_ERROR", 1, 3, 0, 7)
    assert result["faulty_units"] == 0
    assert result["recall"] is None



def test_pit_findings_exclude_driverless_and_unrelated_triggers():
    from types import SimpleNamespace
    def finding(driver, trigger):
        return SimpleNamespace(subject=SimpleNamespace(driver_number=driver), finding_type="PIT_WINDOW_OPPORTUNITY", trigger_event_id=trigger)
    rows = [finding(None, "event"), finding(4, "event"), finding(9, "other")]
    assert list(ev.pit_findings_for_event(rows, "event")) == [4]
