# 01 — Repository Overview (Post-Migration Layout)

```
E:\Caliberv2\
  main/                  # Active production source, tests, scripts, docker connector, frontend
    backend/pulse/       # FastAPI, agents (01-05), analytics, circuits, integrity bridge, replay, stream
    backend/tests/       # Backend & streaming test suites
    backend/data/        # Dev contracts SQLite ledger
    calibre_core/        # Companion durable v4 bundle/pack/verifier, A1-A5 contracts, historical scenarios
    sia_core_v3/         # Pure stdlib Scoped Integrity Algebra kernel v3.0.0 & formal verification
    docker/flink/lib/    # Flink 1.18 Kafka SQL connector JAR
    frontend/            # React 19 + TypeScript Mission Control Cockpit
    scripts/             # Active operational acquisition, benchmark, validation & doc guard scripts
  legacy/                # Archived historical documents, benchmark_run_1..10, old snapshots, orphaned v1 UI, probes
  redundant/             # Verified SHA-256 identical duplicate reports, capture aliases & screenshots
  captures/              # 10 canonical F1 session capture directories (retained at root)
  data/                  # Default WAL SQLite ledger, F1 corpus, FastF1 & OpenF1 offline caches
  docs/                  # Canonical 12-file documentation, 22 canonical UI PNGs & this Obsidian vault
  reports/               # Active E2E reports, benchmarks, browser validation & Phase K independent audit
  pytest.ini, pyrightconfig.json, docker-compose.kafka.yml, README.md, CHANGELOG.md, .env, .env.example
```

[[00 - Start Here]] · [[02 - System Architecture]] · [[12 - Relocation Mapping]]
