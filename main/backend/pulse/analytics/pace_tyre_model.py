"""One pace + tyre model shared by the vehicle-response and tyre-strategy agents (CH-10).

Both agents used to run their own copy of the same estimators on the same laps, and fusion
then counted their agreement as two independent sources. Now each lap is observed once,
and findings derived from this model carry `model_lineage = LINEAGE` so fusion can tell
that they share an origin.

Pit-in and pit-out laps come from PIT_ENTRY / PIT_EXIT events (CH-09); lap payloads from
free sources do not carry usable pit flags.
"""
from __future__ import annotations

import statistics
from dataclasses import dataclass
from typing import Any

from pulse.analytics.pace_and_tyre import (
    BaselinePrediction,
    DegradationEstimate,
    FuelCompensatedDegradationModel,
    RollingCleanAirPaceEstimator,
    normalize_compound,
    resolve_clean_air_status,
)
from pulse.contracts import CleanAirStatus

LINEAGE = "calibre-pace-tyre-model-v1"


def parse_seconds(raw: Any) -> float | None:
    """Seconds from a number or a '+1.234' string; None for laps-behind or missing values."""
    if raw is None or isinstance(raw, bool):
        return None
    if isinstance(raw, (int, float)):
        return float(raw)
    s = str(raw).strip().upper()
    if not s or "LAP" in s or s in {"NONE", "NAN", "NULL", "--"}:
        return None
    try:
        return float(s.replace("+", "").replace("S", "").strip())
    except ValueError:
        return None


def parse_lap_seconds(payload: dict[str, Any]) -> float | None:
    for key in ("last_lap_seconds", "lap_time_sec", "lap_sec", "lap_time_seconds"):
        val = payload.get(key)
        if isinstance(val, (int, float)) and not isinstance(val, bool) and val > 0:
            return float(val)
    ms = payload.get("lap_time_ms")
    if isinstance(ms, (int, float)) and ms > 0:
        return float(ms) / 1000.0
    return None


def _int_or_none(raw: Any, minimum: int = 1) -> int | None:
    if isinstance(raw, (int, float)) and not isinstance(raw, bool) and int(raw) >= minimum:
        return int(raw)
    return None


NEUTRALISED_STATES = frozenset({"VSC", "VSC_ENDING", "SC", "SC_ENDING", "RED"})


@dataclass(frozen=True)
class LapUpdate:
    """Everything both agents need about one completed lap, computed once."""
    session_id: str
    driver_number: int
    lap_number: int | None
    lap_sec: float | None
    compound: str
    stint_id: int | None
    tyre_age: int | None
    position: int | None
    gap_to_leader_sec: float | None
    interval_sec: float | None
    is_pit_in: bool
    is_pit_out: bool
    neutralised: bool
    clean_air_status: CleanAirStatus
    clean_air: bool | None
    prediction: BaselinePrediction          # causal: made before this lap was observed
    degradation_before: DegradationEstimate  # causal: before this lap
    degradation_after: DegradationEstimate
    active_stint_after: dict[str, Any]
    total_laps: int | None

    @property
    def is_pit(self) -> bool:
        return self.is_pit_in or self.is_pit_out


