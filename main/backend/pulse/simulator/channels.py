"""CALIBRE channel simulator: car channels that free sources do not publish.

Free sources give real lap timing, positions, pits, tyres, race control and weather.
They do not give a continuous throttle/brake/speed/gear/rpm trace or tyre temperatures.
This module generates those channels so the cockpit can show them, and every value it
produces is labelled SIMULATED with provider CALIBRE_SIM (never OBSERVED).

Model (calibre-channel-sim-v1), deterministic for a given seed:
- A base speed profile per circuit is built from the corner apex speeds and positions in
  pulse/circuits (braking at A_BRAKE before each apex, accelerating at A_ACCEL after it,
  capped at V_MAX).
- For each real lap, the profile is scaled so that the simulated lap takes exactly the
  real lap time. Track progress follows the same profile, so position on track, speed and
  the real lap time are coherent.
- Inside the real pit window (pit-in to pit-out) the car runs at the pit-lane limit.
- Gear and rpm follow speed bands; throttle/brake follow the sign of the speed gradient.
- Tyre surface temperature depends on compound, tyre age and speed.
- Small seeded Gaussian noise is added to speed, rpm and tyre temperature.
"""
from __future__ import annotations

import bisect
import hashlib
import math
import random
from dataclasses import dataclass, field
from typing import Any

MODEL_ID = "calibre-channel-sim-v1"

DEFAULT_PARAMS: dict[str, float] = {
    "v_max_kph": 330.0,
    "a_brake_ms2": 35.0,
    "a_accel_ms2": 9.0,
    "default_apex_kph": 150.0,
    "profile_points": 600,
    "speed_noise_kph": 1.5,
    "rpm_noise": 80.0,
    "tyre_temp_noise_c": 1.5,
}
GEAR_BANDS_KPH = (0.0, 85.0, 125.0, 165.0, 205.0, 245.0, 280.0, 310.0, 400.0)
COMPOUND_TEMP_OFFSET_C = {"S": 8.0, "M": 0.0, "H": -8.0, "I": -20.0, "W": -30.0}


@dataclass
class SpeedProfile:
    """Base speed (kph) over track progress [0, 1) and the matching time fraction."""
    progress: list[float]
    speed_kph: list[float]
    time_frac: list[float] = field(default_factory=list)
    lap_seconds: float = 0.0

    def speed_at(self, x: float) -> float:
        i = min(int(x * len(self.speed_kph)), len(self.speed_kph) - 1)
        return self.speed_kph[i]

    def gradient_at(self, x: float) -> float:
        n = len(self.speed_kph)
        i = min(int(x * n), n - 1)
        return self.speed_kph[(i + 1) % n] - self.speed_kph[i]

    def progress_for_time_frac(self, f: float) -> float:
        """Inverse of time_frac: where on track the car is after fraction f of its lap time."""
        f = min(max(f, 0.0), 0.999999)
        j = bisect.bisect_right(self.time_frac, f) - 1
        j = max(0, min(j, len(self.progress) - 2))
        t0, t1 = self.time_frac[j], self.time_frac[j + 1]
        w = 0.0 if t1 == t0 else (f - t0) / (t1 - t0)
        return self.progress[j] + w * (self.progress[j + 1] - self.progress[j])


def build_speed_profile(corners: list[dict[str, Any]], length_m: float, params: dict[str, float]) -> SpeedProfile:
    n = int(params["profile_points"])
    v_max = params["v_max_kph"] / 3.6
    apexes = [
        (float(c["track_progress"]), float(c.get("apex_speed_kmh") or params["default_apex_kph"]) / 3.6)
        for c in corners
        if c.get("track_progress") is not None
    ]
    xs = [i / n for i in range(n)]
    speeds: list[float] = []
    for x in xs:
        v = v_max
        for cx, cv in apexes:
            d_before = ((cx - x) % 1.0) * length_m  # metres until the apex
            d_after = ((x - cx) % 1.0) * length_m   # metres since the apex
            v = min(v, math.sqrt(cv * cv + 2 * params["a_brake_ms2"] * d_before))
            v = min(v, math.sqrt(cv * cv + 2 * params["a_accel_ms2"] * d_after))
        speeds.append(v * 3.6)
    ds = length_m / n
    cum = [0.0]
    for v in speeds:
        cum.append(cum[-1] + ds / (v / 3.6))
    total = cum[-1]
    return SpeedProfile(progress=xs + [1.0], speed_kph=speeds, time_frac=[c / total for c in cum], lap_seconds=total)


