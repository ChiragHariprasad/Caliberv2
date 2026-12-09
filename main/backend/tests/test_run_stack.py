"""Check local stack selection without starting or stopping any Docker services."""

import pytest

from scripts import run_stack


@pytest.mark.parametrize("mode", ["demo", "full"])
def test_stack_uses_only_its_own_brokers(mode, monkeypatch):
    calls = []
    monkeypatch.setattr(run_stack, "run", lambda *args, **kwargs: calls.append(args))
    monkeypatch.setattr(run_stack, "wait_for_flink", lambda: None)
    monkeypatch.setenv("CALIBRE_KAFKA_BOOTSTRAP", "unrelated:9092")
    monkeypatch.delenv("PULSE_LLM_MODE", raising=False)

    env = run_stack.start_services(mode)
    compose = calls[-1]
    assert "--wait" in compose
    assert env["PULSE_TRANSPORT_MODE"] == "KAFKA"
    assert env["PULSE_LLM_MODE"] == "off"
    if mode == "demo":
        assert compose[-1] == "kafka" and "kafka-1" not in compose
        assert env["CALIBRE_KAFKA_BOOTSTRAP"] == "localhost:9092"
        assert env["PULSE_FLINK_ENABLED"] == "false"
    else:
        assert "resilience" in compose and "kafka" not in compose
        assert {"kafka-1", "kafka-2", "kafka-3", "flink-taskmanager"} <= set(compose)
        assert env["CALIBRE_KAFKA_BOOTSTRAP"] == "localhost:19092,localhost:19093,localhost:19094"
        assert env["PULSE_FLINK_KAFKA_BOOTSTRAP"] == "kafka-1:29092,kafka-2:29092,kafka-3:29092"
        assert env["PULSE_FLINK_REQUIRED"] == "true"


def test_isolated_stack_uses_prefixed_jobmanager(monkeypatch):
    from pulse.config import Settings
    from pulse.stream.flink import client

    monkeypatch.setenv("CALIBRE_CONTAINER_PREFIX", "isolated-")
    monkeypatch.setenv("PULSE_FLINK_ENABLED", "false")
    settings = Settings()
    monkeypatch.setattr(client, "get_settings", lambda: settings)
    assert settings.flink_enabled is False
    assert client.FlinkClient().container_name == "isolated-calibre-flink-jobmanager"
    assert client.FlinkClient(container_name="explicit").container_name == "explicit"
