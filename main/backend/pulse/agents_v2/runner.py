"""Runs the agents graph off the hot path, on meaningful events only.

Triggers:
- SC / VSC / red flag: the pit-window findings agent 04 emits for every running driver at a
  neutralisation share one trigger event; after a short debounce they become ONE batched graph run
  (one LLM call per node for all drivers, not one per driver).
- Pace anomaly: a PACE_OUTLIER_SLOW finding for a driver under green, at most once per driver every
  `pace_cooldown_laps` laps and `max_pace_runs` per session.

Never blocks the pipeline: runs are asyncio tasks, every failure is logged and recorded on the run.
While publishing is suppressed (seek reconstruction, Kafka startup rebuild) runs use the record
store only and never touch the network (deterministic replay).
"""
from __future__ import annotations

import asyncio
import json
import logging
import time
from collections import OrderedDict
from pathlib import Path
from typing import Any

from langgraph.types import Command

from pulse.agents_v2.graph import build_graph, output_hash
from pulse.agents_v2.state import GraphState, RaceControlParse
from pulse.agents_v2.tools import RaceTools
from pulse.contracts import Finding
from pulse.llm.client import LLMUnavailable, model_small

logger = logging.getLogger("pulse.agents_v2.runner")


def _replay_only(llm: Any) -> Any:
    """A view of the client that reads the record store only (same store and stats)."""
    if llm is None:
        return None
    view = object.__new__(type(llm))
    view.__dict__.update(llm.__dict__)
    view.mode = "replay"
    return view


