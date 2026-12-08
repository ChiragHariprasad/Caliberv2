from __future__ import annotations

import hashlib
import logging
import time
from pathlib import Path

from pulse.routing import flink_route_case, flink_state_case
from pulse.stream.flink.client import FlinkClient, FlinkJobMetrics, get_flink_client
from pulse.topics import NORMALISED_TOPICS, RAW_TOPIC

logger = logging.getLogger("pulse.flink.manager")

SQL_JOB_PATH = Path(__file__).parent / "jobs" / "normalizer_job.sql"
JOB_PREFIX = "pulse-canonical-normalizer-v4"

_SINK = """CREATE TABLE norm_{name} (
    k STRING,
    raw_payload STRING,
    headers MAP<STRING, BYTES> METADATA
) WITH (
    'connector' = 'kafka', 'topic' = '{topic}', 'properties.bootstrap.servers' = '{bootstrap}',
    'key.format' = 'raw', 'key.fields' = 'k',
    'value.format' = 'raw', 'value.fields-include' = 'EXCEPT_KEY',
    'sink.delivery-guarantee' = 'at-least-once'
);"""


def render_normalizer_sql(bootstrap: str, start_ms: int | None = None) -> str:
    """Fill the SQL template from pulse.routing / pulse.topics: one routing table for Flink and Python."""
    sinks = [_SINK.format(name=n, topic=t, bootstrap=bootstrap) for n, t in NORMALISED_TOPICS.items()]
    inserts = [
        f"    INSERT INTO norm_{n} SELECT k, raw_payload, headers FROM stamped WHERE target = '{t}';"
        for n, t in NORMALISED_TOPICS.items()
    ]
    sql = SQL_JOB_PATH.read_text(encoding="utf-8")
    for placeholder, value in {
        "{{RAW_TOPICS}}": RAW_TOPIC,
        "{{BOOTSTRAP}}": bootstrap,
        "{{STATE_CASE}}": flink_state_case("event_type"),
        "{{ROUTE_CASE}}": flink_route_case("event_type"),
        "{{SINK_TABLES}}": "\n\n".join(sinks),
        "{{INSERTS}}": "\n".join(inserts),
    }.items():
        sql = sql.replace(placeholder, value)
    # The job name carries a hash of the rendered SQL, so any change to routing, topics or the job
    # itself redeploys instead of silently reusing a stale running job.
    digest = hashlib.sha256(sql.encode("utf-8")).hexdigest()[:10]  # before START_MS: same logic, same name
    sql = sql.replace("{{START_MS}}", str(start_ms if start_ms is not None else int(time.time() * 1000) - 5_000))
    return sql.replace("{{JOB_NAME}}", f"{JOB_PREFIX}-{digest}")


def job_name_of(sql: str) -> str:
    return sql.split("'pipeline.name' = '", 1)[1].split("'", 1)[0]


class FlinkStreamManager:
    """Orchestrates Flink jobs, lifecycle checks, and runtime verification."""

    def __init__(self, client: FlinkClient | None = None) -> None:
        self.client = client or get_flink_client()
        self.active_job_id: str | None = None

    def ensure_normalizer_job_running(self) -> str:
        """Verifies or deploys the primary Race Control Normalizer Flink job.
        
        Returns the verified RUNNING Job ID.
        """
        if not self.client.is_cluster_online():
            raise RuntimeError("Cannot start Flink normalizer job: Flink cluster is offline or has no available task slots.")

        from pulse.config import get_settings

        sql_content = render_normalizer_sql(get_settings().flink_kafka_bootstrap)
        job_name = job_name_of(sql_content)
        # Check existing jobs: reuse the job built from exactly this SQL if it is active
        active_states = {"RUNNING", "RESTARTING", "RECONCILING", "CREATED", "INITIALIZING"}
        existing_jobs = self.client.list_jobs()
        for j in existing_jobs:
            name = j.get("name", "")
            state = j.get("state", "")
            if name == job_name and state in active_states:
                jid = j["jid"]
                self.active_job_id = jid
                if state == "RUNNING":
                    logger.info("Reusing existing RUNNING Flink job [%s] (%s)", jid, name)
                    return jid
                # Wait briefly for transient RESTARTING/INITIALIZING job to recover rather than stacking duplicates
                logger.info("Found Flink normalizer job [%s] in transient state %s; waiting up to 20s...", jid, state)
                wait_start = time.time()
                while time.time() - wait_start < 20.0:
                    st = self.client.get_job_status(jid)
                    if st and st.get("state") == "RUNNING":
                        logger.info("Flink normalizer job [%s] recovered to RUNNING state.", jid)
                        return jid
                    if st and st.get("state") in {"FAILED", "CANCELED", "FINISHED"}:
                        break
                    time.sleep(1.0)
                logger.warning("Cancelling stalled Flink normalizer job [%s] before clean redeploy", jid)
                self.client.cancel_job(jid)
                time.sleep(2.0)
                existing_jobs = self.client.list_jobs()
                break

        # Cancel any legacy or leftover active normalizer version so the current version owns the slots
        cancelled_any = False
        for j in existing_jobs:
            name = j.get("name", "")
            state = j.get("state", "")
            if ("pulse-canonical-normalizer" in name or "pulse-race-control-normalizer" in name) and state in active_states:
                logger.info("Cancelling superseded/duplicate Flink job [%s] (%s, %s) before deploy", j["jid"], name, state)
                self.client.cancel_job(j["jid"])
                cancelled_any = True
        if cancelled_any:
            time.sleep(2.0)

        # Submit new job
        logger.info("Deploying Flink normalizer job %s from %s", job_name, SQL_JOB_PATH)
        job_id = self.client.submit_sql_job(sql_content, job_name=job_name)
        self.active_job_id = job_id

        # Poll until RUNNING
        start_time = time.time()
        while time.time() - start_time < 25.0:
            status = self.client.get_job_status(job_id)
            if status:
                state = status.get("state", "UNKNOWN")
                if state == "RUNNING":
                    logger.info("Flink job [%s] confirmed in RUNNING state.", job_id)
                    return job_id
                if state in {"FAILED", "CANCELED"}:
                    raise RuntimeError(f"Flink job [{job_id}] entered terminal error state: {state}")
            time.sleep(1.0)

        raise TimeoutError(f"Flink job [{job_id}] failed to reach RUNNING state within 15 seconds.")

    def get_metrics(self) -> FlinkJobMetrics | None:
        """Retrieves metrics for the active job."""
        if not self.active_job_id:
            # Prefer the current normalizer version if running, else fall back to any active normalizer job
            jobs = self.client.list_jobs()
            for j in jobs:
                if j.get("name", "").startswith(JOB_PREFIX) and j.get("state") == "RUNNING":
                    self.active_job_id = j["jid"]
                    break
            if not self.active_job_id:
                for j in jobs:
                    name = j.get("name", "")
                    if ("pulse-canonical-normalizer" in name or "pulse-race-control-normalizer" in name) and j.get("state") == "RUNNING":
                        self.active_job_id = j["jid"]
                        break

        if self.active_job_id:
            return self.client.get_job_metrics(self.active_job_id)
        return None

    def stop_job(self) -> bool:
        """Stops the active job."""
        if self.active_job_id:
            success = self.client.cancel_job(self.active_job_id)
            if success:
                self.active_job_id = None
            return success
        return True


_manager: FlinkStreamManager | None = None


def get_flink_manager() -> FlinkStreamManager:
    global _manager
    if _manager is None:
        _manager = FlinkStreamManager()
    return _manager

