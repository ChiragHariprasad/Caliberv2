"""End-to-end latency and real-time factor of the KAFKA pipeline (CH-12/K3), plus the load numbers
behind the partition count (CH-11/K4).

Usage (repo root, Kafka up; Flink optional - without it the Python normaliser runs):
    python main/scripts/benchmark_e2e.py [--session f1-2023-silverstone-race] [--speed 5] [--seconds 60]

Starts the real backend (uvicorn, KAFKA mode) as a subprocess, replays the capture for --seconds of
wall time at --speed, then reads /metrics:
- ingest_to_handled: raw publish (ingest_time_utc) -> Kafka -> normaliser -> Kafka -> agents done;
- producer ack latency (enqueue -> broker ack; callers do not wait for it);
- real-time factor = race event time covered / wall time.
Also prints events/s of the capture at 1x (mean, p99 and max per second), for partition sizing.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import socket
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[2]
BACKEND = ROOT / "main" / "backend"


def capture_load(session: str) -> dict:
    per_sec: Counter[int] = Counter()
    with (ROOT / "captures" / session / "envelopes.jsonl").open(encoding="utf-8") as fh:
        for line in fh:
            per_sec[json.loads(line)["time"]["session_elapsed_ms"] // 1000] += 1
    vals = sorted(per_sec[s] for s in range(min(per_sec), max(per_sec) + 1))
    return {"events": sum(vals), "seconds": len(vals), "mean_per_s": round(sum(vals) / len(vals), 1),
            "p99_per_s": vals[int(0.99 * (len(vals) - 1))], "max_per_s": vals[-1]}


def _quantiles(metrics: str, stage: str) -> dict:
    out = {}
    for q in ("0.5", "0.95", "0.99"):
        m = re.search(rf'pulse_stage_latency_seconds{{quantile="{q}",stage="{re.escape(stage)}"}} (\S+)', metrics)
        out[f"p{int(float(q) * 100)}_ms"] = round(float(m.group(1)) * 1000, 1) if m else None
    m = re.search(rf'pulse_stage_latency_seconds_count{{stage="{re.escape(stage)}"}} (\S+)', metrics)
    out["n"] = int(float(m.group(1))) if m else 0
    return out


def _metric(metrics: str, name: str) -> float:
    return sum(float(v) for v in re.findall(rf"^{name}(?:{{[^}}]*}})? (\S+)$", metrics, re.M))


def flink_late() -> int | None:
    """numLateRecordsDropped of the running normaliser job's OverAggregate, if Flink is up."""
    try:
        jobs = httpx.get("http://localhost:8081/jobs/overview", timeout=3).json()["jobs"]
        jid = next(j["jid"] for j in jobs if j["state"] == "RUNNING" and j["name"].startswith("pulse-canonical-normalizer"))
        total = 0
        for v in httpx.get(f"http://localhost:8081/jobs/{jid}", timeout=3).json()["vertices"]:
            if "OverAggregate" in v["name"]:
                m = httpx.get(f"http://localhost:8081/jobs/{jid}/vertices/{v['id']}/metrics",
                              params={"get": "0.OverAggregate[4].numLateRecordsDropped"}, timeout=3).json()
                total += sum(int(x["value"]) for x in m)
        return total
    except Exception:
        return None


def run(session: str, speed: float, seconds: float) -> dict:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    env = {**os.environ, "PULSE_TRANSPORT_MODE": "KAFKA", "PULSE_SIA_WAL_PATH": "",
           "PYTHONPATH": os.pathsep.join([str(BACKEND), str(ROOT / "main" / "sia_core_v3"), str(ROOT / "main")])}
    proc = subprocess.Popen([sys.executable, "-m", "uvicorn", "pulse.main:app", "--port", str(port), "--log-level", "warning"],
                            cwd=BACKEND, env=env, stdout=subprocess.DEVNULL,
                            stderr=open(os.environ["BENCH_LOG"], "w") if os.environ.get("BENCH_LOG") else subprocess.DEVNULL)
    base = f"http://127.0.0.1:{port}/api"
    late_before = flink_late()
    try:
        deadline = time.time() + 180
        while time.time() < deadline:
            try:
                if (httpx.get(f"{base}/health", timeout=2).json().get("kafka_consumer") or {}).get("alive"):
                    break
            except httpx.HTTPError:
                pass
            time.sleep(1)
        httpx.post(f"{base}/sessions/select", json={"session_id": session}, timeout=60).raise_for_status()
        httpx.post(f"{base}/replay/speed", json={"speed": speed}, timeout=10).raise_for_status()
        t0 = time.time()
        httpx.post(f"{base}/replay/start", timeout=10).raise_for_status()
        time.sleep(seconds)
        status = httpx.get(f"{base}/replay/status", timeout=10).json()
        wall = time.time() - t0
        time.sleep(3)  # let in-flight records finish before reading latency
        metrics = httpx.get(f"{base}/metrics", timeout=10).text
        pipeline = httpx.get(f"{base}/pipeline/status", timeout=10).json()
    finally:
        proc.kill()
        proc.wait(30)
    elapsed_s = (status.get("elapsedMs") or 0) / 1000 or None
    comp = status.get("timeCompression") or {}
    skipped = (comp.get("eventTimeSkippedMs") or 0) / 1000
    ack = {q: float(v) for q, v in re.findall(r'pulse_producer_ack_latency_ms{quantile="([\d.]+)"} (\S+)', metrics)}
    return {
        "session": session, "speed": speed, "wall_s": round(wall, 1),
        "events_published": status.get("publishedCount"),
        "events_per_s": round((status.get("publishedCount") or 0) / wall, 1),
        "race_time_covered_s": elapsed_s,
        "real_time_factor": round(elapsed_s / wall, 2) if elapsed_s else None,
        "real_time_factor_excluding_compressed_gaps": round((elapsed_s - skipped) / wall, 2) if elapsed_s else None,
        "ingest_to_handled": _quantiles(metrics, "ingest_to_handled"),
        "producer_ack_ms": {"p50": ack.get("0.5"), "p95": ack.get("0.95")},
        "normaliser": "FLINK" if (pipeline.get("flink") or {}).get("status") == "RUNNING" else "PYTHON_FALLBACK",
        "gaps_total": _metric(metrics, "pulse_gaps_total"),
        "lost_events_total": _metric(metrics, "pulse_lost_events_total"),
        "duplicates_dropped_total": _metric(metrics, "pulse_duplicates_dropped_total"),
        "handler_errors_total": _metric(metrics, "pulse_handler_errors_total"),
        "flink_late_records_dropped_this_run": (flink_late() - late_before) if late_before is not None else None,
        "capture_load_1x": capture_load(session),
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--session", default="f1-2023-silverstone-race")
    ap.add_argument("--speed", type=float, default=5.0)
    ap.add_argument("--seconds", type=float, default=60.0)
    a = ap.parse_args()
    print(json.dumps(run(a.session, a.speed, a.seconds), indent=2))
