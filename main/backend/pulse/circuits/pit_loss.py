"""Per-circuit pit-lane loss priors from free history (CH-09).

Built by main/scripts/build_pit_loss_tables.py into data/pit_loss.json. A prior for a race
uses only the other seasons at that circuit, so a replayed race never calibrates itself.
"""
from __future__ import annotations

import json
import statistics
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

TABLE = Path(__file__).resolve().parent / "data" / "pit_loss.json"


@dataclass(frozen=True)
class PitLossPrior:
    circuit_id: str
    seasons: tuple[int, ...]
    green_sec: float
    green_unc_sec: float
    green_n: int


@lru_cache(maxsize=1)
def _table() -> dict:
    return json.loads(TABLE.read_text(encoding="utf-8")) if TABLE.exists() else {"circuits": {}}


def pit_loss_prior(circuit_id: str | None, exclude_season: int | None) -> PitLossPrior | None:
    rows = [r for r in _table()["circuits"].get(circuit_id or "", []) if r["season"] != exclude_season]
    green = [x for r in rows for x in r["green"]]
    if len(green) < 5:
        return None
    med = statistics.median(green)
    mad = statistics.median([abs(x - med) for x in green])
    # The table also lists stops under VSC/SC, but most straddle a regime change (median VSC
    # loss above the green loss at Suzuka), so they are not used as priors.
    return PitLossPrior(
        circuit_id=circuit_id or "",
        seasons=tuple(sorted({r["season"] for r in rows if r["green"]})),
        green_sec=round(med, 2),
        green_unc_sec=round(max(1.4826 * mad, 0.8), 2),
        green_n=len(green),
    )
