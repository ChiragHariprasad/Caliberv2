"""CALIBRE Core package."""

import sys
from pathlib import Path

from .archive import create_bundle, verify_manifest
from .batch import BatchProfile
from .capture_archive import archive_legacy_capture
from .durable import DataRegime, DomainPack, TimeScale, TimeScaleReference, threshold_witness
from .source_pack import SourceOrigin, SourcePack, f1_reference_source_pack

_SIA_ROOT = str(Path(__file__).resolve().parents[1] / "sia_core_v3")
if _SIA_ROOT not in sys.path:
    sys.path.insert(0, _SIA_ROOT)

__all__ = [
    "BatchProfile",
    "DataRegime",
    "DomainPack",
    "SourceOrigin",
    "SourcePack",
    "TimeScale",
    "TimeScaleReference",
    "archive_legacy_capture",
    "create_bundle",
    "threshold_witness",
    "verify_manifest",
    "f1_reference_source_pack",
]
