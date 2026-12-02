"""Phase 3 (K5): the agents use the normaliser's event-time race-state stamp, not arrival order."""
from __future__ import annotations

from pulse.analytics.pace_tyre_model import PaceTyreModel

LAP = {"lap": 12, "lap_time_seconds": 101.2, "position": 4, "interval": 2.0, "compound": "M", "tyre_age": 8}


def test_stamp_overrides_arrival_order_state() -> None:
    m = PaceTyreModel()
    # race control for the VSC has not arrived yet (other topic), but the lap was stamped VSC at its event time
    assert m.observe_lap("s", 4, dict(LAP), race_state="VSC").neutralised is True
    # the agent still believes "SC" (the green arrived late), but the lap happened under green
    m.set_neutralisation("s", "SC")
    assert m.observe_lap("s", 4, {**LAP, "lap": 13}, race_state="GREEN").neutralised is False


def test_without_a_stamp_the_tracked_state_is_used() -> None:
    m = PaceTyreModel()
    m.set_neutralisation("s", "VSC")
    assert m.observe_lap("s", 4, dict(LAP)).neutralised is True
    assert m.observe_lap("s", 4, {**LAP, "lap": 13}, race_state="UNKNOWN").neutralised is True
