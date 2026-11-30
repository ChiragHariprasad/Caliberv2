"""Live Formula 1 SignalR timing client, delta state merger, and EventEnvelope translator.

Merged from f1_live.py and f1_ui.py into PULSE's canonical streaming architecture.
Connects strictly to F1's unauthenticated public SignalR timing streams by default.
"""
from __future__ import annotations

import asyncio
import base64
import json
import logging
import re
import threading
import time
import urllib.parse
import urllib.request
import zlib
from collections.abc import Awaitable, Callable
from datetime import UTC, datetime, timedelta
from typing import Any

from pulse.contracts import (
    CleanAirStatus,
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
    UnitValidation,
)

logger = logging.getLogger("pulse.stream.live_timing")

RS = "\x1e"  # SignalR Core record separator
UA = "BestHTTP"  # F1 SignalR server expected User-Agent
HUB = '[{"name":"Streaming"}]'

# Unauthenticated public streams broadcast by livetiming.formula1.com
PUBLIC_STREAMS: list[str] = [
    "Heartbeat",
    "SessionInfo",
    "SessionStatus",
    "TrackStatus",
    "LapCount",
    "ExtrapolatedClock",
    "WeatherData",
    "DriverList",
    "TimingData",
    "TimingAppData",
    "TopThree",
    "RaceControlMessages",
]

# Opt-in only compressed telemetry streams (gated on F1 TV Pro auth)
TELEMETRY_STREAMS: list[str] = ["CarData.z", "Position.z"]

_COMPOUND_TO_SHORT: dict[str, str] = {
    "SOFT": "S",
    "MEDIUM": "M",
    "HARD": "H",
    "INTERMEDIATE": "I",
    "WET": "W",
    "S": "S",
    "M": "M",
    "H": "H",
    "I": "I",
    "W": "W",
}


def resolve_circuit_from_session_info(session_info: dict[str, Any] | None) -> str:
    """Resolve a PULSE circuit_id from F1 SignalR SessionInfo metadata."""
    if not session_info:
        return "lusail"
    meeting = session_info.get("Meeting") or {}
    circuit = meeting.get("Circuit") or {}
    short = str(circuit.get("ShortName") or "").strip().lower()
    loc = str(meeting.get("Location") or "").strip().lower()
    country = str((meeting.get("Country") or {}).get("Name") or "").strip().lower()
    official = str(meeting.get("OfficialName") or meeting.get("Name") or "").strip().lower()
    joined = f"{short} {loc} {country} {official}"

    mapping = [
        (("lusail", "losail", "qatar"), "lusail"),
        (("yas marina", "yas_marina", "abu dhabi"), "yas_marina"),
        (("silverstone", "british", "great britain"), "silverstone"),
        (("suzuka", "japan"), "suzuka"),
        (("monaco", "monte carlo"), "monaco"),
        (("spa", "belgian", "belgium"), "spa"),
        (("jeddah", "saudi"), "jeddah"),
        (("red bull ring", "spielberg", "austria"), "red_bull_ring"),
        (("albert park", "melbourne", "australia"), "albert_park"),
        (("cota", "austin", "americas", "united states"), "cota"),
        (("las vegas", "vegas"), "las_vegas"),
    ]
    for tokens, cid in mapping:
        if any(tok in joined for tok in tokens):
            return cid
    return "lusail"


def merge_f1_delta(dst: Any, patch: Any) -> Any:
    """Apply an F1 SignalR JSON delta patch onto an existing merged state tree."""
    if not isinstance(patch, dict):
        return patch
    if isinstance(dst, list):
        for k, v in patch.items():
            if not str(k).isdigit():
                continue
            i = int(k)
            while len(dst) <= i:
                dst.append({})
            dst[i] = merge_f1_delta(dst[i], v)
        return dst
    if not isinstance(dst, dict):
        dst = {}
    else:
        dst = dict(dst)
    for k, v in patch.items():
        if k == "_deleted":
            continue
        dst[k] = merge_f1_delta(dst.get(k), v) if isinstance(v, dict) else v
    return dst


def _sequence_from_collection(obj: Any) -> list[Any]:
    if not obj:
        return []
    if isinstance(obj, list):
        return list(obj)
    if isinstance(obj, dict):
        items: list[tuple[int, Any]] = []
        for k, v in obj.items():
            if str(k).isdigit():
                items.append((int(k), v))
        items.sort(key=lambda kv: kv[0])
        return [v for _, v in items]
    return []


def _parse_lap_time_seconds(val: Any) -> float | None:
    if val is None or val == "":
        return None
    if isinstance(val, (int, float)):
        fval = float(val)
        return fval if fval > 0 else None
    s = str(val).strip()
    if not s:
        return None
    if ":" in s:
        parts = s.split(":")
        try:
            if len(parts) == 2:
                return float(parts[0]) * 60.0 + float(parts[1])
            if len(parts) == 3:
                return float(parts[0]) * 3600.0 + float(parts[1]) * 60.0 + float(parts[2])
        except ValueError:
            return None
    try:
        fval = float(s)
        return fval if fval > 0 else None
    except ValueError:
        return None


def _parse_gap_seconds(raw: Any) -> float | None:
    if raw is None:
        return None
    if isinstance(raw, (int, float)):
        return float(raw)
    s = str(raw).strip().upper()
    if not s or "LAP" in s or s in {"—", "--", "NONE", "NAN"}:
        return None
    try:
        return float(s.replace("+", "").replace("S", "").strip())
    except ValueError:
        return None


