"""Build replay captures: real race data from free sources + simulated car channels.

Usage (from the repo root):
    python main/scripts/build_captures.py                 # build every capture in RACES
    python main/scripts/build_captures.py --only f1-2023-silverstone-race
    python main/scripts/build_captures.py --offline       # use local caches only, never fetch

What is real and what is simulated ("simulation-enriched replay of a real race"):
- OBSERVED (provider OPENF1 / FASTF1 / JOLPICA): lap times, sector times, lap start/end,
  positions, gaps/intervals (OpenF1), pit entry/exit and lane time, tyre compound and
  stints, race-control messages (SC/VSC/flags/stewards), weather, finishing status.
- FastF1 races: positions/gaps/intervals from the F1 timing stream (OBSERVED); only if that stream
  is unavailable are gaps reconstructed per lap from lap-end times (DERIVED).
- SIMULATED (provider CALIBRE_SIM): progress, speed, throttle, brake, gear, rpm and tyre
  surface temperature from pulse.simulator.channels, seeded and recorded in the manifest.

Sources are free: OpenF1 historical REST API, Jolpica (Ergast successor) and the FastF1
library with its local cache. Every response is cached under data/cache/ (gitignored) and
requests are rate-limited, so data is fetched once. Built captures go to captures/<id>/
and envelopes.jsonl is gitignored; re-run this script after a fresh clone.
"""
from __future__ import annotations

import argparse
import bisect
import json
import re
import shutil
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO / "main" / "backend"), str(Path(__file__).resolve().parent)]

from pulse.simulator.channels import ChannelSimulator  # noqa: E402

CACHE = REPO / "data" / "cache"
CAPTURES = REPO / "captures"
USER_AGENT = "calibre-capture-builder/1.0 (research; cached, rate-limited)"
SIM_SEED = 20261201
TELEMETRY_PERIOD_S = 2.0  # 0.5 Hz per driver keeps a full race near 100k envelopes


@dataclass(frozen=True)
class Race:
    capture_id: str
    source: str           # "openf1" or "fastf1"
    year: int
    location: str         # OpenF1 session location / FastF1 event name
    circuit_id: str       # pulse/circuits id
    jolpica_circuit: str  # Jolpica circuitId (for finishing status)
    name: str
    pit_limit_kph: float = 80.0


RACES: list[Race] = [
    Race("f1-2023-silverstone-race", "openf1", 2023, "Silverstone", "silverstone", "silverstone", "British Grand Prix 2023"),
    Race("f1-2023-austria", "openf1", 2023, "Spielberg", "red_bull_ring", "red_bull_ring", "Austrian Grand Prix 2023"),
    Race("f1-2023-australia", "openf1", 2023, "Melbourne", "albert_park", "albert_park", "Australian Grand Prix 2023"),
    Race("f1-2023-las-vegas", "openf1", 2023, "Las Vegas", "las_vegas", "vegas", "Las Vegas Grand Prix 2023"),
    Race("f1-2024-united-states", "openf1", 2024, "Austin", "cota", "americas", "United States Grand Prix 2024"),
    Race("f1-2026-suzuka-race", "openf1", 2026, "Suzuka", "suzuka", "suzuka", "Japanese Grand Prix 2026"),
    Race("f1-2021-abu-dhabi", "fastf1", 2021, "Abu Dhabi", "yas_marina", "yas_marina", "Abu Dhabi Grand Prix 2021"),
    Race("f1-2021-saudi-arabia", "fastf1", 2021, "Saudi Arabia", "jeddah", "jeddah", "Saudi Arabian Grand Prix 2021"),
    Race("f1-2021-belgium", "fastf1", 2021, "Belgium", "spa", "spa", "Belgian Grand Prix 2021"),
]

COMPOUND_CODE = {"SOFT": "S", "MEDIUM": "M", "HARD": "H", "INTERMEDIATE": "I", "WET": "W"}


# --------------------------------------------------------------------------- fetching