class AgentsV2Runner:
    def __init__(self, *, store: Any, tyre_agent: Any, integrity_agent: Any, fusion: Any, llm: Any,
                 approvals_path: str | Path, debounce_s: float = 1.0, max_runs: int = 100,
                 pace_cooldown_laps: int = 10, max_pace_runs: int = 10) -> None:
        self.store, self.tyre, self.integrity, self.fusion, self.llm = store, tyre_agent, integrity_agent, fusion, llm
        self.approvals_path = Path(approvals_path)
        self.debounce_s = debounce_s
        self.max_runs = max_runs
        self.pace_cooldown_laps = pace_cooldown_laps
        self.max_pace_runs = max_pace_runs
        self.runs: OrderedDict[str, dict[str, Any]] = OrderedDict()
        self._graphs: dict[str, Any] = {}
        self._pending: dict[tuple[str, str], dict[int, Finding]] = {}
        self._pending_offline: dict[tuple[str, str], bool] = {}
        self._tasks: set[asyncio.Task] = set()
        self._pace_last: dict[tuple[str, int], int] = {}
        self._pace_runs: dict[str, int] = {}
        self.enabled = True

    def reset(self) -> None:
        for t in list(self._tasks):
            t.cancel()
        self._tasks.clear()
        self._pending.clear()
        self._pending_offline.clear()
        self._pace_last.clear()
        self._pace_runs.clear()

    # ------------------------------------------------------------------ triggers
    async def on_finding(self, finding: Finding) -> None:
        if not self.enabled:
            return
        from pulse.stream.bus import _transport_suppressed

        if finding.finding_type == "RACE_EVENT_LIFECYCLE" and "RCM_NOTICE" in finding.reason_codes:
            offline = _transport_suppressed.get() or getattr(getattr(self.store, "projector", None), "data_mode", None) == "REPLAY"
            self._spawn(self._interpret_notice(finding, offline))
            return
        if finding.subject.driver_number is None:
            return
        offline = _transport_suppressed.get()
        sid, dn = finding.session_id, finding.subject.driver_number
        # A finding from a later event closes every open batch: agent 04 emits the whole field's
        # pit-window findings while processing ONE event, so the batch is complete by then.
        for k in [k for k in self._pending if k != (sid, finding.trigger_event_id)]:
            self._flush(k)
        if finding.finding_type == "PIT_WINDOW_OPPORTUNITY":
            key = (sid, finding.trigger_event_id or finding.finding_id)
            first = key not in self._pending
            self._pending.setdefault(key, {})[dn] = finding
            self._pending_offline[key] = offline
            if first and not offline:
                self._spawn(self._flush_after(key))  # live: also close the batch after a quiet period
        elif finding.finding_type == "PACE_DEVIATION" and finding.result.get("classification") == "PACE_OUTLIER_SLOW" \
                and not finding.result.get("neutralisation_active"):
            lap = finding.result.get("lap_number")
            if not isinstance(lap, int) or self._pace_runs.get(sid, 0) >= self.max_pace_runs:
                return
            last = self._pace_last.get((sid, dn))
            if last is not None and lap - last < self.pace_cooldown_laps:
                return
            self._pace_last[(sid, dn)] = lap
            self._pace_runs[sid] = self._pace_runs.get(sid, 0) + 1
            trigger = self._trigger("PACE_ANOMALY", finding, sid, {dn: finding}, lap)
            self._spawn(self.run(trigger, "GREEN", offline=offline))

    async def _interpret_notice(self, finding: Finding, offline: bool) -> None:
        trace_id = f"notice-{finding.session_id}-{finding.finding_id}"
        llm = _replay_only(self.llm) if offline else self.llm
        record: dict[str, Any] = {"trace_id": trace_id, "llm_mode": getattr(llm, "mode", "off"),
                  "status": "DONE", "decisions": [], "interpretation_proposal": None}
        self._remember(trace_id, record)
        if llm is None:
            return
        try:
            result = await llm.structured(model=model_small(),
                system="Classify the race-control notice as an advisory only; cite the supplied finding ID.",
                user_payload={"notice": finding.result.get("title", ""), "finding_id": finding.finding_id},
                output=RaceControlParse)
            parsed = result.output
            if parsed.cited_ids and set(parsed.cited_ids) == {finding.finding_id}:
                record["interpretation_proposal"] = parsed.model_dump(mode="json")
        except LLMUnavailable as exc:
            record["unavailable_reason"] = exc.reason

    def _spawn(self, coro: Any) -> None:
        task = asyncio.create_task(coro)
        self._tasks.add(task)
        task.add_done_callback(self._tasks.discard)

    def _trigger(self, kind: str, finding: Finding, sid: str, by_driver: dict[int, Finding], lap: Any) -> dict[str, Any]:
        assessments = {}
        for d in by_driver:
            head = getattr(self.fusion, "_chain_heads", {}).get((sid, d, "STRATEGY"))
            assessments[str(d)] = [head.assessment_id, str(head.status)] if head else [None, None]
        return {"type": kind, "event_id": finding.trigger_event_id, "finding_id": finding.finding_id,
                "session_id": sid, "lap": lap, "drivers": sorted(by_driver),
                "pit_findings": {str(d): f.finding_id for d, f in by_driver.items() if f.finding_type == "PIT_WINDOW_OPPORTUNITY"},
                "assessments": assessments}

    async def _flush_after(self, key: tuple[str, str]) -> None:
        await asyncio.sleep(self.debounce_s)
        self._flush(key)

    def _flush(self, key: tuple[str, str]) -> None:
        by_driver = self._pending.pop(key, None)
        offline = self._pending_offline.pop(key, False)
        if by_driver:
            self._spawn(self._neutralisation_run(key, by_driver, offline))

    async def _neutralisation_run(self, key: tuple[str, str], by_driver: dict[int, Finding], offline: bool) -> None:
        first = next(iter(by_driver.values()))
        mode = str(first.result.get("neutralisation_mode") or "VSC")
        lap = max((self.tyre.session_current_lap.get(key[0]) or 0), 0) or None
        await self.run(self._trigger(f"{mode}_DEPLOYED", first, key[0], by_driver, lap), mode, offline=offline)

    # ------------------------------------------------------------------ runs
    async def run(self, trigger: dict[str, Any], condition: str, *, offline: bool = False,
                  use_llm: bool = True, use_skeptic: bool = True, require_approval: bool = True) -> dict[str, Any]:
        sid = trigger["session_id"]
        trace_id = f"agv2-{sid}-{trigger.get('event_id') or trigger.get('finding_id')}-{trigger['type']}".replace(" ", "")
        llm = _replay_only(self.llm) if offline else self.llm
        tools = RaceTools(store=self.store, tyre_agent=self.tyre, integrity_agent=self.integrity, session_id=sid)
        graph = build_graph(tools, llm)
        self._graphs[trace_id] = graph
        t0 = time.perf_counter()
        record: dict[str, Any] = {"trace_id": trace_id, "trigger": trigger, "condition": condition,
                                  "llm_mode": getattr(llm, "mode", "off") if llm else "off", "status": "RUNNING"}
        self._remember(trace_id, record)
        try:
            state = GraphState(trace_id=trace_id, session_id=sid, trigger=trigger, condition=condition,
                               use_llm=use_llm and llm is not None, use_skeptic=use_skeptic,
                               require_approval=require_approval)
            out = await graph.ainvoke(state, {"configurable": {"thread_id": trace_id}})
            self._finish(record, out, t0)
        except Exception as e:  # never let an agents failure reach the pipeline; it is recorded
            logger.error("Agents v2 run %s failed: %s", trace_id, e, exc_info=True)
            record.update(status="FAILED", error=f"{type(e).__name__}: {e}")
        for line in record.get("node_log", []):
            logger.info(line)
        return record

    def _finish(self, record: dict[str, Any], out: dict[str, Any], t0: float) -> None:
        state = {k: (v.model_dump(mode="json") if hasattr(v, "model_dump") else
                     [x.model_dump(mode="json") if hasattr(x, "model_dump") else x for x in v] if isinstance(v, list) else v)
                 for k, v in out.items() if k != "__interrupt__"}
        record.update(state)
        record["status"] = "AWAITING_APPROVAL" if out.get("__interrupt__") else "DONE"
        record["duration_ms"] = round((time.perf_counter() - t0) * 1000, 1)
        record["output_hash"] = output_hash(state)
        record["llm_status"] = self.llm.status() if self.llm is not None else {"mode": "off", "degraded": True}
        record["degraded"] = bool(record["llm_status"].get("degraded")) or not str(state.get("proposal_source", "")).startswith("LLM")

    def _remember(self, trace_id: str, record: dict[str, Any]) -> None:
        self.runs[trace_id] = record
        while len(self.runs) > self.max_runs:
            old, _ = self.runs.popitem(last=False)
            self._graphs.pop(old, None)

    async def decide(self, trace_id: str, *, approve: list[int], reject: list[int], feedback: str = "",
                     actor: str = "operator") -> dict[str, Any]:
        """Human approval: resume the interrupted graph and store the decision (append-only JSONL)."""
        record = self.runs.get(trace_id)
        graph = self._graphs.get(trace_id)
        if record is None or graph is None or record.get("status") != "AWAITING_APPROVAL":
            raise KeyError(trace_id)
        answer = {"approve": approve, "reject": reject, "feedback": feedback, "actor": actor, "at": time.time()}
        t0 = time.perf_counter()
        out = await graph.ainvoke(Command(resume=answer), {"configurable": {"thread_id": trace_id}})
        self._finish(record, out, t0)
        self.approvals_path.parent.mkdir(parents=True, exist_ok=True)
        with self.approvals_path.open("a", encoding="utf-8", newline="\n") as fh:
            fh.write(json.dumps({"trace_id": trace_id, **answer,
                                 "decisions": record.get("decisions")}, default=str) + "\n")
        return record

    def status(self) -> dict[str, Any]:
        counts: dict[str, int] = {}
        for r in self.runs.values():
            counts[r["status"]] = counts.get(r["status"], 0) + 1
        return {"runs": counts, "llm": self.llm.status() if self.llm is not None else {"mode": "off", "degraded": True}}

    async def drain(self) -> None:
        for k in list(self._pending):
            self._flush(k)
        while self._tasks:
            await asyncio.gather(*list(self._tasks), return_exceptions=True)


__all__ = ["AgentsV2Runner"]
