"""Execution lifecycle state machine (Phase 8.1). Only the listed transitions are legal."""
from __future__ import annotations

from enum import Enum


class State(str, Enum):
    RECEIVED = "RECEIVED"
    INTERPRETING = "INTERPRETING"
    PLANNING = "PLANNING"
    EXECUTING = "EXECUTING"
    REVIEWING = "REVIEWING"
    REPLANNING = "REPLANNING"
    VALIDATING = "VALIDATING"
    COMPLETED = "COMPLETED"
    ABSTAINED = "ABSTAINED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


TERMINAL = frozenset({State.COMPLETED, State.ABSTAINED, State.FAILED, State.CANCELLED})

_EDGES: dict[State, frozenset[State]] = {
    State.RECEIVED: frozenset({State.INTERPRETING}),
    State.INTERPRETING: frozenset({State.PLANNING, State.ABSTAINED}),
    State.PLANNING: frozenset({State.EXECUTING, State.ABSTAINED}),
    State.EXECUTING: frozenset({State.REVIEWING}),
    State.REVIEWING: frozenset({State.VALIDATING, State.REPLANNING, State.ABSTAINED}),
    State.REPLANNING: frozenset({State.EXECUTING, State.ABSTAINED}),
    State.VALIDATING: frozenset({State.COMPLETED, State.ABSTAINED}),
}


class IllegalTransition(Exception):
    pass


def allowed(src: State, dst: State) -> bool:
    if src in TERMINAL:
        return False
    return dst in _EDGES.get(src, frozenset()) or dst in {State.FAILED, State.CANCELLED}


class Lifecycle:
    def __init__(self, on_change=None) -> None:
        self.state = State.RECEIVED
        self.history: list[str] = [State.RECEIVED.value]
        self._on_change = on_change

    def to(self, dst: State) -> None:
        if not allowed(self.state, dst):
            raise IllegalTransition(f"{self.state.value} -> {dst.value}")
        self.state = dst
        self.history.append(dst.value)
        if self._on_change:
            self._on_change(dst)

    @property
    def terminal(self) -> bool:
        return self.state in TERMINAL
