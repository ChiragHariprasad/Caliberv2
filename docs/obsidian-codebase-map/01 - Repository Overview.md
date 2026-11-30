# 01 — Repository Overview (Post-Migration & Live SignalR Layout)

For an evidence-led explanation of which areas are active runtime code, companion tooling, historical evidence, and generated artifacts, read [Foundation and Scope](../handbook/01-foundation-and-scope.md). The tree below is a useful physical map; it is not a deployment manifest.

```
E:\Caliberv2\
  main/                  # Active production source, tests, scripts, docker connector, frontend
    backend/pulse/       # FastAPI, agents (01-05), analytics, circuits (11 incl. lusail), integrity 06, replay, live_timing/live_service
    backend/tests/       # 27 backend test files (incl. test_live_timing_ingestion.py) & T1-T10 Kafka suite
    backend/data/        # Dev contracts SQLite ledger (5 seeded contracts)
    calibre_core/        # Companion durable v4 bundle/pack/verifier, A1-A5 contracts, C01-C13, historical scenarios
    sia_core_v3/         # Pure stdlib Scoped Integrity Algebra kernel v3.0.0 & formal verification (276 tests)
    docker/flink/lib/    # Flink 1.18 Kafka SQL connector JAR
    frontend/            # React 19 + TypeScript 6-view Mission Control Cockpit (incl. LiveTimingView)
    scripts/             # Active acquisition, benchmark, validation, check_docs.py & f1_live_cli.py
  legacy/                # Archived historical documents, benchmark_run_1..10, old snapshots, orphaned v1 UI, probes
  redundant/             # Verified SHA-256 identical duplicate reports, capture aliases & screenshots
  captures/              # 10 canonical F1 session capture directories (retained at root)
  data/                  # sia_ledger.sqlite (+WAL/SHM), pulse_verdicts.sqlite (+WAL/SHM), f1_corpus, fastf1_cache, openf1_cache
  docs/                  # Canonical 12-file documentation, 22 canonical UI PNGs & this Obsidian vault
  reports/               # Active E2E reports, benchmarks, browser validation & Phase K independent audit
  f1_live.py, f1_ui.py   # Root standalone SignalR CLI & embedded local viewer (default :8000)
  pytest.ini, pyrightconfig.json, docker-compose.kafka.yml, README.md, CHANGELOG.md, .env, .env.example
```

[[00 - Start Here]] · [[02 - System Architecture]] · [[12 - Relocation Mapping]] · [[Canvas/Master Architecture.canvas]]
