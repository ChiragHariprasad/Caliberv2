"""Bounded in-memory execution/thread store and the append-only JSONL audit log (Phase 8.4).

The audit holds structured execution records only: no prompts, no secrets, no model text beyond the validated answer
status. The question text is logged only when PULSE_ANALYST_LOG_PROMPTS is true; otherwise its hash and length.
"""
from __future__ import annotations

import hashlib
import json
import time
import uuid
from collections import OrderedDict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from pulse.analyst.engine.protocol import ExecutionRecord

MAX_EXECUTIONS = 200
TTL_S = 24 * 3600
MAX_THREADS = 100
MAX_TURNS = 50


@dataclass
class Thread:
    session_id: str
    run_id: str
    thread_id: str = field(default_factory=lambda: "thr-" + uuid.uuid4().hex[:12])
    created_at: float = field(default_factory=time.time)
    executions: list[str] = field(default_factory=list)
    turns: list[Any] = field(default_factory=list)  # conversation.thread.TurnState, one per finished execution (≤ MAX_TURNS)
    stale_reason: str | None = None

    def public(self) -> dict[str, Any]:
        return {"thread_id": self.thread_id, "session_id": self.session_id, "run_id": self.run_id, "created_at": self.created_at,
                "executions": list(self.executions), "turns": len(self.executions), "stale_reason": self.stale_reason}


class _Bounded(OrderedDict):
    """Insertion-ordered map with a size cap and a TTL; the oldest entries go first."""

    def __init__(self, cap: int, ttl_s: float, clock=time.time) -> None:
        super().__init__()
        self.cap, self.ttl_s, self.clock = cap, ttl_s, clock
        self.born: dict[str, float] = {}

    def put(self, key: str, value: Any) -> None:
        self[key] = value
        self.born[key] = self.clock()
        self.prune()

    def get_live(self, key: str) -> Any | None:
        self.prune()
        return self.get(key)

    def prune(self) -> None:
        now = self.clock()
        for k in [k for k, t in self.born.items() if now - t > self.ttl_s]:
            self.pop(k, None)
            self.born.pop(k, None)
        if len(self) > self.cap:  # oldest first, skipping entries that are still live (a running execution)
            for k in [k for k, v in self.items() if not getattr(v, "live", False)][: len(self) - self.cap]:
                self.pop(k, None)
                self.born.pop(k, None)


class ExecutionStore:
    def __init__(self, cap: int = MAX_EXECUTIONS, ttl_s: float = TTL_S, clock=time.time) -> None:
        self.executions = _Bounded(cap, ttl_s, clock)
        self.threads = _Bounded(MAX_THREADS, ttl_s, clock)

    def add(self, record: ExecutionRecord) -> None:
        self.executions.put(record.execution_id, record)

    def get(self, execution_id: str) -> ExecutionRecord | None:
        return self.executions.get_live(execution_id)

    def new_thread(self, session_id: str, run_id: str) -> Thread:
        t = Thread(session_id=session_id, run_id=run_id)
        self.threads.put(t.thread_id, t)
        return t

    def thread(self, thread_id: str) -> Thread | None:
        return self.threads.get_live(thread_id)


class AuditLog:
    """Rotating append-only JSONL. One line per finished execution."""

    def __init__(self, directory: str | Path, max_bytes: int = 5_000_000, keep: int = 5, log_prompts: bool = False) -> None:
        self.dir = Path(directory)
        self.max_bytes, self.keep, self.log_prompts = max_bytes, keep, log_prompts

    @property
    def path(self) -> Path:
        return self.dir / "executions.jsonl"

    def write(self, record: ExecutionRecord, question: str) -> None:
        self.dir.mkdir(parents=True, exist_ok=True)
        if self.path.exists() and self.path.stat().st_size > self.max_bytes:
            self._rotate()
        row = record.public(include_answer=False)
        row["question"] = question if self.log_prompts else None
        row["question_sha256"] = hashlib.sha256(question.encode()).hexdigest()[:16]
        row["question_chars"] = len(question)
        a = record.answer
        row["answer"] = None if a is None else {
            "status": a.status, "confidence_label": a.confidence_label.value, "claim_count": len(a.claims),
            "evidence_refs": sorted({r for c in a.claims for r in c.evidence_refs})[:100], "fallback_reason": a.fallback_reason}
        row["tool_calls"] = [{k: c.get(k) for k in ("step_id", "tool_id", "ok", "error_code", "cached", "latency_ms")} for c in record.tool_calls]
        with self.path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(row, default=str, separators=(",", ":")) + "\n")

    def _rotate(self) -> None:
        for i in range(self.keep - 1, 0, -1):
            src = self.dir / f"executions.{i}.jsonl"
            if src.exists():
                src.replace(self.dir / f"executions.{i + 1}.jsonl")
        self.path.replace(self.dir / "executions.1.jsonl")
        (self.dir / f"executions.{self.keep + 1}.jsonl").unlink(missing_ok=True)