def _parse_utc(ts: Any, gmt_offset: str | None = None) -> datetime:
    if isinstance(ts, datetime):
        return ts.astimezone(UTC) if ts.tzinfo else ts.replace(tzinfo=UTC)
    if isinstance(ts, str) and ts.strip():
        s = ts.strip()
        try:
            if s.endswith("Z"):
                s = s[:-1] + "+00:00"
            dt = datetime.fromisoformat(s)
            if dt.tzinfo is not None:
                return dt.astimezone(UTC)
            if gmt_offset:
                m = re.match(r"^([+-]?)(\d{2}):(\d{2}):(\d{2})$", gmt_offset.strip())
                if m:
                    sign = -1 if m.group(1) == "-" else 1
                    oh = int(m.group(2))
                    om = int(m.group(3))
                    dt_local = dt - sign * timedelta(hours=oh, minutes=om)
                    return dt_local.replace(tzinfo=UTC)
            return dt.replace(tzinfo=UTC)
        except ValueError:
            pass
    return datetime.now(UTC)


def _decompress_z_payload(stream: str, data: Any) -> Any:
    if stream.endswith(".z") and isinstance(data, str):
        try:
            return json.loads(zlib.decompress(base64.b64decode(data.strip('"')), -15))
        except Exception:
            return data
    return data


class Endpoint:
    def __init__(self, host: str = "livetiming.formula1.com", plain: bool = False) -> None:
        self.http = ("http" if plain else "https") + "://" + host
        self.ws = ("ws" if plain else "wss") + "://" + host


def _http_json(url: str, method: str = "GET") -> tuple[dict[str, Any], str]:
    req = urllib.request.Request(
        url,
        method=method,
        data=b"" if method == "POST" else None,
        headers={"User-Agent": UA},
    )
    with urllib.request.urlopen(req, timeout=15) as r:
        body = r.read().decode("utf-8-sig")
        cookies = r.headers.get_all("Set-Cookie") or []
    cookie = "; ".join(c.split(";", 1)[0] for c in cookies)
    return json.loads(body), cookie


def negotiate(ep: Endpoint, mode: str) -> tuple[str, str]:
    """Negotiate SignalR Core or Legacy WebSocket endpoint URL and cookies."""
    if mode == "core":
        j, cookie = _http_json(f"{ep.http}/signalrcore/negotiate?negotiateVersion=1", "POST")
        token = j.get("connectionToken") or j["connectionId"]
        return f"{ep.ws}/signalrcore?id={urllib.parse.quote(token)}", cookie
    q = urllib.parse.urlencode({"connectionData": HUB, "clientProtocol": "1.5"})
    j, cookie = _http_json(f"{ep.http}/signalr/negotiate?{q}")
    q = urllib.parse.urlencode({
        "clientProtocol": "1.5",
        "transport": "webSockets",
        "connectionToken": j["ConnectionToken"],
        "connectionData": HUB,
    })
    return f"{ep.ws}/signalr/connect?{q}", cookie


