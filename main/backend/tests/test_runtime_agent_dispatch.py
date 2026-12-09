from __future__ import annotations

import asyncio
from types import SimpleNamespace
from typing import Any

import pytest
from fastapi.testclient import TestClient

from pulse.config import Settings
from pulse.contracts import RunStatus
from pulse.main import create_app
from pulse.simulator.scenarios import create_envelope
from pulse.state.store import StateStore
from pulse.stream.bus import PulseEventBus
from pulse.topics import NORMALISED_TOPICS


class OfflineBroker:
    is_connected = False

    async def start(self) -> None:
        pass

    async def stop(self) -> None:
        pass

    async def publish(self, *args: Any, **kwargs: Any) -> None:
        raise AssertionError("memory-mode dispatch must not publish to Kafka")


class ReplayHarness:
    session_id = "runtime-dispatch-test"
    status = "READY"

    def set_event_processor(self, processor: Any) -> None:
        self.event_processor = processor

    def set_reset_hook(self, hook: Any) -> None:
        self.reset_hook = hook

    def add_session_close_hook(self, hook: Any) -> None:
        self.close_hook = hook

    def remove_session_close_hook(self, hook: Any) -> None:
        self.close_hook = None


class LiveServiceHarness:
    def set_emitter(self, emitter: Any) -> None:
        self.emitter = emitter

    async def stop(self) -> None:
        pass


@pytest.fixture
def runtime(monkeypatch: pytest.MonkeyPatch):
    import pulse.main as main_module
    import pulse.replay.controller as replay_module
    import pulse.stream.live_service as live_module

    broker = OfflineBroker()
    bus = PulseEventBus(broker=broker)
    store = StateStore()
    replay = ReplayHarness()
    live_service = LiveServiceHarness()
    runner = SimpleNamespace(status=RunStatus.CREATED, pause=lambda: None)
    settings = Settings(_env_file=None, env="test", transport_mode="MEMORY", sia_wal_path="")

    monkeypatch.setattr(main_module, "get_settings", lambda: settings)
    monkeypatch.setattr(main_module, "get_event_bus", lambda: bus)
    monkeypatch.setattr(main_module, "get_kafka_broker", lambda: broker)
    monkeypatch.setattr(main_module, "get_state_store", lambda: store)
    monkeypatch.setattr(main_module, "get_scenario_runner", lambda: runner)
    monkeypatch.setattr(replay_module, "get_replay_controller", lambda: replay)
    monkeypatch.setattr(live_module, "get_live_timing_service", lambda: live_service)

    with TestClient(create_app()) as client:
        yield SimpleNamespace(client=client, bus=bus, store=store, replay=replay)


def _dispatch(runtime: Any, event: Any) -> None:
    async def run() -> None:
        await runtime.replay.event_processor(event, publish=True)

    runtime.client.portal.call(run)


def test_application_routes_laps_to_tyre_strategy_and_emits_strategy_from_lap_data(runtime: Any) -> None:
    assert runtime.client.get("/").status_code == 200
    for lap_number in range(1, 7):
        lap = create_envelope(
            event_id=f"dispatch-lap-{lap_number:02d}",
            event_type="LAP_COMPLETED",
            elapsed_ms=lap_number * 90_400,
            driver_number=16,
            payload={
                "lap_number": lap_number,
                "lap_time_seconds": 90.4 + lap_number * 0.05,
                "compound": "MEDIUM",
                "tyre_age": lap_number,
                "stint_id": 1,
                "position": 1,
                "interval_sec": 5.2,
                "total_laps": 58,
            },
        )
        _dispatch(runtime, lap)

    metrics = runtime.store.get_agent_metrics()
    tyre_agent = runtime.store.agents["agent-04-tyre-strategy"]
    vehicle_agent = runtime.store.agents["agent-03-vehicle-response"]
    assert tyre_agent.pace_tracker is vehicle_agent.pace_estimator
    assert tyre_agent.deg_model is vehicle_agent.deg_model
    assert metrics["agent-04-tyre-strategy"]["inputs_received"] == 6
    assert tyre_agent.driver_stints[16]["stint_age"] == 6
    assert tyre_agent.driver_stints[16]["sample_laps"] == 5
    assert vehicle_agent.pace_estimator.predict_baseline(
        "sim-2026-monaco",
        16,
        target_lap=7,
        compound="MEDIUM",
        stint_id=1,
    ).sample_count == 5
    assert metrics["agent-03-vehicle-response"]["inputs_received"] == 6

    neutralisation = create_envelope(
        event_id="dispatch-control-for-strategy",
        event_type="VSC_DEPLOYED",
        elapsed_ms=600_000,
        driver_number=16,
    )
    _dispatch(runtime, neutralisation)

    strategy = next(
        finding for finding in runtime.store.findings
        if finding.finding_type == "PIT_WINDOW_OPPORTUNITY"
    )
    assert strategy.result["sample_count"] == 5
    assert strategy.result["current_compound"] == "M"
    assert strategy.result["strategy_scope"] == "ADVISORY_LOCAL_PIT_WINDOW_ONLY"