class Fetcher:
    def __init__(self, offline: bool) -> None:
        self.offline = offline
        self._last: dict[str, float] = {}

    def json(self, url: str, cache_file: Path, min_interval_s: float, empty_on_404: bool = False) -> Any:
        if cache_file.exists():
            return json.loads(cache_file.read_text(encoding="utf-8"))
        if self.offline:
            raise FileNotFoundError(f"offline and not cached: {cache_file}")
        host = urllib.parse.urlparse(url).netloc
        for attempt in range(5):
            wait = self._last.get(host, 0) + min_interval_s - time.monotonic()
            if wait > 0:
                time.sleep(wait)
            self._last[host] = time.monotonic()
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            try:
                with urllib.request.urlopen(req, timeout=120) as r:
                    data = json.loads(r.read().decode("utf-8"))
                break
            except urllib.error.HTTPError as e:
                if e.code == 404 and empty_on_404:  # OpenF1 answers 404 when a session has no rows
                    data = []
                    break
                if e.code in (429, 500, 502, 503) and attempt < 4:
                    time.sleep(float(e.headers.get("Retry-After") or 2 ** (attempt + 1)))
                    continue
                raise
        cache_file.parent.mkdir(parents=True, exist_ok=True)
        cache_file.write_text(json.dumps(data), encoding="utf-8")
        return data


def _ts(s: str | None) -> datetime | None:
    if not s:
        return None
    return datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(UTC)


# --------------------------------------------------------------------------- race model

@dataclass
class Lap:
    driver: int
    lap: int
    start: datetime
    end: datetime
    duration: float | None
    sectors: tuple[float | None, float | None, float | None] = (None, None, None)
    compound: str | None = None
    tyre_age: int | None = None
    stint: int | None = None
    pit_in: datetime | None = None
    pit_out: datetime | None = None
    position: int | None = None
    gap: Any = None
    interval: Any = None


@dataclass
class RaceData:
    providers: dict[str, str]          # what -> provider, e.g. {"timing": "OPENF1"}
    drivers: dict[int, dict[str, Any]]
    laps: list[Lap]
    pits: list[dict[str, Any]]
    race_control: list[dict[str, Any]]
    weather: list[dict[str, Any]]
    positions: list[dict[str, Any]]    # time, driver, position, gap, interval, interpretation
    status: dict[int, str]             # driver -> finishing status
    sources: dict[str, Any] = field(default_factory=dict)


def _jolpica_status(f: Fetcher, race: Race) -> tuple[dict[int, str], dict[int, int], str]:
    url = f"https://api.jolpi.ca/ergast/f1/{race.year}/circuits/{race.jolpica_circuit}/results.json?limit=40"
    data = f.json(url, CACHE / "jolpica" / f"{race.year}_{race.jolpica_circuit}_results.json", 0.5)
    rows = data["MRData"]["RaceTable"]["Races"][0]["Results"]
    status = {int(r["number"]): r["status"] for r in rows}
    grid = {int(r["number"]): int(r["grid"]) for r in rows}
    return status, grid, url


