"""Phase 2 (CH-08, CH-09): exposure for every running driver; pit loss from history and from this race."""
from __future__ import annotations

from unittest.mock import AsyncMock

import pytest

from pulse.agents.tyre_strategy import TyreStrategyAgent
from pulse.analytics.pace_tyre_model import PaceTyreModel
from pulse.circuits.pit_loss import pit_loss_prior
from tests.test_integrity import make_test_envelope


def _lap(dn: int, lap: int, sec: float, pos: int) -> object:
    return make_test_envelope(
        f"lap-{dn}-{lap}", "LAP_COMPLETED",
        {"lap": lap, "last_lap_seconds": sec, "position": pos, "gap_to_leader": (pos - 1) * 2.5,
         "interval": 2.5 if pos > 1 else 0.0, "compound": "M", "stint": 1 if not (dn == 7 and lap >= 5) else 2,
         "tyre_age": lap + dn, "total_laps": 50},
        driver_number=dn, elapsed_ms=lap * 90_000 + dn * 100,
    )


async def _race(agent: TyreStrategyAgent) -> None:
    for lap in range(1, 7):
        for dn in range(1, 8):
            if dn == 7 and lap == 4:
                await agent.on_event("t", "k", make_test_envelope("pe7", "PIT_ENTRY", {"lap": 4}, driver_number=7))
            if dn == 7 and lap == 5:
                await agent.on_event("t", "k", make_test_envelope("px7", "PIT_EXIT", {"lap": 5}, driver_number=7))
                await agent.on_event("t", "k", make_test_envelope("tf7", "TYRE_FITTED", {"lap": 4, "compound": "HARD"}, driver_number=7))
            sec = {4: 100.0, 5: 102.0}.get(lap, 90.0) if dn == 7 else 90.0
            await agent.on_event("t", "k", _lap(dn, lap, sec, dn))
    await agent.on_event("t", "k", make_test_envelope("ret8", "DRIVER_RETIRED", {}, driver_number=8))


@pytest.mark.asyncio
async def test_vsc_evaluates_every_running_driver_with_in_race_pit_loss() -> None:
    agent = TyreStrategyAgent(bus=AsyncMock(), model=PaceTyreModel())
    await _race(agent)
    await agent.on_event("t", "k", make_test_envelope("vsc", "VSC_DEPLOYED", {"affected_drivers": [3]}, elapsed_ms=600_000))
    findings = {c.args[2].subject.driver_number: c.args[2].result for c in agent.bus.publish.call_args_list
                if c.args[2].finding_type == "PIT_WINDOW_OPPORTUNITY"}
    assert set(findings) == set(range(1, 8))  # every running car; retired #8 and race control's list do not decide it
    r1, r6, r7 = findings[1], findings[6], findings[7]
    # in-race calibration fired from PIT_ENTRY/PIT_EXIT: (100 + 102) - (90 + 90) = 22 s
    assert r1["pit_loss_source"] == "EMPIRICAL_PIT_CALIBRATED" and r1["green_pit_loss_sec"] == 22.0
    assert findings[3]["listed_by_race_control"] is True and r1["listed_by_race_control"] is False
    # different drivers, different explainable exposure
    assert (r1["current_position"], r1["gap_behind_sec"]) == (1, 2.5)
    assert r1["reentry_window"] != r6["reentry_window"]
    assert r7["stint_plan"]["compounds_used"] == ["H", "M"] and r7["stint_plan"]["mandatory_stop_pending"] is False
    assert r1["stint_plan"]["mandatory_stop_pending"] is True and r1["stint_plan"]["laps_remaining"] == 44
    assert "pit loss 22.0s green" in r1["explanation"]


def test_circuit_prior_excludes_the_replayed_season() -> None:
    p23 = pit_loss_prior("red_bull_ring", 2023)
    p24 = pit_loss_prior("red_bull_ring", 2024)
    assert p23 is not None and 2023 not in p23.seasons
    assert p24 is not None and 2024 not in p24.seasons and 2023 in p24.seasons
    assert 17.0 < p23.green_sec < 26.0
    assert pit_loss_prior("nowhere", 2023) is None