def test_application_routes_neutralisation_and_recovery_to_vehicle_response(runtime: Any) -> None:
    vehicle = runtime.store.agents["agent-03-vehicle-response"]
    sequence = (
        ("VSC_DEPLOYED", True),
        ("VSC_ENDED", False),
        ("SAFETY_CAR_DEPLOYED", True),
        ("SAFETY_CAR_ENDED", False),
    )

    for index, (event_type, expected_active) in enumerate(sequence, start=1):
        event = create_envelope(
            event_id=f"dispatch-control-{index}",
            event_type=event_type,
            elapsed_ms=100_000 + index * 1_000,
            driver_number=16,
        )
        _dispatch(runtime, event)
        active = vehicle.model.neutralisation(event.session.session_id) is not None  # shared PaceTyreModel
        assert active is expected_active, event_type

    assert runtime.store.get_agent_metrics()["agent-03-vehicle-response"]["inputs_received"] == 4


def test_duplicate_normalized_event_does_not_reach_agents_twice(runtime: Any) -> None:
    event = create_envelope(
        event_id="dispatch-duplicate-lap",
        event_type="LAP_COMPLETED",
        elapsed_ms=190_400,
        driver_number=16,
        payload={"lap_number": 2, "lap_time_seconds": 90.4, "compound": "MEDIUM", "tyre_age": 2},
    )

    async def publish_twice() -> None:
        topic = NORMALISED_TOPICS["driver_laps"]
        await runtime.bus.publish(topic, "session:16", event)
        await runtime.bus.publish(topic, "session:16", event)

    runtime.client.portal.call(publish_twice)

    assert runtime.store.duplicate_events_count == 1
    assert runtime.store.get_agent_metrics()["agent-04-tyre-strategy"]["inputs_received"] == 1
    assert runtime.store.get_agent_metrics()["agent-03-vehicle-response"]["inputs_received"] == 1


def test_run_api_uses_active_replay_controller(runtime: Any, monkeypatch: pytest.MonkeyPatch) -> None:
    import pulse.replay.controller as replay_module

    controller = replay_module.ReplayController(bus=runtime.bus)
    controller.set_event_processor(runtime.replay.event_processor)
    monkeypatch.setattr(replay_module, "get_replay_controller", lambda: controller)
    initial = runtime.client.get("/api/runs").json()[0]
    run_id = initial["run_id"]
    assert initial["status"] == "CREATED"
    assert runtime.client.get("/api/runs/missing").status_code == 404
    assert runtime.client.post("/api/runs/missing/controls", json={"action": "start"}).status_code == 404

    started = runtime.client.post(f"/api/runs/{run_id}/controls", json={"action": "start"})
    assert started.status_code == 200
    assert started.json()["replay_status"] == "RUNNING"
    status = runtime.client.get(f"/api/runs/{run_id}").json()
    assert status["current_index"] >= 1
    assert status["published_count"] >= 1

    stopped = runtime.client.post(f"/api/runs/{run_id}/controls", json={"action": "stop"})
    assert stopped.status_code == 200
    assert stopped.json()["replay_status"] == "STOPPED"
    assert runtime.client.get(f"/api/runs/{run_id}").json()["status"] == "STOPPED"


def test_stop_waits_for_inflight_dispatch_before_preserving_cursor(runtime: Any) -> None:
    from pulse.replay.controller import ReplayController, ReplayStatus

    async def exercise() -> None:
        controller = ReplayController(bus=runtime.bus)
        controller.envelopes = [
            create_envelope(event_id="stop-inflight-1", event_type="LAP_COMPLETED", elapsed_ms=1000),
            create_envelope(event_id="stop-inflight-2", event_type="LAP_COMPLETED", elapsed_ms=2000),
        ]
        entered = asyncio.Event()
        release = asyncio.Event()
        processed: list[str] = []

        async def process(event: Any, *, publish: bool) -> None:
            entered.set()
            await release.wait()
            processed.append(event.event_id)

        controller.set_event_processor(process)
        await controller.start()
        await entered.wait()
        stopping = asyncio.create_task(controller.stop())
        await asyncio.sleep(0)
        assert not stopping.done()
        release.set()
        await stopping
        assert controller.status == ReplayStatus.STOPPED
        assert controller.current_index == 1
        assert controller.published_count == 1
        assert len(processed) == 1

    runtime.client.portal.call(exercise)


def test_run_api_refuses_empty_replay_and_reports_processing_failure(runtime: Any, monkeypatch: pytest.MonkeyPatch) -> None:
    import pulse.replay.controller as replay_module

    controller = replay_module.ReplayController(bus=runtime.bus)
    monkeypatch.setattr(replay_module, "get_replay_controller", lambda: controller)
    controller.envelopes = []
    assert runtime.client.get("/api/runs").json() == []
    assert runtime.client.post("/api/replay/start").status_code == 409
    assert runtime.client.post("/api/replay/resume").status_code == 409

    controller.envelopes = [create_envelope(event_id="failure-event", event_type="LAP_COMPLETED", elapsed_ms=1000)]

    async def fail(event: Any, *, publish: bool) -> None:
        raise RuntimeError("simulated processing failure")

    controller.set_event_processor(fail)
    assert runtime.client.post("/api/replay/start").status_code == 200

    async def wait_for_failure() -> None:
        assert controller._task is not None
        await controller._task

    runtime.client.portal.call(wait_for_failure)
    run = runtime.client.get(f"/api/runs/{controller.run_id}").json()
    assert run["status"] == "FAILED"
    assert run["current_index"] == 0
    assert run["drop_count"] == 1