def load_openf1(f: Fetcher, race: Race) -> RaceData:
    base = "https://api.openf1.org/v1"
    q = urllib.parse.urlencode({"year": race.year, "location": race.location, "session_name": "Race"})
    sessions = f.json(f"{base}/sessions?{q}", CACHE / "openf1" / f"sessions_{race.year}_{race.location}.json", 1.0)
    sk = sessions[0]["session_key"]
    ep = {name: f.json(f"{base}/{name}?session_key={sk}", CACHE / "openf1" / str(sk) / f"{name}.json", 1.0,
                       empty_on_404=True)
          for name in ("drivers", "laps", "stints", "pit", "race_control", "weather", "position", "intervals")}
    status, grid, jolpica_url = _jolpica_status(f, race)

    drivers = {}
    for d in ep["drivers"]:
        n = int(d["driver_number"])
        drivers[n] = {"name": d.get("full_name") or d.get("broadcast_name"), "initials": d.get("name_acronym"),
                      "team": d.get("team_name"), "teamColor": f"#{d['team_colour']}" if d.get("team_colour") else None,
                      "grid_position": grid.get(n)}

    stints: dict[int, list[dict[str, Any]]] = {}
    for s in ep["stints"]:
        stints.setdefault(int(s["driver_number"]), []).append(s)
    pit_by: dict[tuple[int, int], dict[str, Any]] = {}
    pits = []
    for p in ep["pit"]:
        t_in = _ts(p["date"])
        lane = p.get("lane_duration") or p.get("pit_duration")
        rec = {"driver": int(p["driver_number"]), "lap": int(p["lap_number"]), "in": t_in,
               "out": t_in + timedelta(seconds=float(lane)) if (t_in and lane) else None,
               "lane_s": float(lane) if lane else None, "stop_s": p.get("stop_duration")}
        pits.append(rec)
        pit_by[(rec["driver"], rec["lap"])] = rec

    # Position and intervals are change/sample streams; index them per driver for lookups.
    pos_t: dict[int, list[tuple[datetime, int]]] = {}
    for r in ep["position"]:
        pos_t.setdefault(int(r["driver_number"]), []).append((_ts(r["date"]), int(r["position"])))
    for v in pos_t.values():
        v.sort(key=lambda x: x[0])
    iv_t: dict[int, list[tuple[datetime, Any, Any]]] = {}
    for r in ep["intervals"]:
        iv_t.setdefault(int(r["driver_number"]), []).append((_ts(r["date"]), r.get("gap_to_leader"), r.get("interval")))
    for v in iv_t.values():
        v.sort(key=lambda x: x[0])

    def last_before(seq: list[tuple], t: datetime) -> tuple | None:
        i = bisect.bisect_right([x[0] for x in seq], t) - 1
        return seq[i] if i >= 0 else None

    by_driver: dict[int, list[dict[str, Any]]] = {}
    for lp in ep["laps"]:
        by_driver.setdefault(int(lp["driver_number"]), []).append(lp)
    race_start = min(_ts(lp["date_start"]) for lp in ep["laps"] if lp["lap_number"] == 1 and lp.get("date_start"))
    laps: list[Lap] = []
    for dn, rows in by_driver.items():
        rows.sort(key=lambda r: r["lap_number"])
        for i, r in enumerate(rows):
            start = _ts(r.get("date_start")) or (race_start if r["lap_number"] == 1 else None)
            nxt = _ts(rows[i + 1].get("date_start")) if i + 1 < len(rows) else None
            dur = r.get("lap_duration")
            end = nxt or (start + timedelta(seconds=dur) if (start and dur) else None)
            if start is None or end is None or end <= start:
                continue
            n = int(r["lap_number"])
            st = next((s for s in stints.get(dn, []) if s["lap_start"] <= n <= (s["lap_end"] or n)), None)
            pin = pit_by.get((dn, n))
            pout = pit_by.get((dn, n - 1)) if r.get("is_pit_out_lap") else None
            pos = last_before(pos_t.get(dn, []), end)
            iv = last_before(iv_t.get(dn, []), end)
            laps.append(Lap(
                driver=dn, lap=n, start=start, end=end, duration=float(dur) if dur else None,
                sectors=(r.get("duration_sector_1"), r.get("duration_sector_2"), r.get("duration_sector_3")),
                compound=COMPOUND_CODE.get(str(st["compound"]).upper()) if st and st.get("compound") else None,
                tyre_age=(st["tyre_age_at_start"] + n - st["lap_start"]) if st and st.get("tyre_age_at_start") is not None else None,
                stint=st["stint_number"] if st else None,
                pit_in=pin["in"] if pin else None, pit_out=pout["out"] if pout else None,
                position=pos[1] if pos else None, gap=iv[1] if iv else None, interval=iv[2] if iv else None,
            ))

    positions = []
    for dn, seq in iv_t.items():
        for t, gap, interval in seq:
            if t < race_start:
                continue
            pos = last_before(pos_t.get(dn, []), t)
            positions.append({"time": t, "driver": dn, "position": pos[1] if pos else None,
                              "gap": gap, "interval": interval, "interpretation": "OBSERVED"})

    rc = [{"time": _ts(m["date"]), "lap": m.get("lap_number"), "category": m.get("category"), "flag": m.get("flag"),
           "scope": m.get("scope"), "sector": m.get("sector"), "driver": m.get("driver_number"),
           "message": m.get("message") or ""} for m in ep["race_control"]]
    wx = [{"time": _ts(w["date"]), "air": w.get("air_temperature"), "track": w.get("track_temperature"),
           "humidity": w.get("humidity"), "rainfall": bool(w.get("rainfall")), "wind": w.get("wind_speed"),
           "pressure": w.get("pressure")} for w in ep["weather"]]
    return RaceData(
        providers={"timing": "OPENF1", "status": "JOLPICA"}, drivers=drivers, laps=laps, pits=pits,
        race_control=rc, weather=wx, positions=positions, status=status,
        sources={"OPENF1": {"base_url": base, "session_key": sk, "endpoints": sorted(ep),
                            "empty_endpoints": sorted(k for k, v in ep.items() if not v)},
                 "JOLPICA": {"results_url": jolpica_url}},
    )


def _parse_ff1_gap(v: Any) -> float | None:
    """'+1.234' -> 1.234; 'LAP 23' / '1 L' / '' (leader or lapped) -> None."""
    s = str(v).strip()
    try:
        return float(s.lstrip("+")) if s and s[0] in "+0123456789" and "L" not in s.upper() else None
    except ValueError:
        return None


