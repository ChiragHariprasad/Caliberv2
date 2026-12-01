"""Phase 1 (CH-01): the channel simulator is seeded, coherent with real lap time, and honest."""
from __future__ import annotations

import json
import statistics
from pathlib import Path

from pulse.simulator.channels import MODEL_ID, ChannelSimulator

ROOT = Path(__file__).resolve().parents[3]
CIRCUIT = json.loads((ROOT / "main/backend/pulse/circuits/data/silverstone.json").read_text(encoding="utf-8"))


def _sim(seed: int = 7) -> ChannelSimulator:
    return ChannelSimulator(CIRCUIT["corners"], CIRCUIT["length_meters"], 80.0, seed=seed)


def test_same_seed_same_channels_different_seed_differs() -> None:
    a, b, c = _sim(1), _sim(1), _sim(2)
    for s in (a, b, c):
        s.set_lap_time(92.0)
    run = lambda s: [s.sample(44, i / 50, in_pit=False, compound="M", tyre_age=3) for i in range(50)]  # noqa: E731
    assert run(a) == run(b)
    assert run(a) != run(c)


def test_time_averaged_speed_matches_real_lap_time() -> None:
    sim = _sim()
    for lap_s in (90.0, 120.0):  # green lap and a slow (SC-like) lap
        sim.set_lap_time(lap_s)
        v = [sim.sample(1, i / 4000, in_pit=False, compound="H", tyre_age=10)["speed"] for i in range(4000)]
        expected = CIRCUIT["length_meters"] / lap_s * 3.6
        assert abs(statistics.mean(v) - expected) / expected < 0.01


def test_progress_is_monotonic_within_a_lap_and_pit_uses_limit() -> None:
    sim = _sim()
    sim.set_lap_time(95.0)
    prog = [sim.sample(16, i / 200, in_pit=False, compound="S", tyre_age=1)["progress"] for i in range(200)]
    assert prog == sorted(prog)
    pit = sim.sample(16, 0.5, in_pit=True, compound="S", tyre_age=1)
    assert abs(pit["speed"] - 80.0) < 3 and pit["in_pit"] is True


def test_drs_is_not_invented_and_manifest_records_model() -> None:
    sim = _sim()
    assert sim.sample(1, 0.3, in_pit=False, compound=None, tyre_age=None)["drs"] is None
    entry = sim.manifest_entry()
    assert entry["simulation_model"] == MODEL_ID and entry["seed"] == 7


def test_committed_manifests_show_real_neutralisations() -> None:
    """At least three shipped races contain both a real Safety Car and a real VSC."""
    both = []
    for path in sorted((ROOT / "captures").glob("*/capture_manifest.json")):
        m = json.loads(path.read_text(encoding="utf-8"))
        n = m.get("neutralisations") or {}
        if n.get("SAFETY_CAR_DEPLOYED") and n.get("VSC_DEPLOYED"):
            both.append(m["capture_id"])
    assert len(both) >= 3, both
