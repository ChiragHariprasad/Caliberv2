"""Load-time provenance checks for replay captures (CH-01).

A capture may mix real observations (OpenF1, FastF1, Jolpica) with simulated channels,
but every envelope must say honestly which one it is.
"""
from __future__ import annotations

from collections.abc import Iterable
from typing import Any

# Provider names that claim a direct official FIA/FOM timing feed. No capture built by
# CALIBRE has such a feed, so any envelope carrying one is a fabricated claim.
OFFICIAL_FEED_CLAIMS = frozenset({
    "FIA_OFFICIAL_TIMING",
    "FIA_OFFICIAL_TIMING_AND_TELEMETRY",
    "JOLPICA_F1_AND_FIA_OFFICIAL",
})
OFFICIAL_LICENCE_CLAIMS = frozenset({"FIA-F1-DATA-ACQUISITION-V1"})
SIMULATOR_PROVIDERS = frozenset({"CALIBRE_SIM", "PULSE_SIMULATOR", "PULSE_SYNTHETIC_SIM"})


class CaptureProvenanceError(ValueError):
    """Raised when a capture's provenance labels contradict what produced the data."""


def _field(env: Any, section: str, key: str) -> Any:
    if isinstance(env, dict):
        return (env.get(section) or {}).get(key)
    return getattr(getattr(env, section), key)


def validate_capture_provenance(envelopes: Iterable[Any], *, data_regime: str) -> None:
    """Raise CaptureProvenanceError on the first envelope whose labels are dishonest.

    Rules:
    1. No envelope may claim an official FIA/FOM feed or licence.
    2. Simulator output must be interpreted as SIMULATED.
    3. A fully synthetic capture (regime SYNTHETIC) may not contain OBSERVED envelopes.
    """
    synthetic = data_regime.upper() == "SYNTHETIC"
    for env in envelopes:
        eid = _field(env, "source", "source_record_id") if not isinstance(env, dict) else env.get("event_id")
        provider = str(_field(env, "source", "provider") or "").upper()
        licence = str(_field(env, "source", "licence_reference") or "")
        interp = str(_field(env, "quality", "interpretation") or "").upper()
        if provider in OFFICIAL_FEED_CLAIMS or licence in OFFICIAL_LICENCE_CLAIMS:
            raise CaptureProvenanceError(
                f"{eid}: claims official feed {provider or licence!r}; rebuild captures with "
                "main/scripts/build_captures.py"
            )
        if provider in SIMULATOR_PROVIDERS and interp != "SIMULATED":
            raise CaptureProvenanceError(f"{eid}: simulator provider {provider} must be SIMULATED, got {interp}")
        if synthetic and interp == "OBSERVED":
            raise CaptureProvenanceError(f"{eid}: OBSERVED envelope inside a SYNTHETIC capture")