def _fastf1_timing_stream(s: Any, at: Any) -> list[dict[str, Any]]:
    """Position, gap to leader and interval samples from FastF1's timing stream, or [] if unavailable.

    shortcut: uses the private `fastf1._api.timing_data` (FastF1 has no public stream accessor);
    re-check it on FastF1 upgrades. Reads the same cached `_extended_timing_data` the laps come from.
    """
    try:
        import fastf1._api as ff1_api

        _, stream = ff1_api.timing_data(s.api_path)
    except Exception as exc:  # stream missing from cache and archive unreachable: caller derives gaps
        print(f"  FastF1 timing stream unavailable ({type(exc).__name__}); gaps will be DERIVED")
        return []
    out = []
    for _, r in stream.iterrows():
        t = at(r["Time"])
        pos = int(r["Position"]) if r["Position"] == r["Position"] else None
        if t is None or pos is None:
            continue
        leader = pos == 1
        out.append({"time": t, "driver": int(r["Driver"]), "position": pos,
                    "gap": 0.0 if leader else _parse_ff1_gap(r["GapToLeader"]),
                    "interval": 0.0 if leader else _parse_ff1_gap(r["IntervalToPositionAhead"]),
                    "interpretation": "OBSERVED"})
    out.sort(key=lambda p: p["time"])
    return out


