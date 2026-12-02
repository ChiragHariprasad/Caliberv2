"""Phase 3 (CH-13): kill the backend mid-race and restart it; agent state is rebuilt from Kafka.

Runs the real backend (uvicorn, KAFKA mode, SIA WAL disabled so nothing is restored from disk)
as a subprocess, replays part of Silverstone 2023, hard-kills it while the replay is running,
starts a fresh process and checks that the rebuilt state covers every canonical record of that
run in Kafka, and everything the first process had seen.
"""
from __future__ import annotations

import json
import os
import socket
import subprocess
import sys
import time
from pathlib import Path
from uuid import uuid4

import httpx
import pytest

from pulse.config import get_settings
from pulse.topics import NORMALISED_TOPICS

ROOT = Path(__file__).resolve().parents[3]
BACKEND = ROOT / "main" / "backend"
BOOTSTRAP = get_settings().kafka_bootstrap_servers
SESSION = "f1-2023-silverstone-race"


def _kafka_up() -> bool:
    h, p = BOOTSTRAP.split(",")[0].rsplit(":", 1)
    try:
        with socket.create_connection((h, int(p)), timeout=0.3):
            return True
    except OSError:
        return False


pytestmark = pytest.mark.skipif(
    not _kafka_up() or not (ROOT / "captures" / SESSION / "envelopes.jsonl").exists(),
    reason="needs Kafka and the built Silverstone capture",
)


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _start(port: int) -> subprocess.Popen:
    env = {**os.environ, "PULSE_TRANSPORT_MODE": "KAFKA", "PULSE_SIA_WAL_PATH": "", "PULSE_PORT": str(port),
           "PYTHONPATH": os.pathsep.join([str(BACKEND), str(ROOT / "main" / "sia_core_v3"), str(ROOT / "main")])}
    proc = subprocess.Popen([sys.executable, "-m", "uvicorn", "pulse.main:app", "--port", str(port), "--log-level", "warning"],
                            cwd=BACKEND, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    deadline = time.time() + 180
    while time.time() < deadline:
        try:
            h = httpx.get(f"http://127.0.0.1:{port}/api/health", timeout=2).json()
            if (h.get("kafka_consumer") or {}).get("alive"):
                return proc
        except httpx.HTTPError:
            pass
        if proc.poll() is not None:
            raise RuntimeError("backend exited during startup")
        time.sleep(1)
    proc.kill()
    raise TimeoutError("backend did not become healthy")


def _canonical_records_of(run_id: str) -> set[str]:
    from confluent_kafka import Consumer

    c = Consumer({"bootstrap.servers": BOOTSTRAP, "group.id": f"restart-count-{uuid4().hex[:6]}",
                  "auto.offset.reset": "earliest", "enable.auto.commit": False})
    c.subscribe(list(NORMALISED_TOPICS.values()))
    ids, idle_until = set(), time.time() + 15
    while time.time() < idle_until:
        for m in c.consume(500, timeout=0.5):
            if m.error() or m.value() is None:
                continue
            idle_until = time.time() + 3
            try:
                v = json.loads(m.value())
            except ValueError:  # e.g. empty values left by the pre-Phase-3 upsert job
                continue
            if v.get("run", {}).get("run_id") == run_id:
                ids.add(v["event_id"])
    c.close()
    return ids


def test_kill_mid_race_and_restart_rebuilds_state_from_kafka() -> None:
    port = _free_port()
    base = f"http://127.0.0.1:{port}/api"
    proc = _start(port)
    try:
        httpx.post(f"{base}/sessions/select", json={"session_id": SESSION}, timeout=60).raise_for_status()
        httpx.post(f"{base}/replay/speed", json={"speed": 5.0}, timeout=10).raise_for_status()
        httpx.post(f"{base}/replay/start", timeout=10).raise_for_status()
        time.sleep(25)
        status = httpx.get(f"{base}/replay/status", timeout=10).json()
        run_id = status["runId"]
        before = httpx.get(f"{base}/health", timeout=10).json()["processed_events"]
        pace_before = {(f["subject"]["driver_number"], f["result"].get("lap_number"))
                       for f in httpx.get(f"{base}/findings", params={"finding_type": "PACE_DEVIATION"}, timeout=30).json()
                       if f["run_id"] == run_id}
    finally:
        proc.kill()  # hard kill mid-race (TerminateProcess on Windows, SIGKILL elsewhere)
        proc.wait(30)
    assert status["status"] == "RUNNING" and before > 500

    in_kafka = _canonical_records_of(run_id)
    proc2 = _start(port)
    try:
        health = httpx.get(f"{base}/health", timeout=10).json()
        after = health["processed_events"]
        session = httpx.get(f"{base}/replay/status", timeout=10).json()["sessionId"]
        pace_after = {(f["subject"]["driver_number"], f["result"].get("lap_number"))
                      for f in httpx.get(f"{base}/findings", params={"finding_type": "PACE_DEVIATION"}, timeout=30).json()
                      if f["run_id"] == run_id}
    finally:
        proc2.kill()
        proc2.wait(30)
    print(f"before kill: {before} canonical events; in Kafka: {len(in_kafka)}; rebuilt: {after}; "
          f"rebuilt records: {health['kafka_consumer']['rebuilt_records']} in {health['kafka_consumer']['rebuild_seconds']} s")
    assert session == SESSION
    assert after == len(in_kafka), "rebuild must cover exactly the run's canonical records in Kafka"
    assert after >= before
    assert pace_before <= pace_after, sorted(pace_before - pace_after)[:5]
