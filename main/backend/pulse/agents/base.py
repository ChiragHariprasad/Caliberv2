from __future__ import annotations

import logging
import math
from abc import ABC, abstractmethod
from collections import Counter, deque
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field

from pulse.contracts import EventEnvelope, Finding
from pulse.stream.bus import PulseEventBus, get_event_bus

logger = logging.getLogger("pulse.agent")


class EventDisposition(str, Enum):
    """Terminal disposition of one input received by an agent. Exactly one per input."""
    PROCESSED = "PROCESSED"
    IGNORED_BY_POLICY = "IGNORED_BY_POLICY"
    FILTERED_AS_IRRELEVANT = "FILTERED_AS_IRRELEVANT"
    DUPLICATE = "DUPLICATE"
    DEFERRED = "DEFERRED"
    REJECTED = "REJECTED"
    FAILED = "FAILED"


class AccountingGapError(AssertionError):
    """ACCOUNTING_GAP: an agent's received count differs from the sum of its dispositions."""


# Legacy outcome strings -> (disposition, default reason). Reasons are refined per call site.
_OUTCOME_DISPOSITION: dict[str, tuple[EventDisposition, str]] = {
    "FINDING_EMITTED": (EventDisposition.PROCESSED, "FINDING_EMITTED"),
    "NO_FINDING": (EventDisposition.PROCESSED, "NO_STATE_CHANGE"),
    "INSUFFICIENT_DATA": (EventDisposition.REJECTED, "INSUFFICIENT_DATA"),
    "FILTERED": (EventDisposition.FILTERED_AS_IRRELEVANT, "OUT_OF_CONTRACT_TOPIC"),
    "IGNORED": (EventDisposition.IGNORED_BY_POLICY, "POLICY"),
    "DUPLICATE": (EventDisposition.DUPLICATE, "DUPLICATE_INPUT"),
    "FAILED": (EventDisposition.FAILED, "EXCEPTION"),
    "ERROR": (EventDisposition.FAILED, "EXCEPTION"),
}

# Closed reason vocabulary shared by all agents; an agent may narrow it via ALLOWED_REASONS.
BASE_REASONS: frozenset[str] = frozenset({
    "FINDING_EMITTED", "NO_STATE_CHANGE", "INSUFFICIENT_DATA", "OUT_OF_CONTRACT_TOPIC", "EXCEPTION",
    "INVALID_PAYLOAD", "DUPLICATE_INPUT", "STALE_REVISION", "SESSION_LEVEL_CONTEXT",
    "MISSING_DRIVER", "MISSING_LAP_TIME", "NEUTRALISATION_STATE_UPDATE",
    "NO_ROLE_MAPPING", "HEARTBEAT_THROTTLED", "NO_EXTRACTABLE_VALUE", "DUPLICATE_ATOM",
    "ATOM_QUARANTINED", "ATOM_ADMISSION_REJECTED", "POLICY", "SESSION_METADATA", "PIT_STATE_UPDATE",
    "NO_DRIVER_SUBJECT", "TELEMETRY_CONTEXT_UPDATE", "NO_HANDLER_FOR_EVENT_SHAPE", "DUPLICATE_EVIDENCE",
})


class AgentExecutionMetrics(BaseModel):
    """Execution transparency and lineage telemetry for PULSE specialist agents."""
    model_config = ConfigDict(protected_namespaces=())

    agent_id: str
    name: str
    model_version: str
    run_id: str | None = None
    runtime_status: str = "OPERATIONAL"
    events_received: int = 0
    inputs_received: int = 0
    eligible_inputs: int = 0
    successfully_processed: int = 0
    processed_inputs: int = 0
    findings_emitted: int = 0
    valid_no_finding_outcomes: int = 0
    insufficient_data_outcomes: int = 0
    filtered_inputs: int = 0
    failures: int = 0
    retries: int = 0
    processing_latency_ms: float = 0.0
    p50_latency_ms: float = 0.0
    p95_latency_ms: float = 0.0
    last_processed_event_id: str | None = None
    last_outcome: str = "INITIALIZED"
    output_finding_ids: list[str] = Field(default_factory=list)
    dispositions: dict[str, dict[str, int]] = Field(default_factory=dict)
    accounting_gap: int = 0
    unpaired_outcomes: int = 0


