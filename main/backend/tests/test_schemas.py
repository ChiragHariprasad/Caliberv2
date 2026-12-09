"""Phase 3 (K9): committed JSON Schemas match the models and accept real records."""
from __future__ import annotations

import importlib.util
import json
from datetime import UTC, datetime
from pathlib import Path

import jsonschema
import pytest

ROOT = Path(__file__).resolve().parents[3]
SCHEMAS = ROOT / "main" / "schemas"
_spec = importlib.util.spec_from_file_location("export_schemas", ROOT / "main" / "scripts" / "export_schemas.py")
export_schemas = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(export_schemas)


def _load(name: str) -> dict:
    return json.loads((SCHEMAS / name).read_text(encoding="utf-8"))


def test_committed_schemas_match_the_models() -> None:
    for fname, s in export_schemas.schemas().items():
        assert (SCHEMAS / fname).read_text(encoding="utf-8") == export_schemas.render(s), (
            f"{fname} is stale: run python main/scripts/export_schemas.py")


def test_real_capture_envelopes_validate() -> None:
    cap = ROOT / "captures" / "f1-2023-silverstone-race" / "envelopes.jsonl"
    if not cap.exists():
        pytest.skip("capture not built")
    validator = jsonschema.Draft202012Validator(_load("event_envelope.v1.json"))
    seen = set()
    with cap.open(encoding="utf-8") as fh:
        for line in fh:
            row = json.loads(line)
            if row["event_type"] in seen:
                continue
            seen.add(row["event_type"])
            validator.validate(row)
    assert len(seen) >= 10


def test_findings_and_assessments_validate_and_bad_ones_do_not() -> None:
    from pulse.contracts import Assessment, Finding, Forecast, Impact, Interpretation, Subject

    now = datetime.now(UTC)
    f = Finding(finding_id="f", agent_id="a", finding_type="PACE_DEVIATION", session_id="s", run_id="r",
                subject=Subject(driver_number=44), as_of_event_time=now, interpretation=Interpretation.DERIVED,
                result={"pace_delta_sec": 0.3})
    a = Assessment(assessment_id="x", session_id="s", run_id="r", as_of_event_time=now, trigger={},
                   subject=Subject(driver_number=44), impact=Impact(summary="s", forecast=Forecast()))
    jsonschema.validate(json.loads(f.model_dump_json()), _load("finding.v1.json"))
    jsonschema.validate(json.loads(a.model_dump_json()), _load("assessment.v1.json"))
    bad = json.loads(f.model_dump_json())
    bad["subject"]["driver_number"] = 120
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(bad, _load("finding.v1.json"))
