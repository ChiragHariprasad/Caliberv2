# Distributed integration results — 2026-12-09

## Docker availability

`docker info` exited 1. Its server section reported:

```text
permission denied while trying to connect to the docker API at npipe:////./pipe/dockerDesktopLinuxEngine
```

The three-broker Kafka and Flink stack, previously skipped Kafka/Flink integration tests, chaos scenarios T1–T10, topic contracts against the stack, per-driver partition affinity, broker-kill recovery, Flink restart recovery and consumer rebalance are **BLOCKED** by this access failure. None was run or passed in this check. No production service was modified.

SignalR fault-transcript replay is **NOT RUN** in this check; Docker availability does not block it.
