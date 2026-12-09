"""Import/read-only boundary of the Race Analyst (Phases 5.1, 6.5, 12)."""
from __future__ import annotations

import ast
from pathlib import Path

PULSE = Path(__file__).resolve().parents[1] / "pulse"
LLM_ALLOWED = {PULSE / "analyst" / "engine" / "llm.py"}
# What pulse.analyst may import from PULSE itself: its own packages and read-only registries/config.
PULSE_IMPORT_ALLOWLIST = ("pulse.analyst", "pulse.llm", "pulse.sessions.registry", "pulse.config", "pulse.api.security")
FORBIDDEN_CALLS = {"record_finding", "record_assessment", "record_canonical_event", "admit_atom", "admit_fact", "publish",
                   "register_contract", "open_decision", "evaluate", "switch_session", "reset", "restore_checkpoint",
                   "restore_from_wal", "set_session_id", "load_session_entry_list", "begin_run", "retire_run", "close_session"}
ACCESS_READ_METHODS = {"get_session", "get_drivers", "get_driver_telemetry", "get_official_notices", "get_all_verdicts",
                       "get_verdict_as_of", "explain_verdict", "get_summary", "verify_chains", "get_contracts"}


def _imports(path: Path) -> list[str]:
    out = []
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            out += [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            out.append(node.module)
    return out


def _files(*parts: str) -> list[Path]:
    return sorted((PULSE.joinpath(*parts)).rglob("*.py"))


def test_only_llm_modules_import_pydantic_ai_or_groq():
    offenders = []
    for path in _files():
        in_llm_pkg = PULSE / "llm" in path.parents
        for mod in _imports(path):
            if mod.split(".")[0] in {"pydantic_ai", "groq"} and not (in_llm_pkg or path in LLM_ALLOWED):
                offenders.append(f"{path.relative_to(PULSE)}: {mod}")
    assert offenders == []


def test_analyst_imports_no_mutating_pulse_or_sia_api():
    offenders = []
    for path in _files("analyst"):
        for mod in _imports(path):
            if mod.split(".")[0] in {"sia_core", "calibre_core"}:
                offenders.append(f"{path.name}: {mod}")
            if mod.startswith("pulse.") and not mod.startswith(PULSE_IMPORT_ALLOWLIST):
                offenders.append(f"{path.name}: {mod}")
    assert offenders == []


def test_analyst_never_calls_a_mutating_method_name():
    offenders = []
    for path in _files("analyst"):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr in FORBIDDEN_CALLS:
                offenders.append(f"{path.name}:{node.lineno} .{node.func.attr}()")
    assert offenders == []


def test_access_layer_calls_only_read_methods_on_store_and_integrity():
    tree = ast.parse((PULSE / "analyst" / "access.py").read_text(encoding="utf-8"))
    used = {n.func.attr for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
            and isinstance(n.func.value, ast.Attribute) and n.func.value.attr in {"_store", "_integrity"}}
    assert used <= ACCESS_READ_METHODS, used - ACCESS_READ_METHODS


def test_access_exposes_no_mutator():
    from pulse.analyst.access import AnalystDataAccess

    public = {n for n in dir(AnalystDataAccess) if not n.startswith("_")}
    assert not public & FORBIDDEN_CALLS
    assert all(not n.startswith(("set_", "record_", "admit_", "write", "delete", "update")) for n in public)


def test_pulse_main_imports_without_llm_sdk():
    """The app must import with no LLM SDK installed. Runs in a subprocess: re-importing pulse.main in-process
    leaves a second module object behind for later tests."""
    import subprocess
    import sys

    code = """
import builtins
real = builtins.__import__
def blocked(name, *a, **kw):
    if name.split('.')[0] in {'pydantic_ai', 'groq'}:
        raise ImportError('blocked ' + name)
    return real(name, *a, **kw)
builtins.__import__ = blocked
import os
os.environ['PULSE_LLM_ENABLED'] = 'true'
import pulse.main, pulse.analyst.tools.registry
from pulse.llm.router import LLMRouter
assert pulse.main.create_app() is not None
assert LLMRouter(enabled=True, api_key_present=True).health()['status'] == 'SDK_MISSING'
print('ok')
"""
    out = subprocess.run([sys.executable, "-c", code], cwd=PULSE.parent, capture_output=True, text=True, timeout=120)
    assert out.returncode == 0 and out.stdout.strip().endswith("ok"), out.stderr[-2000:]
