"""Write the JSON Schemas of the Kafka payloads to main/schemas/ (K9). No schema registry.

Usage (repo root): python main/scripts/export_schemas.py          # write
                   python main/scripts/export_schemas.py --check  # exit 1 if the committed files differ

The schemas are generated from the Pydantic models, which stay the source of truth; the committed
files are the contract for anything outside Python (Flink, the frontend, other consumers).
`tests/test_schemas.py` fails if they drift and validates real records against them.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "main" / "backend")]
OUT = ROOT / "main" / "schemas"


def schemas() -> dict[str, dict]:
    from pulse.contracts import Assessment, EventEnvelope, Finding

    out = {}
    for name, model in (("event_envelope", EventEnvelope), ("finding", Finding), ("assessment", Assessment)):
        s = model.model_json_schema()
        s["$schema"] = "https://json-schema.org/draft/2020-12/schema"
        s["$id"] = f"https://calibre.local/schemas/{name}.v1.json"
        out[f"{name}.v1.json"] = s
    return out


def render(s: dict) -> str:
    return json.dumps(s, indent=2, sort_keys=True) + "\n"


def main() -> int:
    check = "--check" in sys.argv
    OUT.mkdir(parents=True, exist_ok=True)
    stale = []
    for fname, s in schemas().items():
        path = OUT / fname
        text = render(s)
        if check:
            if not path.exists() or path.read_text(encoding="utf-8") != text:
                stale.append(fname)
        else:
            path.write_text(text, encoding="utf-8", newline="\n")
    if stale:
        print(f"schemas out of date: {stale}; run python main/scripts/export_schemas.py", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
