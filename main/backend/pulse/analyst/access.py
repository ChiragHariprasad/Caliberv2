"""The single read-only boundary between the Race Analyst and deterministic PULSE/SIA state.

Every method returns a deep copy (or JSON-mode dump) of authoritative state. No mutator, ledger handle,
WAL, filesystem path or network client is reachable from here.
"""
from __future__ import annotations

import copy
from typing import Any


STORE_READS = frozenset({"current_session_id", "current_run_id", "processed_events_count", "get_session", "get_drivers",
                         "get_driver_telemetry", "get_official_notices", "findings", "assessment_history"})
INTEGRITY_READS = frozenset({"get_all_verdicts", "get_verdict_as_of", "explain_verdict", "get_summary", "verify_chains",
                             "get_contracts"})


class ReadOnlyView:
    """Exposes only allowlisted read attributes of a PULSE/SIA object; collections come back as tuples, so even code
    inside pulse.analyst that reaches past AnalystDataAccess cannot call a mutator or append to live state."""
    __slots__ = ("_target", "_allowed")

    def __init__(self, target: Any, allowed: frozenset[str]) -> None:
        object.__setattr__(self, "_target", target)
        object.__setattr__(self, "_allowed", allowed)

    def __getattr__(self, name: str) -> Any:
        if name not in object.__getattribute__(self, "_allowed"):
            raise AttributeError(f"read-only analyst view: {name!r} is not readable")
        value = getattr(object.__getattribute__(self, "_target"), name)
        return tuple(value) if isinstance(value, (list, set)) or type(value).__name__ == "deque" else value

    def __setattr__(self, name: str, value: Any) -> None:
        raise AttributeError("read-only analyst view")

    __delattr__ = __setattr__


class AnalystDataAccess:
    __slots__ = ("_store", "_integrity")

    def __init__(self, store: Any, integrity_agent: Any | None) -> None:
        self._store = ReadOnlyView(store, STORE_READS)
        self._integrity = ReadOnlyView(integrity_agent, INTEGRITY_READS) if integrity_agent is not None else None

    # --- run / session -------------------------------------------------
    def session_id(self) -> str:
        return str(self._store.current_session_id)

    def run_id(self) -> str:
        return str(self._store.current_run_id)

    def sequence(self) -> int:
        return int(self._store.processed_events_count)

    def session(self) -> dict[str, Any]:
        return copy.deepcopy(self._store.get_session())

    def session_metadata(self) -> dict[str, Any] | None:
        from pulse.sessions.registry import get_session_by_id

        meta = get_session_by_id(self.session_id())
        return meta.model_dump(mode="json") if meta else None

    def drivers(self) -> list[dict[str, Any]]:
        return copy.deepcopy(self._store.get_drivers())

    def latest_telemetry(self, driver_number: int) -> dict[str, Any] | None:
        return copy.deepcopy(self._store.get_driver_telemetry(driver_number))

    def notices(self) -> list[dict[str, Any]]:
        return copy.deepcopy(self._store.get_official_notices())

    # --- agent outputs -------------------------------------------------
    def findings(self) -> list[dict[str, Any]]:
        sid = self.session_id()
        return [f.model_dump(mode="json") for f in self._store.findings if f.session_id == sid]

    def assessment_history(self) -> list[dict[str, Any]]:
        sid = self.session_id()
        return [a.model_dump(mode="json") for a in self._store.assessment_history if a.session_id == sid]

    # --- SIA (read-only methods of IntegrityAgent only) ----------------
    def verdicts(self) -> list[dict[str, Any]]:
        return copy.deepcopy(self._integrity.get_all_verdicts()) if self._integrity else []

    def verdict_as_of(self, instance_id: str, knowledge_time: str) -> dict[str, Any] | None:
        return copy.deepcopy(self._integrity.get_verdict_as_of(instance_id, knowledge_time)) if self._integrity else None

    def explain_verdict(self, instance_id: str) -> str | None:
        return self._integrity.explain_verdict(instance_id) if self._integrity else None

    def integrity_summary(self) -> dict[str, Any]:
        return copy.deepcopy(self._integrity.get_summary()) if self._integrity else {}

    def verify_chains(self) -> dict[str, str]:
        return dict(self._integrity.verify_chains()) if self._integrity else {}

    def contracts(self) -> list[dict[str, Any]]:
        return copy.deepcopy(self._integrity.get_contracts()) if self._integrity else []
