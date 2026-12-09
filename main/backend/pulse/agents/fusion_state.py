"""Fusion state: scope-indexed SIA alert store with explicit lifecycle (Phase 2).

Primary key: (session_id, contract_id, scope_key) where scope_key is the canonical, fully-qualified
decision scope (session/driver/lap/sector...). Scope is never collapsed to driver or session.
Secondary index: (session_id, driver_id) -> keys, so lookups cost O(alerts for that driver).

Lifecycle: ACTIVE until its session is closed (then CLOSED). ACTIVE alerts are never evicted;
only CLOSED sessions beyond `n_closed_sessions` are evicted. Supersession happens only for the
same key with a strictly later revision.
"""
from __future__ import annotations

import functools

from collections import OrderedDict, deque
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from typing import Any

ScopeKey = tuple[tuple[str, str], ...]
AlertKey = tuple[str, str, ScopeKey]

K_HISTORY = 8
N_CLOSED_SESSIONS = 3


def canonical_scope(scope: Mapping[str, Any] | None) -> ScopeKey:
    if not isinstance(scope, Mapping):
        return ()
    return tuple(sorted((str(k), canonical_lap(v) if k == "lap_number" else str(v)) for k, v in scope.items() if v is not None))


def canonical_lap(v: Any) -> str:
    """12, 12.0 and "12.0" are the same lap; SIA serialises payload laps with str()."""
    try:
        f = float(v)
    except (TypeError, ValueError):
        return str(v)
    return str(int(f)) if f.is_integer() else str(v)


@dataclass
class AlertEntry:
    key: AlertKey
    latest: dict[str, Any]
    history: deque[dict[str, Any]] = field(default_factory=lambda: deque(maxlen=K_HISTORY))
    revision_count: int = 1
    state: str = "ACTIVE"

    @property
    def scope(self) -> dict[str, str]:
        return dict(self.key[2])

    @property
    def contract_id(self) -> str:
        return self.key[1]


@dataclass(frozen=True)
class Dependency:
    """What an assessment depends on: contracts, a driver, and optionally the laps it was built from."""
    session_id: str
    driver_id: str | None
    contracts: frozenset[str]
    laps: frozenset[str] | None = None  # None = any lap of this driver in the session

    def covered_by(self, scope: Mapping[str, str]) -> bool:
        """An alert applies iff its scope covers this dependency (equal or broader, never sibling)."""
        if scope.get("session_id") not in (None, self.session_id):
            return False
        drv = scope.get("driver_id")
        if drv is not None and drv != self.driver_id:
            return False
        lap = scope.get("lap_number")
        if lap is not None and self.laps is not None and lap not in self.laps:
            return False
        return True


@functools.lru_cache(maxsize=1)
def _runtime_contract_ids() -> frozenset[str]:
    from pulse.integrity.contracts import get_default_contracts

    return frozenset(c["contract_id"] for c in get_default_contracts())


class AlertIndex:
    def __init__(self, *, k_history: int = K_HISTORY, n_closed_sessions: int = N_CLOSED_SESSIONS) -> None:
        self.k_history = k_history
        self.n_closed_sessions = n_closed_sessions
        self._entries: dict[AlertKey, AlertEntry] = {}
        self._by_driver: dict[tuple[str, str | None], set[AlertKey]] = {}
        self._by_lap: dict[tuple[str, str | None, str | None], set[AlertKey]] = {}
        self._closed_sessions: OrderedDict[str, None] = OrderedDict()

    def __len__(self) -> int:
        return len(self._entries)

    def clear(self) -> None:
        self._entries.clear()
        self._by_driver.clear()
        self._by_lap.clear()
        self._closed_sessions.clear()

    def upsert(self, session_id: str, contract_id: str, scope: Mapping[str, Any] | None,
               revision: int, alert: dict[str, Any]) -> bool:
        """Insert or supersede. Returns False for a stale/equal revision of the same key."""
        skey = canonical_scope(scope)
        key: AlertKey = (session_id, contract_id, skey)
        entry = self._entries.get(key)
        if entry is not None:
            if revision <= entry.latest["revision"]:
                return False
            entry.history.append(entry.latest)
            entry.latest = {**alert, "revision": revision}
            entry.revision_count += 1
            if entry.state == "CLOSED":
                entry.state = "ACTIVE"
            return True
        self._entries[key] = AlertEntry(key=key, latest={**alert, "revision": revision},
                                        history=deque(maxlen=self.k_history))
        sd = dict(skey)
        self._by_driver.setdefault((session_id, sd.get("driver_id")), set()).add(key)
        self._by_lap.setdefault((session_id, sd.get("driver_id"), sd.get("lap_number")), set()).add(key)
        self._closed_sessions.pop(session_id, None)
        return True

    def get(self, session_id: str, contract_id: str, scope: Mapping[str, Any] | None) -> AlertEntry | None:
        return self._entries.get((session_id, contract_id, canonical_scope(scope)))

    def applicable(self, dep: Dependency) -> list[AlertEntry]:
        """Alerts whose contract is a dependency and whose scope covers the dependency."""
        keys: Iterable[AlertKey]
        if dep.laps is None:
            keys = self._by_driver.get((dep.session_id, dep.driver_id), set()) | self._by_driver.get((dep.session_id, None), set())
        else:  # O(laps in the dependency), independent of how many other laps the driver has
            keys = set()
            for drv in {dep.driver_id, None}:
                for lap in (*dep.laps, None):
                    keys |= self._by_lap.get((dep.session_id, drv, lap), set())
        out = []
        for key in keys:
            entry = self._entries[key]
            # An alert whose contract Fusion has no dependency mapping for (undeclared, or not a runtime contract)
            # cannot be shown irrelevant: fail closed for any contract-dependent assessment.
            relevant = entry.contract_id in dep.contracts or (bool(dep.contracts) and entry.contract_id not in _runtime_contract_ids())
            if relevant and dep.covered_by(entry.scope):
                out.append(entry)
        return out

    def close_session(self, session_id: str) -> int:
        """Mark a session's alerts CLOSED and evict CLOSED sessions beyond retention. Returns evicted count."""
        for key in self._session_keys(session_id):
            self._entries[key].state = "CLOSED"
        self._closed_sessions.pop(session_id, None)
        self._closed_sessions[session_id] = None
        evicted = 0
        while len(self._closed_sessions) > self.n_closed_sessions:
            old, _ = self._closed_sessions.popitem(last=False)
            for key in self._session_keys(old):
                if self._entries[key].state == "CLOSED":
                    del self._entries[key]
                    evicted += 1
            for index in (self._by_driver, self._by_lap):
                for idx in [k for k in index if k[0] == old]:
                    index[idx] = {k for k in index[idx] if k in self._entries}
                    if not index[idx]:
                        del index[idx]
        return evicted

    def _session_keys(self, session_id: str) -> list[AlertKey]:
        return [k for idx, keys in self._by_driver.items() if idx[0] == session_id for k in keys]

    def stats(self) -> dict[str, int]:
        active = sum(1 for e in self._entries.values() if e.state == "ACTIVE")
        return {"alerts": len(self._entries), "active": active, "closed": len(self._entries) - active,
                "closed_sessions_retained": len(self._closed_sessions)}
