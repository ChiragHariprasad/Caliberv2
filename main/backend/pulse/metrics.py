"""Process metrics in the Prometheus text exposition format (CH-27). Stdlib only, no client library."""
from __future__ import annotations

import threading
from collections import deque
from collections.abc import Callable, Iterable


def _labels(labels: dict[str, str] | None) -> str:
    if not labels:
        return ""
    return "{" + ",".join(f'{k}="{str(v).replace(chr(34), "")}"' for k, v in sorted(labels.items())) + "}"


def _quantile(sorted_vals: list[float], q: float) -> float:
    if not sorted_vals:
        return float("nan")
    i = min(len(sorted_vals) - 1, max(0, int(round(q * (len(sorted_vals) - 1)))))
    return sorted_vals[i]


class Metrics:
    """Counters, gauges and latency summaries (last 10,000 samples per series)."""

    HELP = {
        "pulse_consumer_lag": "Records behind the partition end, per consumed partition.",
        "pulse_consumer_up": "1 while the Kafka consumer task is running, 0 if it stopped or died.",
        "pulse_stage_latency_seconds": "Per-stage latency (summary over the last 10k samples).",
        "pulse_dlq_total": "Records sent to the dead-letter topic.",
        "pulse_gaps_total": "Sequence gaps detected (each may cover several lost events).",
        "pulse_lost_events_total": "Events declared lost from sequence gaps.",
        "pulse_duplicates_dropped_total": "Records dropped because their sequence number was already seen.",
        "pulse_late_after_gap_total": "Records that arrived after being declared lost (processed, not dropped).",
        "pulse_handler_errors_total": "Handler exceptions on consumed records, by topic.",
        "pulse_producer_records_total": "Producer records by outcome (enqueued, delivered, failed).",
        "pulse_producer_in_flight": "Records produced but not yet acknowledged.",
        "pulse_sia_decisions": "Current SIA decisions by integrity state.",
        "pulse_records_consumed_total": "Records consumed from Kafka, by topic.",
    }

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._counters: dict[tuple[str, tuple], float] = {}
        self._gauges: dict[tuple[str, tuple], float] = {}
        self._latency: dict[tuple[str, tuple], deque[float]] = {}
        self._gauge_sources: list[Callable[[], Iterable[tuple[str, dict[str, str], float]]]] = []

    def inc(self, name: str, value: float = 1.0, **labels: str) -> None:
        key = (name, tuple(sorted(labels.items())))
        with self._lock:
            self._counters[key] = self._counters.get(key, 0.0) + value

    def set(self, name: str, value: float, **labels: str) -> None:
        with self._lock:
            self._gauges[(name, tuple(sorted(labels.items())))] = value

    def observe(self, stage: str, seconds: float) -> None:
        key = ("pulse_stage_latency_seconds", (("stage", stage),))
        with self._lock:
            self._latency.setdefault(key, deque(maxlen=10_000)).append(seconds)

    def counter(self, name: str, **labels: str) -> float:
        return self._counters.get((name, tuple(sorted(labels.items()))), 0.0)

    def latency_quantiles(self, stage: str) -> dict[str, float]:
        vals = sorted(self._latency.get(("pulse_stage_latency_seconds", (("stage", stage),)), ()))
        return {"p50": _quantile(vals, 0.5), "p95": _quantile(vals, 0.95), "count": float(len(vals))}

    def add_gauge_source(self, fn: Callable[[], Iterable[tuple[str, dict[str, str], float]]]) -> None:
        """A callable evaluated at scrape time, yielding (name, labels, value)."""
        self._gauge_sources.append(fn)

    def reset(self) -> None:
        with self._lock:
            self._counters.clear()
            self._gauges.clear()
            self._latency.clear()

    def render(self) -> str:
        lines: list[str] = []
        with self._lock:
            counters = dict(self._counters)
            gauges = dict(self._gauges)
            latency = {k: sorted(v) for k, v in self._latency.items()}
        for src in self._gauge_sources:
            try:
                for name, labels, value in src():
                    gauges[(name, tuple(sorted(labels.items())))] = value
            except Exception as e:  # a broken source must not break the scrape; it is reported
                counters[("pulse_metrics_source_errors_total", (("error", type(e).__name__),))] = 1.0

        def emit(kind: str, series: dict) -> None:
            for name in sorted({k[0] for k in series}):
                lines.append(f"# HELP {name} {self.HELP.get(name, name)}")
                lines.append(f"# TYPE {name} {kind}")
                for (n, lab), v in sorted(series.items()):
                    if n == name:
                        lines.append(f"{name}{_labels(dict(lab))} {v:g}")

        emit("counter", counters)
        emit("gauge", gauges)
        if latency:
            lines.append(f"# HELP pulse_stage_latency_seconds {self.HELP['pulse_stage_latency_seconds']}")
            lines.append("# TYPE pulse_stage_latency_seconds summary")
            for (_, lab), vals in sorted(latency.items()):
                labd = dict(lab)
                for q in (0.5, 0.95, 0.99):
                    lines.append(f"pulse_stage_latency_seconds{_labels({**labd, 'quantile': str(q)})} {_quantile(vals, q):g}")
                lines.append(f"pulse_stage_latency_seconds_sum{_labels(labd)} {sum(vals):g}")
                lines.append(f"pulse_stage_latency_seconds_count{_labels(labd)} {len(vals)}")
        return "\n".join(lines) + "\n"


_metrics: Metrics | None = None


def get_metrics() -> Metrics:
    global _metrics
    if _metrics is None:
        _metrics = Metrics()
    return _metrics
