"""Start the local Kafka demo or resilience stack and run the API in the foreground."""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BACKEND = ROOT / "main" / "backend"
FLINK_URL = "http://127.0.0.1:8081"


def run(*args: str, env: dict[str, str] | None = None) -> None:
    subprocess.run(args, cwd=ROOT, env=env, check=True)


def wait_for_flink() -> None:
    from pulse.stream.flink.client import FlinkClient

    client = FlinkClient(rest_url=FLINK_URL)
    deadline = time.monotonic() + 90
    while time.monotonic() < deadline:
        if client.is_cluster_online():
            return
        time.sleep(1)
    raise TimeoutError("Flink has no registered task slots at " + FLINK_URL)


def start_services(mode: str) -> dict[str, str]:
    if mode not in ("demo", "full"):
        raise ValueError("Expected demo or full")
    env = os.environ.copy()
    env.setdefault("PULSE_LLM_MODE", "off")
    env["PULSE_TRANSPORT_MODE"] = "KAFKA"
    compose = ["docker", "compose", "-f", "docker-compose.kafka.yml"]
    if mode == "full":
        run(sys.executable, "main/scripts/fetch_flink_jar.py")
        run(
            *compose,
            "--profile",
            "resilience",
            "up",
            "-d",
            "--wait",
            "kafka-1",
            "kafka-2",
            "kafka-3",
            "flink-jobmanager",
            "flink-taskmanager",
        )
        wait_for_flink()
        env.update(
            CALIBRE_KAFKA_BOOTSTRAP="localhost:19092,localhost:19093,localhost:19094",
            PULSE_FLINK_KAFKA_BOOTSTRAP="kafka-1:29092,kafka-2:29092,kafka-3:29092",
            PULSE_FLINK_REST_URL=FLINK_URL,
            PULSE_FLINK_ENABLED="true",
            PULSE_FLINK_REQUIRED="true",
        )
    else:
        run(*compose, "up", "-d", "--wait", "kafka")
        env.update(
            CALIBRE_KAFKA_BOOTSTRAP="localhost:9092",
            PULSE_FLINK_ENABLED="false",
            PULSE_FLINK_REQUIRED="false",
        )
    return env


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("demo", "full"))
    args = parser.parse_args()
    sys.path.insert(0, str(BACKEND))
    env = start_services(args.mode)
    env["PYTHONPATH"] = os.pathsep.join(
        filter(None, [str(BACKEND), env.get("PYTHONPATH")])
    )
    run(sys.executable, "-m", "pulse.main", env=env)


if __name__ == "__main__":
    main()
