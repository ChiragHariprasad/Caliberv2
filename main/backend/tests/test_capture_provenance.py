"""Phase 1 (CH-01): capture provenance must be honest at load time."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from pulse.contracts import Interpretation
from pulse.replay.provenance import CaptureProvenanceError, validate_capture_provenance

LEGACY_FIA_CLAIM = {
    "event_id": "evt-legacy-1",
    "event_type": "LAP_COMPLETED",
    "schema_version": 1,
    "source": {
        "provider": "FIA_OFFICIAL_TIMING",
        "adapter": "high_frequency_track_adapter",
        "source_record_id": "rec-1",
        "capture_id": "legacy",
        "licence_reference": "FIA-F1-DATA-ACQUISITION-V1",
    },
    "run": {"run_id": "run-legacy", "session_instance_id": "legacy", "mode": "REPLAY"},
    "session": {"season": 2023, "meeting_id": "legacy", "session_id": "legacy", "session_type": "RACE"},
    "time": {
        "event_time_utc": "2023-07-09T14:01:50+00:00",
        "session_elapsed_ms": 110000,
        "ingest_time_utc": "2023-07-09T14:01:50+00:00",
        "time_domain": "EVENT_TIME",
    },
    "subject": {"driver_number": 1, "segment_id": None},
    "payload": {"lap": 2, "last_lap_seconds": 110},
    "quality": {"interpretation": "OBSERVED", "completeness": "COMPLETE", "missing_fields": [], "unit_validation": "PASSED"},
}


def _env(**changes):
    raw = json.loads(json.dumps(LEGACY_FIA_CLAIM))
    for dotted, value in changes.items():
        node = raw
        *path, leaf = dotted.split(".")
        for p in path:
            node = node[p]
        node[leaf] = value
    return raw


def test_simulated_interpretation_exists() -> None:
    assert Interpretation.SIMULATED == "SIMULATED"


def test_rejects_fabricated_official_fia_claim() -> None:
    with pytest.raises(CaptureProvenanceError, match="FIA_OFFICIAL_TIMING"):
        validate_capture_provenance([_env()], data_regime="PUBLIC")


def test_rejects_simulator_output_labelled_observed() -> None:
    sim = _env(**{"source.provider": "CALIBRE_SIM", "source.licence_reference": None})
    with pytest.raises(CaptureProvenanceError, match="SIMULATED"):
        validate_capture_provenance([sim], data_regime="PUBLIC")


def test_rejects_observed_in_synthetic_regime() -> None:
    real = _env(**{"source.provider": "OPENF1", "source.licence_reference": None})
    with pytest.raises(CaptureProvenanceError, match="SYNTHETIC"):
        validate_capture_provenance([real], data_regime="SYNTHETIC")


def test_accepts_honest_mix() -> None:
    real = _env(**{"source.provider": "OPENF1", "source.licence_reference": None})
    sim = _env(**{
        "event_id": "evt-sim-1",
        "source.provider": "CALIBRE_SIM",
        "source.licence_reference": None,
        "quality.interpretation": "SIMULATED",
    })
    validate_capture_provenance([real, sim], data_regime="PUBLIC")


def test_loader_refuses_legacy_capture(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A capture claiming FIA official timing must fail to load instead of being silently relabelled."""
    from pulse.replay import controller as ctl
    from pulse.sessions.registry import SessionMetadata

    cap = tmp_path / "captures" / "legacy-cap"
    cap.mkdir(parents=True)
    (cap / "envelopes.jsonl").write_text(json.dumps(LEGACY_FIA_CLAIM) + "\n", encoding="utf-8")
    meta = SessionMetadata(
        session_id="legacy-cap", season=2023, grand_prix_name="Legacy", circuit_id="silverstone",
        session_type="RACE", capture_id="legacy-cap", source_provenance="TEST",
        availability_status="AVAILABLE_HISTORICAL", data_regime="PUBLIC",
    )
    monkeypatch.setattr(ctl, "get_session_by_id", lambda sid: meta)
    monkeypatch.setattr(ctl, "_capture_search_roots", lambda: [tmp_path / "captures"])
    rc = ctl.ReplayController.__new__(ctl.ReplayController)
    rc.envelopes = []
    with pytest.raises(CaptureProvenanceError):
        rc._load_session_envelopes("legacy-cap")


def test_built_captures_pass_provenance_validation() -> None:
    """Every capture present on disk loads without dishonest labels (skips none silently)."""
    root = Path(__file__).resolve().parents[3] / "captures"
    files = sorted(root.glob("*/envelopes.jsonl"))
    assert files, "no captures built: run python main/scripts/build_captures.py"
    for f in files:
        manifest = json.loads((f.parent / "capture_manifest.json").read_text(encoding="utf-8"))
        with open(f, encoding="utf-8") as fh:
            rows = [json.loads(line) for line in fh if line.strip()]
        validate_capture_provenance(rows, data_regime=manifest["data_regime"])
        sim = [r for r in rows if r["source"]["provider"] == "CALIBRE_SIM"]
        assert all(r["quality"]["interpretation"] == "SIMULATED" for r in sim)
        assert all(r["time"]["session_elapsed_ms"] >= 0 for r in rows)
        entries = next(r["payload"]["entries"] for r in rows if r["event_type"] == "SESSION_ENTRY_LIST")
        assert all(isinstance(e["position"], int) for e in entries)


def test_simulated_evidence_is_never_graded_healthy() -> None:
    from pulse.contracts import EventEnvelope
    from pulse.integrity.bridge import _provider_to_origin, quality_grade
    from sia_core import IntegrityState

    sim = EventEnvelope.model_validate(_env(**{
        "source.provider": "CALIBRE_SIM", "source.licence_reference": None, "quality.interpretation": "SIMULATED",
    }))
    assert quality_grade(sim) == IntegrityState.SUSPECT
    assert _provider_to_origin("CALIBRE_SIM") == "CALIBRE_SIM"
    assert _provider_to_origin("OPENF1") == "OPENF1"
