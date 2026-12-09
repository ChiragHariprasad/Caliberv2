"""Build real EvidenceSnapshots by replaying a capture prefix through the production lifespan (MEMORY mode)."""
from __future__ import annotations

import asyncio
import os
import tempfile
from pathlib import Path
from typing import Any

# The analyst tests and the frozen agentic benchmark were written against the first 9 000 events of the
# old LAB (synthetic) Las Vegas capture. Captures are now rebuilt from the real race, where e.g. Norris
# crashes on lap 2, so the analyst harness is tested on that labelled-synthetic prefix instead.
LV_SESSION = "f1-2023-las-vegas"
LV_FIXTURE_EVENTS = 9000
_LV_FIXTURE = Path(__file__).parent / "fixtures" / "lv2023_lab_prefix9000.jsonl.gz"


def lab_las_vegas_envelopes() -> list:
    import gzip
    import json

    from pulse.contracts import EventEnvelope

    with gzip.open(_LV_FIXTURE, "rt", encoding="utf-8") as f:
        return [EventEnvelope.model_validate(json.loads(line)) for line in f if line.strip()]


async def _replay_snapshots(session_id: str, n_events: int | None, pins: tuple[int, ...]) -> dict[str, Any]:
    tmp = tempfile.mkdtemp(prefix="analyst-fx-")
    os.environ["PULSE_TRANSPORT_MODE"] = "MEMORY"
    os.environ["PULSE_SIA_WAL_PATH"] = str(Path(tmp) / "wal.sqlite")
    from pulse.analyst.access import AnalystDataAccess
    from pulse.analyst.snapshot import build_snapshot
    from pulse.config import get_settings
    from pulse.main import create_app, lifespan
    from pulse.replay.controller import get_replay_controller
    from pulse.state.store import get_state_store

    get_settings.cache_clear() if hasattr(get_settings, "cache_clear") else None
    app = create_app()
    async with lifespan(app):
        rc = get_replay_controller()
        store = get_state_store()
        await rc.switch_session(session_id)
        if session_id == LV_SESSION and n_events is not None and n_events <= LV_FIXTURE_EVENTS:
            rc.envelopes[:] = lab_las_vegas_envelopes()
        envs = rc.envelopes if n_events is None else rc.envelopes[:n_events]
        for env in envs:
            await rc._process(rc._for_current_run(env), publish=True)
        integrity = store.agents.get("agent-06-integrity")
        access = AnalystDataAccess(store, integrity)
        out = {"current": build_snapshot(access), "access": None}
        for lap in pins:
            out[f"lap{lap}"] = build_snapshot(access, as_of_lap=lap)
        # Direct authoritative values for golden-value checks (read straight from A6 / StateStore).
        out["direct_verdict_states"] = {v["decision_instance_id"]: v["integrity_state"] for v in integrity.get_all_verdicts()}
        out["direct_pace"] = {
            (f.subject.driver_number, f.result.get("lap_number")): f.result.get("lap_time_sec")
            for f in store.findings if f.finding_type == "PACE_DEVIATION" and f.session_id == session_id
        }
        out["sia_fingerprint"] = sia_fingerprint(integrity)
        out["integrity"] = None  # never leak live objects out of the lifespan
        return out


def sia_fingerprint(integrity: Any) -> tuple:
    """Verdict states, chain heads and ledger counts: any analyst-caused mutation changes this."""
    verdicts = integrity.get_all_verdicts()
    return (
        tuple(sorted((v["decision_instance_id"], v["integrity_state"], v.get("record_hash")) for v in verdicts)),
        tuple(sorted(integrity.engine.ledger.counts().items())),
    )


_CACHE: dict[tuple, dict[str, Any]] = {}


def replay_snapshots(session_id: str = "f1-2023-las-vegas", n_events: int | None = 9000, pins: tuple[int, ...] = (2,)) -> dict[str, Any]:
    key = (session_id, n_events, pins)
    if key not in _CACHE:
        _CACHE[key] = asyncio.run(_replay_snapshots(session_id, n_events, pins))
    return _CACHE[key]
