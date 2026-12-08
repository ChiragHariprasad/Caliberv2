"""Phase 3 (CH-04, K11): topics come from one catalogue, are created on an empty cluster, and are required.

Root cause of CH-04: `confluent_kafka.admin.AdminClient` defines `__len__` (its queue length,
0), so `bool(admin)` is False and `if not self._admin: return` skipped topic creation every time.

These tests delete every `pulse.*` topic on the target cluster first: point them only at a local
development cluster (default `localhost:9092`, the 1-broker demo).
"""
from __future__ import annotations

import asyncio
import socket
import time

import pytest
from confluent_kafka.admin import AdminClient

from pulse.config import get_settings

BOOTSTRAP = get_settings().kafka_bootstrap_servers


def _reachable() -> bool:
    for ep in BOOTSTRAP.split(","):
        h, p = ep.strip().rsplit(":", 1)
        try:
            with socket.create_connection((h, int(p)), timeout=0.3):
                return True
        except OSError:
            continue
    return False


pytestmark = pytest.mark.skipif(not _reachable(), reason=f"no Kafka broker at {BOOTSTRAP}")


def _empty_cluster(admin: AdminClient) -> None:
    names = [t for t in admin.list_topics(timeout=10).topics if t.startswith("pulse.")]
    if names:
        for f in admin.delete_topics(names, operation_timeout=30).values():
            f.result()
    deadline = time.time() + 30
    while time.time() < deadline and any(t.startswith("pulse.") for t in admin.list_topics(timeout=10).topics):
        time.sleep(0.5)


def test_startup_creates_every_catalogue_topic_on_an_empty_cluster() -> None:
    from pulse.stream.kafka_client import KafkaBroker
    from pulse.topics import ALL_TOPICS

    admin = AdminClient({"bootstrap.servers": BOOTSTRAP})
    _empty_cluster(admin)
    try:
        broker = KafkaBroker(BOOTSTRAP)
        try:
            asyncio.run(broker.start())
        finally:
            asyncio.run(broker.stop())
        # Topic creation can be visible to the startup AdminClient before this long-lived
        # verification client refreshes its metadata after the cluster was emptied.
        deadline = time.time() + 30
        present: set[str] = set()
        while time.time() < deadline:
            present = set(admin.list_topics(timeout=10).topics)
            if set(ALL_TOPICS) <= present:
                break
            time.sleep(0.5)
        assert set(ALL_TOPICS) <= present, sorted(set(ALL_TOPICS) - present)
    finally:
        _cancel_flink_normalizer()  # its source topic was deleted: let the next user deploy a fresh job


def _cancel_flink_normalizer() -> None:
    from pulse.stream.flink.client import FlinkClient

    client = FlinkClient()
    if not client.is_cluster_online():
        return
    for j in client.list_jobs():
        if j.get("name", "").startswith("pulse-canonical-normalizer") and j.get("state") not in ("CANCELED", "FAILED", "FINISHED"):
            client.cancel_job(j["jid"])
    # Leave the environment as later tests expect it: a running job that has checkpointed.
    from pulse.stream.flink.manager import FlinkStreamManager

    mgr = FlinkStreamManager(client)
    mgr.ensure_normalizer_job_running()
    deadline = time.time() + 60
    while time.time() < deadline:
        m = mgr.get_metrics()
        if m is not None and m.checkpoints_completed > 0:
            return
        time.sleep(2)