class PaceTyreModel:
    lineage = LINEAGE

    def __init__(self) -> None:
        self.pace = RollingCleanAirPaceEstimator(conformal_intervals=True)  # CH-17
        self.deg = FuelCompensatedDegradationModel()
        self._laps: dict[tuple[str, int, int], LapUpdate] = {}
        self._intervals: dict[tuple[str, int], float] = {}
        self._pit_in: set[tuple[str, int, int]] = set()
        self._pit_out: set[tuple[str, int, int]] = set()
        self._last_exit_lap: dict[tuple[str, int], int] = {}
        self._neutralisation: dict[str, str | None] = {}
        self._total_laps: dict[str, int] = {}

    def reset(self) -> None:
        self.pace.reset()
        self.deg.reset()
        self._laps.clear()
        self._intervals.clear()
        self._pit_in.clear()
        self._pit_out.clear()
        self._last_exit_lap.clear()
        self._neutralisation.clear()
        self._total_laps.clear()

    # --- session state (idempotent: both agents may report the same event) ---
    def set_total_laps(self, session_id: str, total_laps: Any) -> None:
        tl = _int_or_none(total_laps, 15)
        if tl is not None:
            self._total_laps[session_id] = tl

    def total_laps(self, session_id: str) -> int | None:
        return self._total_laps.get(session_id)

    def set_neutralisation(self, session_id: str, mode: str | None) -> None:
        self._neutralisation[session_id] = mode

    def neutralisation(self, session_id: str) -> str | None:
        return self._neutralisation.get(session_id)

    def record_pit_entry(self, session_id: str, driver_number: int, lap: Any) -> None:
        lap_n = _int_or_none(lap)
        key = (session_id, driver_number, lap_n or 0)
        if key in self._pit_in:
            return
        self._pit_in.add(key)
        self.deg.record_pit_event(session_id, driver_number, is_exit=False, lap_number=lap_n)

    def record_pit_exit(self, session_id: str, driver_number: int, lap: Any, compound: Any, *, out_lap: bool = True) -> None:
        """A new stint starts. PIT_EXIT marks `lap` as the out-lap; TYRE_FITTED (same stop) only sets the compound.

        Free sources report one stop as PIT_EXIT (out-lap number) and TYRE_FITTED (in-lap number),
        so a second report within one lap of the last one is the same stop, not a new stint.
        """
        lap_n = _int_or_none(lap)
        if out_lap and lap_n is not None:
            self._pit_out.add((session_id, driver_number, lap_n))
        last = self._last_exit_lap.get((session_id, driver_number))
        if last is not None and lap_n is not None and abs(lap_n - last) <= 1:
            self.deg.set_active_compound(session_id, driver_number, compound)
            return
        self._last_exit_lap[(session_id, driver_number)] = lap_n if lap_n is not None else -10
        self.deg.record_pit_event(session_id, driver_number, is_exit=True, compound=normalize_compound(compound), lap_number=lap_n)

    def observe_interval(self, session_id: str, driver_number: int, payload: dict[str, Any]) -> None:
        interval = parse_seconds(payload.get("interval") if payload.get("interval") is not None else payload.get("interval_sec"))
        if interval is not None:
            self._intervals[(session_id, driver_number)] = interval

    def lap(self, session_id: str, driver_number: int, lap_number: int) -> LapUpdate | None:
        return self._laps.get((session_id, driver_number, lap_number))

    def field_reference(self, session_id: str, lap_number: int) -> float | None:
        """Median time on this lap of cars that neither pitted nor ran an out-lap (>= 5 cars)."""
        vals = [u.lap_sec for (s, _, ln), u in self._laps.items()
                if s == session_id and ln == lap_number and u.lap_sec and not u.is_pit]
        return statistics.median(vals) if len(vals) >= 5 else None

    # --- laps ---
    def observe_lap(self, session_id: str, driver_number: int, payload: dict[str, Any],
                    race_state: str | None = None) -> LapUpdate | None:
        """Observe a LAP_COMPLETED payload once; repeated calls return the same update.

        Without a lap number no lap is invented: the update has `lap_number=None`, uses the
        current prediction, and is not learned from (the lap cannot be placed in a stint).
        """
        lap_number = _int_or_none(payload.get("lap") or payload.get("lap_number"))
        key = (session_id, driver_number, lap_number or 0)
        if lap_number is not None and key in self._laps:
            return self._laps[key]

        self.set_total_laps(session_id, payload.get("total_laps"))
        total_laps = self.total_laps(session_id)
        lap_sec = parse_lap_seconds(payload)
        compound = normalize_compound(payload.get("compound") or payload.get("tyre_compound"))
        stint_id = _int_or_none(payload.get("stint") or payload.get("stint_id"))
        tyre_age = _int_or_none(payload.get("tyre_age"), 0)
        position = _int_or_none(payload.get("position"))
        gap_leader = parse_seconds(payload.get("gap_to_leader") if payload.get("gap_to_leader") is not None else payload.get("gap_sec"))
        interval = parse_seconds(payload.get("interval") if payload.get("interval") is not None else payload.get("interval_sec"))
        if position == 1:  # the leader has no car ahead; a remembered interval is stale
            self._intervals.pop((session_id, driver_number), None)
            interval = None
        elif interval is not None:
            self._intervals[(session_id, driver_number)] = interval
        elif "interval" in payload or "interval_sec" in payload:  # reported but unusable (e.g. "+1 LAP")
            self._intervals.pop((session_id, driver_number), None)
        else:
            interval = self._intervals.get((session_id, driver_number))

        is_pit_in = key in self._pit_in or bool(payload.get("pit_in_time") or payload.get("pit_entry") or payload.get("in_pit_in"))
        is_pit_out = key in self._pit_out or bool(payload.get("pit_out_time") or payload.get("pit_exit") or payload.get("in_pit_out"))
        is_pit = is_pit_in or is_pit_out or bool(payload.get("in_pit"))
        # K5: the normaliser's stamp is the race state at the lap's event time; the agent-tracked state is
        # only "as of arrival" (race control and laps travel on different topics), so it is the fallback.
        if race_state in NEUTRALISED_STATES:
            neutralised = True
        elif race_state is not None and race_state != "UNKNOWN":
            neutralised = False
        else:
            neutralised = self.neutralisation(session_id) is not None
        clean_status, clean_flag = resolve_clean_air_status(position=position, interval_sec=interval, is_pit=is_pit)
        comp_arg = compound if compound != "UNKNOWN" else None

        pred = self.pace.predict_baseline(
            session_id, driver_number, target_lap=lap_number, compound=compound, tyre_age=tyre_age, stint_id=stint_id
        )
        deg_before = self.deg.estimate_degradation(session_id, driver_number, compound=comp_arg)
        if lap_number is None:
            return LapUpdate(
                session_id=session_id, driver_number=driver_number, lap_number=None, lap_sec=lap_sec,
                compound=compound, stint_id=stint_id, tyre_age=tyre_age, position=position,
                gap_to_leader_sec=gap_leader, interval_sec=interval, is_pit_in=False, is_pit_out=False,
                neutralised=neutralised, clean_air_status=clean_status, clean_air=clean_flag,
                prediction=pred, degradation_before=deg_before, degradation_after=deg_before,
                active_stint_after=self.deg.get_active_stint(session_id, driver_number), total_laps=total_laps,
            )
        if not is_pit:  # in/out laps say nothing about clean-air pace
            self.pace.observe_lap(
                session_id, driver_number, lap_number, lap_sec,
                stint_id=stint_id, compound=compound,
                clean_air=clean_status == CleanAirStatus.CLEAN_AIR_CONFIRMED,
                clean_air_status=clean_status, position=position, interval_sec=interval,
                neutralised=neutralised, total_laps=total_laps, prior_prediction=pred,
            )
        self.deg.observe_lap(
            session_id, driver_number, lap_number, lap_sec,
            compound=compound, tyre_age=tyre_age, stint_id=stint_id,
            neutralised=neutralised, pit_lap=is_pit, total_laps=total_laps,
        )
        update = LapUpdate(
            session_id=session_id, driver_number=driver_number, lap_number=lap_number, lap_sec=lap_sec,
            compound=compound, stint_id=stint_id, tyre_age=tyre_age, position=position,
            gap_to_leader_sec=gap_leader, interval_sec=interval,
            is_pit_in=is_pit_in, is_pit_out=is_pit_out, neutralised=neutralised,
            clean_air_status=clean_status, clean_air=clean_flag,
            prediction=pred, degradation_before=deg_before,
            degradation_after=self.deg.estimate_degradation(session_id, driver_number),
            active_stint_after=self.deg.get_active_stint(session_id, driver_number),
            total_laps=total_laps,
        )
        self._laps[key] = update
        return update