class BaseAgent(ABC):
    """Abstract base class for all PULSE specialist agents with durable execution transparency."""

    def __init__(
        self,
        agent_id: str,
        name: str,
        output_topic: str,
        bus: PulseEventBus | None = None,
        model_version: str = "1.0.0",
    ) -> None:
        self.agent_id = agent_id
        self.name = name
        self.output_topic = output_topic
        self.bus = bus or get_event_bus()
        self.model_version = model_version
        self.is_active = True

        # Transparency metrics
        self.run_id: str | None = None
        self.inputs_received = 0
        self.eligible_inputs = 0
        self.successfully_processed = 0
        self.emitted_findings = 0
        self.valid_no_finding_outcomes = 0
        self.insufficient_data_outcomes = 0
        self.filtered_inputs = 0
        self.failures = 0
        self.retries = 0
        self.last_latency_ms = 0.0
        self._latency_samples_ms: deque[float] = deque(maxlen=256)
        self.last_processed_event_id: str | None = None
        self.last_outcome: str = "INITIALIZED"
        self.output_finding_ids: deque[str] = deque(maxlen=5000)
        self._output_finding_id_set: set[str] = set()
        # (disposition, reason) -> count. Invariant: inputs_received == sum(values).
        self._dispositions: Counter[tuple[str, str]] = Counter()
        # Inputs awaiting a disposition. A count, not a flag: async dispatch can interleave inputs of one agent.
        self._open_inputs = 0
        self.unpaired_outcomes = 0

    ALLOWED_REASONS: frozenset[str] = BASE_REASONS

    @property
    def processed_events(self) -> int:
        """Backward compatibility with existing test assertions."""
        return self.inputs_received

    @processed_events.setter
    def processed_events(self, val: int) -> None:
        self.inputs_received = val

    def record_input(self, event_id: str, eligible: bool = True, filtered: bool = False, run_id: str | None = None) -> None:
        """Records an incoming event into transparency metrics."""
        self._open_inputs += 1
        self.inputs_received += 1
        self.last_processed_event_id = event_id
        if run_id:
            self.run_id = run_id
        if filtered:
            self.filtered_inputs += 1
        elif eligible:
            self.eligible_inputs += 1

    def record_outcome(self, outcome: str, latency_ms: float = 0.0, reason: str | None = None) -> None:
        """Records the terminal execution outcome for the current event, with its disposition and reason."""
        disposition, default_reason = _OUTCOME_DISPOSITION.get(outcome, (EventDisposition.FAILED, "EXCEPTION"))
        reason = reason or default_reason
        if reason not in self.ALLOWED_REASONS:
            logger.error("Agent %s used undeclared disposition reason %s", self.agent_id, reason)
            reason = f"UNDECLARED:{reason}"
        if self._open_inputs > 0:
            self._open_inputs -= 1
            self._dispositions[(disposition.value, reason)] += 1
        else:
            # An outcome with no matching record_input (e.g. invalid payload before input accounting).
            self.unpaired_outcomes += 1
        self.last_outcome = outcome
        self.last_latency_ms = latency_ms
        if latency_ms > 0:
            self._latency_samples_ms.append(latency_ms)
        if outcome == "FINDING_EMITTED":
            self.successfully_processed += 1
        elif outcome == "NO_FINDING":
            self.successfully_processed += 1
            self.valid_no_finding_outcomes += 1
        elif outcome == "INSUFFICIENT_DATA":
            self.insufficient_data_outcomes += 1
        elif outcome == "FILTERED":
            pass
        elif outcome in {"FAILED", "ERROR"}:
            self.failures += 1

    def _record_output_finding_id(self, finding_id: str) -> None:
        if finding_id not in self._output_finding_id_set:
            if len(self.output_finding_ids) == self.output_finding_ids.maxlen:
                self._output_finding_id_set.discard(self.output_finding_ids[0])
            self.output_finding_ids.append(finding_id)
            self._output_finding_id_set.add(finding_id)

    async def emit_finding(self, finding: Finding) -> None:
        """Publishes finding to Kafka topic and bus with full lineage tracking."""
        from pulse.findings import typed_result

        typed_result(finding)  # CH-20: refuse to publish a result that breaks its type's schema
        self.emitted_findings += 1
        self._record_output_finding_id(finding.finding_id)
        routing_key = f"{finding.session_id}:{finding.subject.driver_number or 'session'}"
        await self.bus.publish(self.output_topic, routing_key, finding)
        try:
            from pulse.state.store import get_state_store
            get_state_store().record_finding(finding)
        except Exception as e:
            logger.warning("Failed to record finding %s in state store: %s", finding.finding_id, e)
        logger.debug(
            "Agent [%s] emitted finding [%s] of type %s",
            self.agent_id,
            finding.finding_id,
            finding.finding_type,
        )

    def record_disposition(self, event_id: str, disposition: EventDisposition, reason: str, run_id: str | None = None) -> None:
        """Account an input that is dropped before domain processing (e.g. duplicate, invalid payload)."""
        self.record_input(event_id, eligible=False, filtered=disposition == EventDisposition.FILTERED_AS_IRRELEVANT, run_id=run_id)
        outcome = {EventDisposition.FAILED: "FAILED", EventDisposition.FILTERED_AS_IRRELEVANT: "FILTERED"}.get(disposition)
        if outcome is not None:
            self.record_outcome(outcome, reason=reason)
            return
        if reason not in self.ALLOWED_REASONS:
            reason = f"UNDECLARED:{reason}"
        self._open_inputs -= 1
        self._dispositions[(disposition.value, reason)] += 1
        self.last_outcome = disposition.value

    def get_accounting(self) -> dict:
        """(disposition -> reason -> count) plus the received/accounted invariant."""
        out: dict[str, dict[str, int]] = {}
        for (disp, reason), n in sorted(self._dispositions.items()):
            out.setdefault(disp, {})[reason] = n
        accounted = sum(self._dispositions.values())
        return {
            "agent_id": self.agent_id,
            "received": self.inputs_received,
            "accounted": accounted,
            "gap": self.inputs_received - accounted,
            "unpaired_outcomes": self.unpaired_outcomes,
            "dispositions": out,
        }

    def assert_accounting(self) -> None:
        acc = self.get_accounting()
        if acc["gap"] != 0 or self.unpaired_outcomes or any(r.startswith("UNDECLARED:") for d in acc["dispositions"].values() for r in d):
            raise AccountingGapError(f"ACCOUNTING_GAP {acc}")

    def get_metrics(self) -> AgentExecutionMetrics:
        """Returns run-scoped execution transparency metrics with empirical latency percentiles."""
        lat = round(self.last_latency_ms, 2)
        samples = sorted(self._latency_samples_ms)
        if samples:
            n = len(samples)
            p50 = round(samples[min(n - 1, max(0, math.ceil(0.50 * n) - 1))], 2)
            p95 = round(samples[min(n - 1, max(0, math.ceil(0.95 * n) - 1))], 2)
        else:
            p50 = 0.0
            p95 = 0.0
        return AgentExecutionMetrics(
            agent_id=self.agent_id,
            name=self.name,
            model_version=self.model_version,
            run_id=self.run_id,
            runtime_status="OPERATIONAL" if self.is_active else "IDLE",
            events_received=self.inputs_received,
            inputs_received=self.inputs_received,
            eligible_inputs=self.eligible_inputs,
            successfully_processed=self.successfully_processed,
            processed_inputs=self.successfully_processed,
            findings_emitted=self.emitted_findings,
            valid_no_finding_outcomes=self.valid_no_finding_outcomes,
            insufficient_data_outcomes=self.insufficient_data_outcomes,
            filtered_inputs=self.filtered_inputs,
            failures=self.failures,
            retries=self.retries,
            processing_latency_ms=lat,
            p50_latency_ms=p50,
            p95_latency_ms=p95,
            last_processed_event_id=self.last_processed_event_id,
            last_outcome=self.last_outcome,
            output_finding_ids=list(self.output_finding_ids),
            dispositions=self.get_accounting()["dispositions"],
            accounting_gap=self.inputs_received - sum(self._dispositions.values()),
            unpaired_outcomes=self.unpaired_outcomes,
        )

    def reset(self) -> None:
        """Resets run-scoped domain state and metrics."""
        self.reset_metrics()

    def reset_metrics(self) -> None:
        """Resets run-scoped metrics."""
        self.inputs_received = 0
        self.eligible_inputs = 0
        self.successfully_processed = 0
        self.emitted_findings = 0
        self.valid_no_finding_outcomes = 0
        self.insufficient_data_outcomes = 0
        self.filtered_inputs = 0
        self.failures = 0
        self.retries = 0
        self.last_latency_ms = 0.0
        self._latency_samples_ms.clear()
        self.last_processed_event_id = None
        self.last_outcome = "RESET"
        self.output_finding_ids.clear()
        self._output_finding_id_set.clear()
        self._dispositions.clear()
        self._open_inputs = 0
        self.unpaired_outcomes = 0

    @abstractmethod
    async def on_event(self, topic: str, key: str, event: EventEnvelope) -> None:
        """Process incoming stream event and optionally emit findings."""
        pass
