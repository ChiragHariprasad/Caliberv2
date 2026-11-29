"""PULSE race intelligence backend."""

import sys
from pathlib import Path

_SIA_ROOT = str(Path(__file__).resolve().parents[2] / "sia_core_v3")
if _SIA_ROOT not in sys.path:
    sys.path.insert(0, _SIA_ROOT)

__version__ = "0.1.0"