def load_fastf1(race: Race) -> RaceData:
    import fastf1  # script-only dependency (pip install fastf1)

    cache = CACHE / "fastf1"
    legacy = REPO / "data" / "fastf1_cache"
    if not cache.exists() and legacy.exists():
        shutil.copytree(legacy, cache)  # never write into the tracked legacy cache
    cache.mkdir(parents=True, exist_ok=True)
    fastf1.set_log_level("ERROR")
    fastf1.Cache.enable_cache(str(cache))
    # Cache first; only go to the network if the race is not cached (FastF1 fetches from the F1 archive).
    for offline in (True, False):
        fastf1.Cache.offline_mode(offline)
        s = fastf1.get_session(race.year, race.location, "R")
        try:
            s.load(laps=True, telemetry=False, weather=True, messages=True)
            _ = s.laps
            break
        except Exception:
            if not offline:
                raise
    # t0_date (session time 0 in UTC) normally comes from car telemetry, which we do not load.
    # Recover it by pairing track-status changes (session time) with the matching race-control
    # messages (UTC); fall back to scheduled start minus the "Started" status time.
    pairs = {"6": "VIRTUAL SAFETY CAR DEPLOYED", "4": "SAFETY CAR DEPLOYED", "5": "RED FLAG"}
    rcm = s.race_control_messages
    offsets = []
    for code, text in pairs.items():
        ts_times = list(s.track_status[s.track_status["Status"] == code]["Time"])
        rc_times = list(rcm[rcm["Message"].str.upper().str.startswith(text)]["Time"])
        offsets += [rc - ts for ts, rc in zip(ts_times, rc_times)]
    if offsets:
        offsets.sort()
        t0_date = offsets[len(offsets) // 2].to_pydatetime().replace(tzinfo=UTC)
    else:
        started = s.session_status[s.session_status["Status"] == "Started"]["Time"].iloc[0]
        t0_date = (s.date - started).to_pydatetime().replace(tzinfo=UTC)

    def at(td: Any) -> datetime | None:
        try:
            if td is None or td != td:  # NaT
                return None
            return t0_date + td.to_pytimedelta()
        except (AttributeError, ValueError):
            return None

    def secs(td: Any) -> float | None:
        try:
            return None if td is None or td != td else round(td.total_seconds(), 3)
        except AttributeError:
            return None

    drivers, status = {}, {}
    for _, r in s.results.iterrows():
        n = int(r["DriverNumber"])
        drivers[n] = {"name": r["FullName"], "initials": r["Abbreviation"], "team": r["TeamName"],
                      "teamColor": f"#{r['TeamColor']}" if r["TeamColor"] else None,
                      "grid_position": int(r["GridPosition"]) if r["GridPosition"] == r["GridPosition"] else None}
        status[n] = r["Status"]

    laps, pits = [], []
    for _, r in s.laps.iterrows():
        start, dur = at(r["LapStartTime"]), secs(r["LapTime"])
        end = at(r["Time"])
        if start is None or end is None or end <= start:
            continue
        dn = int(r["DriverNumber"])
        comp = COMPOUND_CODE.get(str(r["Compound"]).upper())
        laps.append(Lap(
            driver=dn, lap=int(r["LapNumber"]), start=start, end=end, duration=dur,
            sectors=(secs(r["Sector1Time"]), secs(r["Sector2Time"]), secs(r["Sector3Time"])),
            compound=comp, tyre_age=int(r["TyreLife"]) if r["TyreLife"] == r["TyreLife"] else None,
            stint=int(r["Stint"]) if r["Stint"] == r["Stint"] else None,
            pit_in=at(r["PitInTime"]), pit_out=at(r["PitOutTime"]),
            position=int(r["Position"]) if r["Position"] == r["Position"] else None,
        ))
    laps.sort(key=lambda lp: (lp.driver, lp.lap))
    by_d: dict[int, list[Lap]] = {}
    for lp in laps:
        by_d.setdefault(lp.driver, []).append(lp)
    for dn, ls in by_d.items():
        for a, b in zip(ls, ls[1:]):
            if a.pit_in and b.pit_out:
                pits.append({"driver": dn, "lap": a.lap, "in": a.pit_in, "out": b.pit_out,
                             "lane_s": round((b.pit_out - a.pit_in).total_seconds(), 3), "stop_s": None})

    race_start = min(lp.start for lp in laps if lp.lap == 1)
    # Same rule as the OpenF1 path: samples before the start (formation lap) are not race evidence.
    positions = [p for p in _fastf1_timing_stream(s, at) if p["time"] >= race_start]
    if positions:
        # Real gap/interval stream from the F1 timing archive (OBSERVED): each lap takes the last sample
        # at or before its end.
        by_drv: dict[int, list[dict[str, Any]]] = {}
        for p in positions:
            by_drv.setdefault(p["driver"], []).append(p)
        for lp in laps:
            seq = by_drv.get(lp.driver, [])
            i = bisect.bisect_right([p["time"] for p in seq], lp.end) - 1
            if i >= 0:
                lp.gap, lp.interval = seq[i]["gap"], seq[i]["interval"]
    else:
        # No stream available: reconstruct gaps per lap from lap-end times (DERIVED).
        leader_end: dict[int, datetime] = {}
        for lp in laps:
            if lp.lap not in leader_end or lp.end < leader_end[lp.lap]:
                leader_end[lp.lap] = lp.end
        for lp in laps:
            lp.gap = round((lp.end - leader_end[lp.lap]).total_seconds(), 3)
            positions.append({"time": lp.end, "driver": lp.driver, "position": lp.position, "gap": lp.gap,
                              "interval": None, "interpretation": "DERIVED"})

    rc = []
    for _, m in s.race_control_messages.iterrows():
        rc.append({"time": m["Time"].to_pydatetime().replace(tzinfo=UTC), "lap": int(m["Lap"]) if m["Lap"] == m["Lap"] else None,
                   "category": m["Category"], "flag": m["Flag"] if m["Flag"] == m["Flag"] else None,
                   "scope": m["Scope"] if m["Scope"] == m["Scope"] else None,
                   "sector": int(m["Sector"]) if m["Sector"] == m["Sector"] else None,
                   "driver": int(m["RacingNumber"]) if m["RacingNumber"] == m["RacingNumber"] and str(m["RacingNumber"]).isdigit() else None,
                   "message": m["Message"]})
    wx = [{"time": at(w["Time"]), "air": float(w["AirTemp"]), "track": float(w["TrackTemp"]),
           "humidity": float(w["Humidity"]), "rainfall": bool(w["Rainfall"]), "wind": float(w["WindSpeed"]),
           "pressure": float(w["Pressure"])} for _, w in s.weather_data.iterrows()]
    return RaceData(
        providers={"timing": "FASTF1", "status": "FASTF1"}, drivers=drivers, laps=laps, pits=pits,
        race_control=rc, weather=wx, positions=positions, status=status,
        sources={"FASTF1": {"library_version": fastf1.__version__, "cache": "data/cache/fastf1",
                            "event": f"{race.year} {race.location} R"}},
    )


# --------------------------------------------------------------------------- envelopes

def _rc_event_type(m: dict[str, Any]) -> str:
    msg, flag, cat = m["message"].upper(), str(m.get("flag") or "").upper(), str(m.get("category") or "")
    if "VIRTUAL SAFETY CAR DEPLOYED" in msg:
        return "VSC_DEPLOYED"
    if "VIRTUAL SAFETY CAR ENDING" in msg:
        return "VSC_ENDING"
    if msg.startswith("SAFETY CAR DEPLOYED"):
        return "SAFETY_CAR_DEPLOYED"
    if "SAFETY CAR IN THIS LAP" in msg:
        return "SAFETY_CAR_ENDING"
    if flag == "RED":
        return "RED_FLAG"
    if flag == "CHEQUERED":
        return "SESSION_CHEQUERED"
    if cat == "Flag" and flag in {"YELLOW", "DOUBLE YELLOW"} and m.get("sector"):
        return "TRACK_STATUS_UPDATE"
    if cat == "Flag" and flag in {"GREEN", "CLEAR"} and str(m.get("scope") or "").upper() == "TRACK":
        return "TRACK_STATUS_GREEN"
    if msg.startswith("FIA STEWARDS"):
        return "STEWARD_DECISION"
    return "RACE_CONTROL_NOTICE"


def build(race: Race, data: RaceData, telemetry_period_s: float) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    circuit = json.loads((REPO / "main/backend/pulse/circuits/data" / f"{race.circuit_id}.json").read_text(encoding="utf-8"))
    sim = ChannelSimulator(circuit["corners"], circuit["length_meters"], race.pit_limit_kph, seed=SIM_SEED)
    t0 = min(lp.start for lp in data.laps if lp.lap == 1)
    total_laps = max(lp.lap for lp in data.laps)
    timing = data.providers["timing"]
    rows: list[tuple[datetime, int, int, str, int | None, dict[str, Any], str, str, list[str]]] = []

    def add(t: datetime, prio: int, et: str, driver: int | None, payload: dict[str, Any],
            provider: str, interp: str = "OBSERVED", missing: list[str] | None = None) -> None:
        rows.append((t, prio, driver or 0, et, driver, payload, provider, interp, missing or []))

    entries = []
    first = {lp.driver: lp for lp in data.laps if lp.lap == 1}
    # Starting order: grid position, pit-lane starters (grid 0 / unknown) at the back.
    order = sorted(data.drivers.items(), key=lambda kv: (kv[1].get("grid_position") or 99, kv[0]))
    for start_pos, (n, d) in enumerate(order, start=1):
        fl = first.get(n)
        entries.append({"number": n, "name": d["name"], "initials": d["initials"], "team": d["team"],
                        "teamColor": d["teamColor"], "grid_position": d["grid_position"],
                        "position": start_pos, "status": "ACTIVE",
                        "tyre": fl.compound if fl else None, "stint": fl.stint if fl else None,
                        "tyreAge": fl.tyre_age if fl else None})
    add(t0, 0, "SESSION_ENTRY_LIST", None, {"entries": entries}, timing)
    add(t0, 1, "SESSION_STARTED", None, {"session_name": race.name, "meeting_name": race.name,
                                          "circuit_id": race.circuit_id, "total_laps": total_laps,
                                          "session_type": "RACE"}, timing)

    for lp in data.laps:
        payload = {"driver_number": lp.driver, "lap": lp.lap, "lap_time_seconds": lp.duration,
                   "last_lap_seconds": lp.duration, "sector_times_seconds": list(lp.sectors),
                   "compound": lp.compound, "tyre_age": lp.tyre_age, "stint": lp.stint, "position": lp.position,
                   "gap_to_leader": lp.gap, "interval": lp.interval, "total_laps": total_laps,
                   "pit_in_time": lp.pit_in.isoformat() if lp.pit_in else None,
                   "pit_out_time": lp.pit_out.isoformat() if lp.pit_out else None,
                   "in_pit": bool(lp.pit_in or lp.pit_out)}
        missing = [k for k in ("lap_time_seconds", "position", "compound") if payload[k] is None]
        add(lp.end, 3, "LAP_COMPLETED", lp.driver, payload, timing, missing=missing)

    for p in data.positions:
        add(p["time"], 4, "POSITION_UPDATE", p["driver"],
            {"driver_number": p["driver"], "position": p["position"], "gap": p["gap"], "interval": p["interval"]},
            timing, p["interpretation"])

    stints_by_d: dict[int, dict[int, Lap]] = {}
    for lp in data.laps:
        stints_by_d.setdefault(lp.driver, {})[lp.lap] = lp
    for p in data.pits:
        if p["in"] is None:
            continue
        add(p["in"], 2, "PIT_ENTRY", p["driver"], {"driver_number": p["driver"], "lap": p["lap"],
                                                  "lane_duration_seconds": p["lane_s"]}, timing)
        if p["out"] is not None:
            nxt = stints_by_d.get(p["driver"], {}).get(p["lap"] + 1)
            add(p["out"], 2, "TYRE_FITTED", p["driver"], {"driver_number": p["driver"], "lap": p["lap"],
                "compound": nxt.compound if nxt else None, "stint_number": nxt.stint if nxt else None,
                "stop_duration_sec": p["stop_s"], "lane_duration_seconds": p["lane_s"]}, timing)
            add(p["out"], 2, "PIT_EXIT", p["driver"], {"driver_number": p["driver"], "lap": p["lap"] + 1}, timing)

    for m in data.race_control:
        if m["time"] is None or m["time"] < t0:  # session_elapsed_ms must be >= 0
            continue
        et = _rc_event_type(m)
        payload = {"title": m["message"], "detail": m["message"], "category": m["category"], "flag": m["flag"],
                   "scope": m["scope"], "sector": m["sector"], "lap": m["lap"]}
        if et == "TRACK_STATUS_UPDATE":
            payload["status"] = "YELLOW"
        if m["driver"] is not None:
            payload["affected_drivers"] = [m["driver"]]
        else:
            found = [int(x) for x in re.findall(r"CAR (\d+)", m["message"].upper())]
            if found:
                payload["affected_drivers"] = found
        add(m["time"], 1, et, m["driver"] if et in {"STEWARD_DECISION", "RACE_CONTROL_NOTICE"} else None, payload, timing)

    last_end = max(lp.end for lp in data.laps)
    for w in data.weather:
        if w["time"] is None or not (t0 <= w["time"] <= last_end):
            continue
        add(w["time"], 5, "WEATHER_OBSERVATION", None, {
            "air_temp_c": w["air"], "track_temp_c": w["track"], "humidity_percent": w["humidity"],
            "humidity_pct": w["humidity"], "rainfall": w["rainfall"], "wind_speed_ms": w["wind"],
            "pressure_hpa": w["pressure"]}, timing)

    by_d: dict[int, list[Lap]] = {}
    for lp in data.laps:
        by_d.setdefault(lp.driver, []).append(lp)
    for dn, status in data.status.items():
        if status == "Finished" or status.startswith("+") or "Lap" in status:
            continue
        ls = by_d.get(dn)
        t = ls[-1].end if ls else t0 + timedelta(seconds=1)
        add(t, 2, "DRIVER_RETIRED", dn, {"driver_number": dn, "reason": status,
                                         "lap": ls[-1].lap if ls else 0}, data.providers["status"])

    # Simulated channels: sample each driver along their real laps.
    step = timedelta(seconds=telemetry_period_s)
    for dn, ls in by_d.items():
        ls.sort(key=lambda lp: lp.lap)
        pits = [(p["in"], p["out"]) for p in data.pits if p["driver"] == dn and p["in"] and p["out"]]
        t = ls[0].start
        i = 0
        while i < len(ls):
            lp = ls[i]
            if t >= lp.end:
                i += 1
                continue
            sim.set_lap_time((lp.end - lp.start).total_seconds())
            frac = (t - lp.start).total_seconds() / (lp.end - lp.start).total_seconds()
            in_pit = any(a <= t <= b for a, b in pits)
            ch = sim.sample(dn, frac, in_pit=in_pit, compound=lp.compound, tyre_age=lp.tyre_age)
            add(t, 6, "DRIVER_TELEMETRY", dn, {"driver_number": dn, "lap": lp.lap, **ch}, "CALIBRE_SIM", "SIMULATED")
            t += step

    rows.sort(key=lambda r: (r[0], r[1], r[2], r[3]))
    envs = []
    for seq, (t, _prio, _d, et, driver, payload, provider, interp, missing) in enumerate(rows, start=1):
        eid = f"{race.capture_id}-{seq:07d}"
        envs.append({
            "event_id": eid, "event_type": et, "schema_version": 1,
            "source": {"provider": provider,
                       "adapter": "calibre_channel_sim" if provider == "CALIBRE_SIM" else f"{provider.lower()}_archive",
                       "source_record_id": eid, "capture_id": race.capture_id, "licence_reference": None},
            "run": {"run_id": f"run-{race.capture_id}", "session_instance_id": race.capture_id, "mode": "REPLAY"},
            "session": {"season": race.year, "meeting_id": race.capture_id, "session_id": race.capture_id,
                        "session_type": "RACE"},
            "time": {"event_time_utc": t.isoformat(), "session_elapsed_ms": int((t - t0).total_seconds() * 1000),
                     "ingest_time_utc": t.isoformat(), "time_domain": "EVENT_TIME"},
            "subject": {"driver_number": driver, "segment_id": None},
            "payload": payload,
            "quality": {"interpretation": interp, "completeness": "PARTIAL" if missing else "COMPLETE",
                        "missing_fields": missing, "unit_validation": "PASSED"},
        })

    rc_types = Counter(e["event_type"] for e in envs if e["event_type"] in
                       {"VSC_DEPLOYED", "SAFETY_CAR_DEPLOYED", "RED_FLAG"})
    manifest = {
        "capture_id": race.capture_id, "session_id": race.capture_id, "session_name": race.name,
        "season": race.year, "circuit_id": race.circuit_id, "total_laps": total_laps,
        "duration_seconds": int((last_end - t0).total_seconds()), "race_start_utc": t0.isoformat(),
        "data_regime": "PUBLIC", "dataset_classification": "SIMULATION_ENRICHED_REPLAY", "is_synthetic": False,
        "description": "Simulation-enriched replay of a real race: real timing from free sources, simulated car channels.",
        "sources": data.sources, "simulation": {**sim.manifest_entry(), "telemetry_period_s": telemetry_period_s},
        "total_canonical_records": len(envs),
        "interpretation_counts": dict(Counter(e["quality"]["interpretation"] for e in envs)),
        "provider_counts": dict(Counter(e["source"]["provider"] for e in envs)),
        "event_type_counts": dict(Counter(e["event_type"] for e in envs)),
        "neutralisations": dict(rc_types),
        "licence_reference": "Free public sources (OpenF1 historical API, Jolpica, FastF1); data is not redistributed in git",
        "builder": "main/scripts/build_captures.py",
    }
    return envs, manifest


def write_capture(race: Race, envs: list[dict[str, Any]], manifest: dict[str, Any]) -> None:
    out = CAPTURES / race.capture_id
    out.mkdir(parents=True, exist_ok=True)
    for stale in ("laps.json", "pit_stops.json", "race_control_log.json", "telemetry_status.json", "weather.json"):
        (out / stale).unlink(missing_ok=True)  # legacy side files from the old synthetic capture
    # newline="\n": byte-identical output on Windows too (tracked manifests must not flip to CRLF).
    with open(out / "envelopes.jsonl", "w", encoding="utf-8", newline="\n") as fh:
        for e in envs:
            fh.write(json.dumps(e, separators=(",", ":")) + "\n")
    (out / "capture_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8", newline="\n")
    entries = next(e["payload"]["entries"] for e in envs if e["event_type"] == "SESSION_ENTRY_LIST")
    (out / "entry_list.json").write_text(json.dumps(entries, indent=2) + "\n", encoding="utf-8", newline="\n")
    info = {k: manifest[k] for k in ("session_id", "session_name", "circuit_id", "total_laps", "duration_seconds")}
    info.update({"meeting_id": race.capture_id, "total_drivers": len(entries), "source": "SIMULATION_ENRICHED_REPLAY"})
    (out / "session_info.json").write_text(json.dumps(info, indent=2) + "\n", encoding="utf-8", newline="\n")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--only", nargs="*", help="capture ids to build (default: all)")
    ap.add_argument("--offline", action="store_true", help="never fetch; fail if data is not cached")
    ap.add_argument("--telemetry-period", type=float, default=TELEMETRY_PERIOD_S)
    args = ap.parse_args()
    fetcher = Fetcher(args.offline)
    failed = []
    for race in RACES:
        if args.only and race.capture_id not in args.only:
            continue
        try:
            data = load_openf1(fetcher, race) if race.source == "openf1" else load_fastf1(race)
            envs, manifest = build(race, data, args.telemetry_period)
            write_capture(race, envs, manifest)
            print(f"{race.capture_id}: {len(envs)} envelopes, laps={manifest['total_laps']}, "
                  f"neutralisations={manifest['neutralisations']}, interpretations={manifest['interpretation_counts']}")
        except Exception as exc:  # report every race, then fail the run
            failed.append(race.capture_id)
            print(f"{race.capture_id}: FAILED: {exc!r}", file=sys.stderr)
    if not args.only or "f1-2026-monaco-sim" in args.only:
        # The fictional Monaco race is fully simulated (no real source); see that script's docstring.
        import generate_full_race_telemetry as fictional
        fictional.generate_race(next(r for r in fictional.RACES if r["session_id"] == "f1-2026-monaco-sim"))
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