class F1LiveStateHub:
    """Thread-safe merged F1 live timing state modeled on f1_ui.py Hub."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self.state: dict[str, Any] = {}
        self.dirty: set[str] = set()
        self.frames_received: int = 0
        self.last_wall_time: float = 0.0
        self.protocol: str | None = None

    def reset(self) -> None:
        with self._lock:
            self.state.clear()
            self.dirty.clear()
            self.frames_received = 0
            self.last_wall_time = 0.0
            self.protocol = None

    def apply(self, kind: str, stream: str, data: Any) -> dict[str, Any]:
        decoded = _decompress_z_payload(stream, data)
        with self._lock:
            self.frames_received += 1
            self.last_wall_time = time.time()
            if kind == "snapshot":
                self.state[stream] = decoded
            else:
                self.state[stream] = merge_f1_delta(self.state.get(stream), decoded)
            self.dirty.add(stream)
            return {
                "kind": kind,
                "stream": stream,
                "merged": self.state[stream],
                "delta": decoded,
            }

    def snapshot_copy(self) -> dict[str, Any]:
        with self._lock:
            age = (time.time() - self.last_wall_time) if self.last_wall_time else None
            payload = dict(self.state)
            payload["_meta"] = {
                "frames": self.frames_received,
                "age_sec": round(age, 2) if age is not None else None,
                "protocol": self.protocol,
                "last_recv_utc": (
                    datetime.fromtimestamp(self.last_wall_time, tz=UTC).isoformat()
                    if self.last_wall_time
                    else None
                ),
            }
            return payload

    def build_timing_rows(self) -> list[dict[str, Any]]:
        """Project merged DriverList + TimingData + TimingAppData into table rows like f1_ui.py."""
        with self._lock:
            timing_lines = dict((self.state.get("TimingData") or {}).get("Lines") or {})
            driver_list = dict(self.state.get("DriverList") or {})
            app_lines = dict((self.state.get("TimingAppData") or {}).get("Lines") or {})

        rows: list[dict[str, Any]] = []
        for num_str, line in timing_lines.items():
            if not isinstance(line, dict) or not str(num_str).isdigit():
                continue
            num = int(num_str)
            drv = driver_list.get(num_str) or {}
            app = app_lines.get(num_str) or {}
            stints = _sequence_from_collection(app.get("Stints"))
            sectors_seq = _sequence_from_collection(line.get("Sectors"))

            parsed_sectors = []
            for s in sectors_seq[:3]:
                if not isinstance(s, dict):
                    s = {}
                segs = _sequence_from_collection(s.get("Segments"))
                parsed_sectors.append({
                    "value": s.get("Value") or "",
                    "overallFastest": bool(s.get("OverallFastest")),
                    "personalFastest": bool(s.get("PersonalFastest")),
                    "segments": [int(g.get("Status", 0)) if isinstance(g, dict) else 0 for g in segs],
                })
            while len(parsed_sectors) < 3:
                parsed_sectors.append({"value": "", "overallFastest": False, "personalFastest": False, "segments": []})

            parsed_stints = []
            for st in stints:
                if isinstance(st, dict):
                    comp = str(st.get("Compound") or "UNKNOWN").upper()
                    parsed_stints.append({
                        "compound": comp,
                        "short": _COMPOUND_TO_SHORT.get(comp, "?"),
                        "totalLaps": st.get("TotalLaps"),
                        "startLaps": st.get("StartLaps"),
                        "new": st.get("New"),
                    })

            last_lap = line.get("LastLapTime") if isinstance(line.get("LastLapTime"), dict) else {}
            best_lap = line.get("BestLapTime") if isinstance(line.get("BestLapTime"), dict) else {}
            interval_obj = line.get("IntervalToPositionAhead") if isinstance(line.get("IntervalToPositionAhead"), dict) else {}
            speeds_obj = line.get("Speeds") if isinstance(line.get("Speeds"), dict) else {}
            speeds = {
                k: str(speeds_obj[k].get("Value"))
                for k in ("I1", "I2", "FL", "ST")
                if isinstance(speeds_obj.get(k), dict) and speeds_obj[k].get("Value")
            }

            raw_pos = line.get("Position")
            try:
                pos_int = int(raw_pos)
            except (TypeError, ValueError):
                pos_int = int(line.get("Line") or 99)

            raw_color = str(drv.get("TeamColour") or "718096").strip()
            team_color = raw_color if raw_color.startswith("#") else f"#{raw_color}"
            cur_stint = parsed_stints[-1] if parsed_stints else {}

            rows.append({
                "number": num,
                "tla": drv.get("Tla") or num_str,
                "fullName": drv.get("FullName") or drv.get("BroadcastName") or f"Driver #{num}",
                "teamName": drv.get("TeamName") or "Independent",
                "teamColor": team_color,
                "position": pos_int,
                "lineOrder": int(line.get("Line") or pos_int),
                "gap": str(line.get("GapToLeader") or line.get("TimeDiffToFastest") or "—"),
                "interval": str(interval_obj.get("Value") or line.get("TimeDiffToPositionAhead") or "—"),
                "catching": bool(interval_obj.get("Catching")),
                "lastLap": str(last_lap.get("Value") or ""),
                "lastLapOverallFastest": bool(last_lap.get("OverallFastest")),
                "lastLapPersonalFastest": bool(last_lap.get("PersonalFastest")),
                "bestLap": str(best_lap.get("Value") or ""),
                "sectors": parsed_sectors,
                "stints": parsed_stints,
                "tyre": cur_stint.get("short", "M"),
                "tyreAge": int(cur_stint.get("totalLaps") or 0),
                "pits": int(line.get("NumberOfPitStops")) if line.get("NumberOfPitStops") is not None else max(0, len(parsed_stints) - 1),
                "laps": line.get("NumberOfLaps"),
                "speeds": speeds,
                "inPit": bool(line.get("InPit")),
                "pitOut": bool(line.get("PitOut")),
                "retired": bool(line.get("Retired")),
                "stopped": bool(line.get("Stopped")),
            })

        rows.sort(key=lambda r: (1 if r["retired"] else 0, r["position"], r["lineOrder"], r["number"]))
        return rows


class F1LiveEnvelopeTranslator:
    """Translates live F1 SignalR frames into canonical PULSE EventEnvelopes."""

    def __init__(self, session_id: str = "f1-live-current", run_id: str = "run-live") -> None:
        self.session_id = session_id
        self.run_id = run_id
        self.meeting_id = "qatar-2026"
        self.season = datetime.now(UTC).year
        self.circuit_id = "lusail"
        self.total_laps = 57
        self.current_lap = 1
        self.session_start_utc: datetime | None = None
        self.gmt_offset: str | None = None
        self._seq = 0
        self._last_track_status: str | None = None
        self._last_weather_sig: str | None = None
        self._seen_rc_count = 0
        self._last_driver_lap: dict[int, tuple[int, str]] = {}
        self._last_driver_stint_sig: dict[int, tuple[int, str]] = {}
        self._last_driver_flags: dict[int, tuple[bool, bool, bool]] = {}
        self._session_started_emitted = False
        self._entry_list_emitted = False

    def reset(self, session_id: str | None = None, run_id: str | None = None) -> None:
        if session_id:
            self.session_id = session_id
        if run_id:
            self.run_id = run_id
        self._seq = 0
        self._last_track_status = None
        self._last_weather_sig = None
        self._seen_rc_count = 0
        self._last_driver_lap.clear()
        self._last_driver_stint_sig.clear()
        self._last_driver_flags.clear()
        self._session_started_emitted = False
        self._entry_list_emitted = False

    def _next_id(self, prefix: str) -> str:
        self._seq += 1
        return f"live-{prefix}-{self.run_id[-8:]}-{self._seq:07d}"

    def _elapsed_ms(self, dt_utc: datetime) -> int:
        if self.session_start_utc is None:
            return 0
        diff = int((dt_utc - self.session_start_utc).total_seconds() * 1000)
        return max(0, diff)

    def _make_envelope(
        self,
        event_type: str,
        payload: dict[str, Any],
        *,
        driver_number: int | None = None,
        segment_id: str | None = None,
        event_time_utc: datetime | None = None,
        source_record_id: str,
        completeness: Completeness = Completeness.COMPLETE,
    ) -> EventEnvelope:
        dt = event_time_utc or datetime.now(UTC)
        return EventEnvelope(
            event_id=self._next_id(event_type.lower()[:12]),
            event_type=event_type,
            source=SourceRef(
                provider="F1_LIVE_TIMING",
                adapter="SIGNALR_PUBLIC_STREAM",
                source_record_id=source_record_id,
                capture_id=self.meeting_id,
                licence_reference="F1-LIVETIMING-PUBLIC-SIGNALR",
            ),
            run=RunContext(
                run_id=self.run_id,
                session_instance_id=self.session_id,
                mode=RunMode.LIVE,
            ),
            session=SessionRef(
                season=self.season,
                meeting_id=self.meeting_id,
                session_id=self.session_id,
                session_type=str(payload.get("session_type") or "RACE"),
            ),
            time=EventTime(
                event_time_utc=dt,
                session_elapsed_ms=self._elapsed_ms(dt),
                ingest_time_utc=datetime.now(UTC),
            ),
            subject=Subject(driver_number=driver_number, segment_id=segment_id),
            payload=payload,
            quality=Quality(
                interpretation=Interpretation.OBSERVED,
                completeness=completeness,
                unit_validation=UnitValidation.PASSED,
            ),
        )

    def _estimate_progress(self, line: dict[str, Any], pos: int, lap_num: int) -> float:
        sectors = _sequence_from_collection(line.get("Sectors"))
        done = 0
        total = 0
        for sec in sectors[:3]:
            if not isinstance(sec, dict):
                continue
            segs = _sequence_from_collection(sec.get("Segments"))
            for seg in segs:
                total += 1
                st = int(seg.get("Status", 0)) if isinstance(seg, dict) else 0
                if st > 0:
                    done += 1
        if total > 0 and done > 0:
            return round(min(0.995, done / float(total)), 4)
        return round(((lap_num * 0.17 + max(0, 22 - pos) * 0.042)) % 1.0, 4)

    def translate(self, frame: dict[str, Any], hub_state: dict[str, Any]) -> list[EventEnvelope]:
        """Convert one SignalR snapshot or update frame into zero or more canonical EventEnvelopes."""
        kind = frame["kind"]
        stream = frame["stream"]
        ts_raw = frame.get("ts")
        dt_utc = _parse_utc(ts_raw, self.gmt_offset)
        out: list[EventEnvelope] = []

        if stream == "SessionInfo" and isinstance(frame["merged"], dict):
            si = frame["merged"]
            self.gmt_offset = si.get("GmtOffset") or self.gmt_offset
            if si.get("StartDate"):
                self.session_start_utc = _parse_utc(si.get("StartDate"), self.gmt_offset)
            meeting = si.get("Meeting") or {}
            self.circuit_id = resolve_circuit_from_session_info(si)
            mkey = meeting.get("Key") or "live"
            self.meeting_id = f"{self.circuit_id}-{mkey}"
            if isinstance(si.get("StartDate"), str) and len(si["StartDate"]) >= 4 and si["StartDate"][:4].isdigit():
                self.season = int(si["StartDate"][:4])
            lc = hub_state.get("LapCount") or {}
            self.total_laps = int(lc.get("TotalLaps") or self.total_laps or 57)
            self.current_lap = int(lc.get("CurrentLap") or self.current_lap or 1)
            if not self._session_started_emitted:
                self._session_started_emitted = True
                out.append(
                    self._make_envelope(
                        "SESSION_STARTED",
                        {
                            "lap": self.current_lap,
                            "total_laps": self.total_laps,
                            "circuit_id": self.circuit_id,
                            "meeting_name": meeting.get("OfficialName") or meeting.get("Name") or "Live F1 Grand Prix",
                            "session_name": si.get("Name") or "Race",
                            "session_type": str(si.get("Type") or "RACE").upper(),
                        },
                        segment_id="track",
                        event_time_utc=dt_utc,
                        source_record_id=f"SessionInfo:{si.get('Key', mkey)}",
                    )
                )

        elif stream == "LapCount" and isinstance(frame["merged"], dict):
            lc = frame["merged"]
            if lc.get("CurrentLap") is not None:
                self.current_lap = int(lc["CurrentLap"])
            if lc.get("TotalLaps") is not None:
                self.total_laps = int(lc["TotalLaps"])

        elif stream == "DriverList" and kind == "snapshot" and isinstance(frame["merged"], dict):
            self._emit_entry_list(hub_state, dt_utc, out)

        elif stream == "TimingData" and kind == "snapshot":
            if not self._entry_list_emitted and hub_state.get("DriverList"):
                self._emit_entry_list(hub_state, dt_utc, out)
            self._emit_timing_snapshot_laps(hub_state, dt_utc, out)

        elif stream == "TimingData" and kind == "update":
            if not self._entry_list_emitted and hub_state.get("DriverList"):
                self._emit_entry_list(hub_state, dt_utc, out)
            delta = frame["delta"] if isinstance(frame["delta"], dict) else {}
            lines_delta = delta.get("Lines") if isinstance(delta.get("Lines"), dict) else {}
            merged_lines = (hub_state.get("TimingData") or {}).get("Lines") or {}
            app_lines = (hub_state.get("TimingAppData") or {}).get("Lines") or {}
            for num_str, drv_patch in lines_delta.items():
                if not str(num_str).isdigit() or not isinstance(drv_patch, dict):
                    continue
                dn = int(num_str)
                line = merged_lines.get(num_str) or drv_patch
                app = app_lines.get(num_str) or {}
                self._process_driver_timing_update(dn, drv_patch, line, app, dt_utc, out)

        elif stream == "TimingAppData" and isinstance(frame["delta"], dict):
            lines_delta = frame["delta"].get("Lines") or {}
            merged_app = (hub_state.get("TimingAppData") or {}).get("Lines") or {}
            for num_str in lines_delta:
                if not str(num_str).isdigit():
                    continue
                dn = int(num_str)
                stints = _sequence_from_collection((merged_app.get(num_str) or {}).get("Stints"))
                if stints and isinstance(stints[-1], dict):
                    comp = _COMPOUND_TO_SHORT.get(str(stints[-1].get("Compound") or "").upper(), "M")
                    sig = (len(stints), comp)
                    if sig != self._last_driver_stint_sig.get(dn):
                        self._last_driver_stint_sig[dn] = sig
                        if kind == "update":
                            out.append(
                                self._make_envelope(
                                    "TYRE_FITTED",
                                    {
                                        "compound": comp,
                                        "stint_number": len(stints),
                                        "lap": self.current_lap,
                                    },
                                    driver_number=dn,
                                    event_time_utc=dt_utc,
                                    source_record_id=f"TimingAppData:{dn}:stint:{len(stints)}",
                                )
                            )

        elif stream == "TrackStatus" and isinstance(frame["merged"], dict):
            ts_code = str(frame["merged"].get("Status") or "1")
            msg = str(frame["merged"].get("Message") or "AllClear")
            if ts_code != self._last_track_status:
                self._last_track_status = ts_code
                ev_type = {
                    "1": "TRACK_STATUS_GREEN",
                    "2": "YELLOW_FLAG",
                    "4": "SAFETY_CAR_DEPLOYED",
                    "5": "RED_FLAG",
                    "6": "VSC_DEPLOYED",
                    "7": "VSC_ENDING",
                }.get(ts_code, "TRACK_STATUS_UPDATE")
                out.append(
                    self._make_envelope(
                        ev_type,
                        {
                            "status_code": ts_code,
                            "reason": msg,
                            "condition": "Green Flag" if ts_code == "1" else msg,
                            "sector_index": 0,
                        },
                        segment_id="track",
                        event_time_utc=dt_utc,
                        source_record_id=f"TrackStatus:{ts_code}:{self._seq}",
                    )
                )

        elif stream == "WeatherData" and isinstance(frame["merged"], dict):
            w = frame["merged"]
            sig = f"{w.get('AirTemp')}|{w.get('TrackTemp')}|{w.get('Humidity')}|{w.get('Rainfall')}|{w.get('WindSpeed')}"
            if sig != self._last_weather_sig:
                self._last_weather_sig = sig
                try:
                    air_c = float(w["AirTemp"]) if w.get("AirTemp") is not None else None
                    trk_c = float(w["TrackTemp"]) if w.get("TrackTemp") is not None else None
                    hum = float(w["Humidity"]) if w.get("Humidity") is not None else None
                    wind = float(w["WindSpeed"]) if w.get("WindSpeed") is not None else None
                    rain_flag = str(w.get("Rainfall") or "0") == "1"
                except (TypeError, ValueError):
                    air_c = trk_c = hum = wind = None
                    rain_flag = False
                if air_c is not None or trk_c is not None:
                    out.append(
                        self._make_envelope(
                            "WEATHER_OBSERVATION",
                            {
                                "air_temp_c": air_c,
                                "track_temp_c": trk_c,
                                "humidity_pct": hum,
                                "wind_speed_mps": wind,
                                "rain_risk_percent": 80.0 if rain_flag else 5.0,
                                "rain_intensity_mm_h": 1.0 if rain_flag else 0.0,
                            },
                            segment_id="circuit",
                            event_time_utc=dt_utc,
                            source_record_id=f"Weather:{sig}",
                        )
                    )

        elif stream == "RaceControlMessages" and isinstance(frame["merged"], dict):
            msgs = _sequence_from_collection(frame["merged"].get("Messages"))
            if kind == "snapshot" and len(msgs) > 10:
                self._seen_rc_count = len(msgs) - 10
            while self._seen_rc_count < len(msgs):
                item = msgs[self._seen_rc_count]
                idx = self._seen_rc_count
                self._seen_rc_count += 1
                if not isinstance(item, dict):
                    continue
                m_utc = _parse_utc(item.get("Utc"))
                flag = str(item.get("Flag") or "CLEAR").upper()
                cat = str(item.get("Category") or "NOTICE").upper()
                if cat not in {"FLAG", "SAFETY_CAR", "INCIDENT", "INVESTIGATION", "DECISION", "PENALTY", "WEATHER", "GRID"}:
                    cat = "FLAG" if flag != "CLEAR" else "INCIDENT"
                if flag not in {"GREEN", "YELLOW", "RED", "CLEAR", "BLUE"}:
                    flag = "YELLOW" if "YELLOW" in flag else ("RED" if "RED" in flag else "CLEAR")
                rn = item.get("RacingNumber")
                drivers = [int(rn)] if rn and str(rn).isdigit() else []
                msg_txt = str(item.get("Message") or "")
                out.append(
                    self._make_envelope(
                        "RACE_CONTROL_MESSAGE",
                        {
                            "category": cat,
                            "flag": flag,
                            "title": msg_txt[:80],
                            "detail": msg_txt,
                            "lap": item.get("Lap") or self.current_lap,
                            "affected_drivers": drivers,
                            "regulatory_reference": "FIA F1 Live Race Control Feed",
                        },
                        driver_number=drivers[0] if drivers else None,
                        segment_id=None if drivers else "track",
                        event_time_utc=m_utc,
                        source_record_id=f"RaceControl:{idx}",
                    )
                )

        return out

    def _emit_entry_list(self, hub_state: dict[str, Any], dt_utc: datetime, out: list[EventEnvelope]) -> None:
        self._entry_list_emitted = True
        driver_list = hub_state.get("DriverList") or {}
        timing_lines = (hub_state.get("TimingData") or {}).get("Lines") or {}
        app_lines = (hub_state.get("TimingAppData") or {}).get("Lines") or {}
        entries: list[dict[str, Any]] = []
        for num_str, drv in driver_list.items():
            if not str(num_str).isdigit() or not isinstance(drv, dict):
                continue
            dn = int(num_str)
            line = timing_lines.get(num_str) or {}
            app = app_lines.get(num_str) or {}
            stints = _sequence_from_collection(app.get("Stints"))
            cur_stint = stints[-1] if stints and isinstance(stints[-1], dict) else {}
            comp = _COMPOUND_TO_SHORT.get(str(cur_stint.get("Compound") or "").upper(), "M")
            color = str(drv.get("TeamColour") or "718096").strip()
            team_color = color if color.startswith("#") else f"#{color}"
            try:
                pos = int(line.get("Position") or drv.get("Line") or len(entries) + 1)
            except (TypeError, ValueError):
                pos = len(entries) + 1
            status = "RETIRED" if line.get("Retired") else ("PIT_LANE" if line.get("InPit") else "ACTIVE")
            last_lap = (line.get("LastLapTime") or {}).get("Value") if isinstance(line.get("LastLapTime"), dict) else "—"
            iv = (line.get("IntervalToPositionAhead") or {}).get("Value") if isinstance(line.get("IntervalToPositionAhead"), dict) else "—"
            entries.append({
                "number": dn,
                "name": drv.get("FullName") or drv.get("BroadcastName") or f"Driver #{dn}",
                "initials": drv.get("Tla") or num_str,
                "team": drv.get("TeamName") or "Formula 1 Team",
                "teamColor": team_color,
                "position": pos,
                "gap": str(line.get("GapToLeader") or "—"),
                "interval": str(iv or "—"),
                "tyre": comp,
                "stint": max(1, len(stints)),
                "tyreAge": int(cur_stint.get("totalLaps") or cur_stint.get("TotalLaps") or 0),
                "lastLap": str(last_lap or "—"),
                "status": status,
            })
        if entries:
            entries.sort(key=lambda e: e["position"])
            out.append(
                self._make_envelope(
                    "SESSION_ENTRY_LIST",
                    {"entries": entries},
                    segment_id="track",
                    event_time_utc=dt_utc,
                    source_record_id=f"DriverList:snapshot:{len(entries)}",
                )
            )

    def _emit_timing_snapshot_laps(self, hub_state: dict[str, Any], dt_utc: datetime, out: list[EventEnvelope]) -> None:
        timing_lines = (hub_state.get("TimingData") or {}).get("Lines") or {}
        app_lines = (hub_state.get("TimingAppData") or {}).get("Lines") or {}
        for num_str, line in timing_lines.items():
            if not str(num_str).isdigit() or not isinstance(line, dict):
                continue
            dn = int(num_str)
            self._last_driver_flags[dn] = (
                bool(line.get("InPit")),
                bool(line.get("Retired")),
                bool(line.get("PitOut")),
            )
            lap_num = int(line.get("NumberOfLaps") or self.current_lap or 1)
            ll_val = (line.get("LastLapTime") or {}).get("Value") if isinstance(line.get("LastLapTime"), dict) else None
            ll_sec = _parse_lap_time_seconds(ll_val)
            app = app_lines.get(num_str) or {}
            stints = _sequence_from_collection(app.get("Stints"))
            cur_stint = stints[-1] if stints and isinstance(stints[-1], dict) else {}
            comp = _COMPOUND_TO_SHORT.get(str(cur_stint.get("Compound") or "").upper(), "M")
            tyre_age = int(cur_stint.get("TotalLaps") or 0)
            iv_raw = (line.get("IntervalToPositionAhead") or {}).get("Value") if isinstance(line.get("IntervalToPositionAhead"), dict) else None
            iv_sec = _parse_gap_seconds(iv_raw)
            try:
                pos = int(line.get("Position") or line.get("Line") or 10)
            except (TypeError, ValueError):
                pos = 10

            if ll_sec is not None:
                self._last_driver_lap[dn] = (lap_num, str(ll_val))
                clean_status = (
                    CleanAirStatus.CLEAN_AIR_CONFIRMED.value
                    if (iv_sec is not None and iv_sec >= 1.8) or pos == 1
                    else (CleanAirStatus.TRAFFIC_AFFECTED.value if iv_sec is not None else CleanAirStatus.CLEAN_AIR_UNKNOWN.value)
                )
                out.append(
                    self._make_envelope(
                        "LAP_COMPLETED",
                        {
                            "lap": lap_num,
                            "lap_number": lap_num,
                            "position": pos,
                            "last_lap_seconds": ll_sec,
                            "lap_time": str(ll_val),
                            "gap": str(line.get("GapToLeader") or "—"),
                            "interval": str(iv_raw or "—"),
                            "interval_sec": iv_sec,
                            "tyre": comp,
                            "compound": comp,
                            "tyre_age": tyre_age,
                            "stint_id": max(1, len(stints)),
                            "total_laps": self.total_laps,
                            "clean_air_status": clean_status,
                            "clean_air": clean_status == CleanAirStatus.CLEAN_AIR_CONFIRMED.value,
                        },
                        driver_number=dn,
                        event_time_utc=dt_utc,
                        source_record_id=f"TimingSnapshot:{dn}:lap:{lap_num}",
                    )
                )

    def _process_driver_timing_update(
        self,
        dn: int,
        patch: dict[str, Any],
        line: dict[str, Any],
        app: dict[str, Any],
        dt_utc: datetime,
        out: list[EventEnvelope],
    ) -> None:
        in_pit = bool(line.get("InPit"))
        retired = bool(line.get("Retired"))
        pit_out = bool(line.get("PitOut"))
        prev_pit, prev_ret, prev_pit_out = self._last_driver_flags.get(dn, (False, False, False))
        self._last_driver_flags[dn] = (in_pit, retired, pit_out)

        lap_num = int(line.get("NumberOfLaps") or self.current_lap or 1)
        stints = _sequence_from_collection(app.get("Stints"))
        cur_stint = stints[-1] if stints and isinstance(stints[-1], dict) else {}
        comp = _COMPOUND_TO_SHORT.get(str(cur_stint.get("Compound") or "").upper(), "M")
        tyre_age = int(cur_stint.get("TotalLaps") or 0)
        try:
            pos = int(line.get("Position") or line.get("Line") or 10)
        except (TypeError, ValueError):
            pos = 10

        iv_raw = (line.get("IntervalToPositionAhead") or {}).get("Value") if isinstance(line.get("IntervalToPositionAhead"), dict) else None
        iv_sec = _parse_gap_seconds(iv_raw)
        gap_str = str(line.get("GapToLeader") or "—")

        if not prev_ret and retired:
            out.append(
                self._make_envelope(
                    "DRIVER_RETIRED",
                    {"reason": "Retired on live timing", "lap": lap_num},
                    driver_number=dn,
                    event_time_utc=dt_utc,
                    source_record_id=f"TimingUpdate:{dn}:retired:{self._seq}",
                )
            )
            return

        if not prev_pit and in_pit:
            out.append(
                self._make_envelope(
                    "PIT_ENTRY",
                    {"lap": lap_num, "lap_number": lap_num},
                    driver_number=dn,
                    event_time_utc=dt_utc,
                    source_record_id=f"TimingUpdate:{dn}:pit_in:{lap_num}",
                )
            )
        elif (prev_pit and not in_pit) or (not prev_pit_out and pit_out):
            out.append(
                self._make_envelope(
                    "PIT_EXIT",
                    {"lap": lap_num, "lap_number": lap_num, "compound": comp},
                    driver_number=dn,
                    event_time_utc=dt_utc,
                    source_record_id=f"TimingUpdate:{dn}:pit_out:{lap_num}",
                )
            )

        # Detect newly completed lap
        ll_val = (line.get("LastLapTime") or {}).get("Value") if isinstance(line.get("LastLapTime"), dict) else None
        ll_sec = _parse_lap_time_seconds(ll_val)
        prev_lap_num, prev_ll_val = self._last_driver_lap.get(dn, (0, ""))
        if ("NumberOfLaps" in patch or "LastLapTime" in patch) and ll_sec is not None and (
            lap_num > prev_lap_num or (ll_val and str(ll_val) != prev_ll_val)
        ):
            self._last_driver_lap[dn] = (lap_num, str(ll_val))
            self.current_lap = max(self.current_lap, lap_num)
            clean_status = (
                CleanAirStatus.CLEAN_AIR_CONFIRMED.value
                if (iv_sec is not None and iv_sec >= 1.8) or pos == 1
                else (CleanAirStatus.TRAFFIC_AFFECTED.value if iv_sec is not None else CleanAirStatus.CLEAN_AIR_UNKNOWN.value)
            )
            out.append(
                self._make_envelope(
                    "LAP_COMPLETED",
                    {
                        "lap": lap_num,
                        "lap_number": lap_num,
                        "position": pos,
                        "last_lap_seconds": ll_sec,
                        "lap_time": str(ll_val),
                        "gap": gap_str,
                        "interval": str(iv_raw or "—"),
                        "interval_sec": iv_sec,
                        "tyre": comp,
                        "compound": comp,
                        "tyre_age": tyre_age,
                        "stint_id": max(1, len(stints)),
                        "total_laps": self.total_laps,
                        "clean_air_status": clean_status,
                        "clean_air": clean_status == CleanAirStatus.CLEAN_AIR_CONFIRMED.value,
                    },
                    driver_number=dn,
                    event_time_utc=dt_utc,
                    source_record_id=f"TimingUpdate:{dn}:lap:{lap_num}:{self._seq}",
                )
            )
            return

        # Position / gap / mini-sector progress update
        speeds_obj = line.get("Speeds") if isinstance(line.get("Speeds"), dict) else {}
        speed_trap = None
        for sk in ("ST", "FL", "I2", "I1"):
            sv = (speeds_obj.get(sk) or {}).get("Value") if isinstance(speeds_obj.get(sk), dict) else None
            if sv:
                try:
                    speed_trap = float(sv)
                    break
                except (TypeError, ValueError):
                    pass

        payload: dict[str, Any] = {
            "driver_number": dn,
            "position": pos,
            "gap": gap_str,
            "interval": str(iv_raw or "—"),
            "lap": lap_num,
            "tyre": comp,
            "tyre_age": tyre_age,
            "status": "RETIRED" if retired else ("PIT_LANE" if in_pit else "ACTIVE"),
            "progress": self._estimate_progress(line, pos, lap_num),
        }
        if speed_trap is not None:
            payload["speed"] = speed_trap
        out.append(
            self._make_envelope(
                "POSITION_UPDATE",
                payload,
                driver_number=dn,
                event_time_utc=dt_utc,
                source_record_id=f"TimingUpdate:{dn}:pos:{self._seq}",
            )
        )


def parse_signalr_core_frames(raw: str) -> list[tuple[str, str, Any, str | None]]:
    """Decode SignalR Core RS-delimited message into (kind, stream, data, ts) tuples."""
    events: list[tuple[str, str, Any, str | None]] = []
    for part in raw.split(RS):
        if not part.strip():
            continue
        m = json.loads(part)
        t = m.get("type")
        if t == 1 and m.get("target") == "feed":
            a = m.get("arguments", [])
            if len(a) >= 2:
                events.append(("update", a[0], a[1], a[2] if len(a) > 2 else None))
        elif t == 3 and str(m.get("invocationId")) == "1":
            if m.get("error"):
                raise RuntimeError(f"subscribe failed: {m['error']}")
            result = m.get("result")
            if isinstance(result, dict):
                for stream, data in result.items():
                    events.append(("snapshot", stream, data, None))
        elif t == 7:
            raise ConnectionError(f"server closed the stream: {m.get('error', 'no reason')}")
    return events


def parse_signalr_legacy_frames(raw: str) -> list[tuple[str, str, Any, str | None]]:
    """Decode SignalR 1.5 legacy message into (kind, stream, data, ts) tuples."""
    if not raw.strip():
        return []
    m = json.loads(raw)
    if "E" in m:
        raise RuntimeError(f"server error: {m['E']}")
    events: list[tuple[str, str, Any, str | None]] = []
    if "R" in m and str(m.get("I")) == "1" and isinstance(m["R"], dict):
        for stream, data in m["R"].items():
            events.append(("snapshot", stream, data, None))
    for h in m.get("M", []):
        if h.get("M") == "feed":
            a = h.get("A", [])
            if len(a) >= 2:
                events.append(("update", a[0], a[1], a[2] if len(a) > 2 else None))
    return events


async def _keepalive(ws: Any, mode: str, sub_msg: Callable[[int], str]) -> None:
    ticks, n = 0, 1
    while True:
        await asyncio.sleep(15)
        ticks += 1
        if mode == "core":
            await ws.send('{"type":6}' + RS)
        if ticks % 20 == 0:
            n += 1
            await ws.send(sub_msg(n))


async def run_signalr_session(
    ep: Endpoint,
    mode: str,
    streams: list[str],
    on_frame: Callable[[str, str, Any, str | None], Awaitable[None]],
    on_rx: Callable[[], None] | None = None,
) -> None:
    """Connect once via SignalR Core or Legacy and dispatch decoded frames."""
    try:
        from websockets.asyncio.client import connect as ws_connect  # websockets >= 13
        hdr_kw = "additional_headers"
    except ImportError:
        from websockets import connect as ws_connect  # type: ignore[assignment]
        hdr_kw = "extra_headers"

    url, cookie = await asyncio.to_thread(negotiate, ep, mode)
    headers = {"Accept-Encoding": "gzip,identity"}
    if cookie:
        headers["Cookie"] = cookie

    logger.info("Connecting to F1 SignalR (%s protocol)...", mode)
    async with ws_connect(
        url,
        user_agent_header=UA,
        ping_interval=None,
        max_size=None,
        open_timeout=20,
        **{hdr_kw: headers},
    ) as ws:
        if mode == "core":
            await ws.send(json.dumps({"protocol": "json", "version": 1}) + RS)
            hs = await asyncio.wait_for(ws.recv(), 15)
            if '"error"' in str(hs):
                raise RuntimeError(f"handshake rejected: {str(hs).strip(RS)}")

        def sub_msg(n: int) -> str:
            if mode == "core":
                return (
                    json.dumps({
                        "type": 1,
                        "invocationId": str(n),
                        "target": "Subscribe",
                        "arguments": [streams],
                    })
                    + RS
                )
            return json.dumps({"H": "Streaming", "M": "Subscribe", "A": [streams], "I": n})

        await ws.send(sub_msg(1))
        logger.info("Connected to F1 SignalR (%s), subscribed to %d streams.", mode, len(streams))
        keeper = asyncio.create_task(_keepalive(ws, mode, sub_msg))
        parser = parse_signalr_core_frames if mode == "core" else parse_signalr_legacy_frames
        try:
            async for raw in ws:
                if on_rx is not None:
                    on_rx()
                if isinstance(raw, bytes):
                    raw = raw.decode("utf-8", errors="replace")
                for kind, stream, data, ts in parser(raw):
                    await on_frame(kind, stream, data, ts)
        finally:
            keeper.cancel()


async def stream_signalr_forever(
    on_frame: Callable[[str, str, Any, str | None], Awaitable[None]],
    *,
    host: str = "livetiming.formula1.com",
    plain: bool = False,
    streams: list[str] | None = None,
    protocol: str = "auto",
    on_rx: Callable[[], None] | None = None,
    on_status: Callable[[str, str | None], None] | None = None,
) -> None:
    """Continuously stream public F1 SignalR data with backoff & protocol fallback."""
    ep = Endpoint(host, plain)
    active_streams = list(streams) if streams else list(PUBLIC_STREAMS)
    modes = ["core", "legacy"] if protocol == "auto" else [protocol]
    i, delay = 0, 3
    rx_counter = [0]

    def _rx_bump() -> None:
        rx_counter[0] += 1
        if on_rx is not None:
            on_rx()

    while True:
        mode = modes[i % len(modes)]
        before = rx_counter[0]
        if on_status is not None:
            on_status("CONNECTING", mode)
        try:
            await run_signalr_session(ep, mode, active_streams, on_frame, on_rx=_rx_bump)
            logger.info("F1 SignalR connection closed cleanly by server")
        except asyncio.CancelledError:
            if on_status is not None:
                on_status("STOPPED", mode)
            raise
        except Exception as e:
            logger.warning("F1 SignalR (%s) error: %s: %s", mode, type(e).__name__, e)
            if on_status is not None:
                on_status(f"RECONNECTING ({type(e).__name__})", mode)

        if rx_counter[0] > before:
            delay = 3
        else:
            i += 1
        await asyncio.sleep(delay)
        delay = min(delay * 2, 30)