def _gear_for(speed: float) -> int:
    return max(1, min(8, bisect.bisect_right(GEAR_BANDS_KPH, speed)))


def _rpm_for(speed: float, gear: int) -> float:
    lo, hi = GEAR_BANDS_KPH[gear - 1], GEAR_BANDS_KPH[gear]
    return 10500.0 + 1500.0 * min(1.0, max(0.0, (speed - lo) / max(1.0, hi - lo)))


class ChannelSimulator:
    """Generates SIMULATED car channels for one race, coherent with real lap timing."""

    def __init__(self, corners: list[dict[str, Any]], length_m: float, pit_limit_kph: float,
                 seed: int, params: dict[str, float] | None = None) -> None:
        self.params = {**DEFAULT_PARAMS, **(params or {})}
        self.seed = seed
        self.pit_limit_kph = pit_limit_kph
        self.profile = build_speed_profile(corners, length_m, self.params)
        self._rngs: dict[int, random.Random] = {}
        self._scale = 1.0

    def _rng(self, driver: int) -> random.Random:
        if driver not in self._rngs:
            digest = hashlib.sha256(f"{MODEL_ID}:{self.seed}:{driver}".encode()).hexdigest()
            self._rngs[driver] = random.Random(int(digest[:16], 16))
        return self._rngs[driver]

    def sample(self, driver: int, time_frac: float, *, in_pit: bool, compound: str | None,
               tyre_age: int | None) -> dict[str, Any]:
        """Channels for a driver at a given fraction of their current (real) lap."""
        rng = self._rng(driver)
        progress = self.profile.progress_for_time_frac(time_frac)
        if in_pit:
            speed = self.pit_limit_kph + rng.gauss(0.0, 0.5)
            grad = 0.0
        else:
            # Scaling to the real lap time is implicit: progress follows the real clock, and
            # the speed shown is the profile speed scaled by the same ratio.
            speed = self.profile.speed_at(progress) * self._scale + rng.gauss(0.0, self.params["speed_noise_kph"])
            grad = self.profile.gradient_at(progress)
        speed = max(0.0, speed)
        gear = _gear_for(speed)
        braking = grad < -0.5 and not in_pit
        throttle = 0.0 if braking else (100.0 if grad > 0.5 or speed > 300 else 60.0)
        if in_pit:
            throttle = 25.0
        temp = None
        if compound is not None:
            temp = (85.0 + COMPOUND_TEMP_OFFSET_C.get(compound, 0.0) + 0.03 * (speed - 200.0)
                    + 0.25 * min(tyre_age or 0, 30) + rng.gauss(0.0, self.params["tyre_temp_noise_c"]))
        return {
            "progress": round(progress, 5),
            "speed": round(speed, 1),
            "throttle": throttle,
            "brake": 100.0 if braking else 0.0,
            "gear": gear,
            "rpm": int(_rpm_for(speed, gear) + rng.gauss(0.0, self.params["rpm_noise"])),
            "drs": None,  # no DRS zone positions in the circuit data, so DRS is not simulated
            "tyre_surface_temp_c": None if temp is None else round(temp, 1),
            "in_pit": in_pit,
        }

    def set_lap_time(self, lap_seconds: float | None) -> None:
        """Scale the base profile so it takes `lap_seconds` (no-op when unknown)."""
        ok = lap_seconds is not None and lap_seconds > 0
        self._scale = self.profile.lap_seconds / lap_seconds if ok else 1.0

    def manifest_entry(self) -> dict[str, Any]:
        return {"simulation_model": MODEL_ID, "seed": self.seed, "params": self.params,
                "pit_limit_kph": self.pit_limit_kph,
                "channels": ["progress", "speed", "throttle", "brake", "gear", "rpm", "tyre_surface_temp_c"]}
