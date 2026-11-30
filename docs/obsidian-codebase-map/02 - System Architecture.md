# 02 — System Architecture & Three-Package Verdict

For a source-led explanation rather than a package verdict table, read [PULSE Backend](../handbook/03-pulse-backend.md), [SIA Core](../handbook/04-sia-core.md), and [CALIBRE Core](../handbook/05-calibre-core.md). Those chapters make the live-runtime boundary explicit.

See [[Canvas/Master Architecture.canvas]], [[Canvas/SIA Verification Architecture.canvas]], [[Canvas/Multi-Agent Architecture.canvas]], and [[Canvas/CALIBRE Core Relationship Graph.canvas]].

## Forensic Verdict on the Three Implementation Areas

| Package | Location | Role | Verdict |
|---|---|---|---|
| **PULSE Backend** | `main/backend/pulse/` | Primary FastAPI server, ReplayController, LiveTimingService (`f1-live-current`), StateStore, Kafka+Flink streaming, Agents `01–05` + IntegrityAgent `06`, `11` circuits (`lusail.json`), F1 scientific analytics *(note: `groq_client.py` unused at runtime)* | **MAIN (Active Runtime Application)** |
| **SIA Core v3** | `main/sia_core_v3/` | Pure Python stdlib (`__version__ = '3.0.0'`) Scoped Integrity Algebra, RFC 8785 JCS hashing, hash-chained verdicts, SQLite WAL store, formal/domain-independence tests | **MAIN (Authoritative Kernel)** |
| **CALIBRE Core** | `main/calibre_core/` | Companion v4 durable bundle/pack archival & standalone verifier (`main/scripts/archive_capture.py`), content-addressed AdmissionLog, `A1–A5` reference agents & `C01–C13` specs, historical controversy suites *(NOT imported by FastAPI runtime)* | **MAIN (Active Companion SDK & Offline Verifier)** |

### Verified Import & `sys.path` Bridges

- [[Files/Backend/pulse/__init__.py|main/backend/pulse/__init__.py]] and [[Files/Backend/pulse/integrity/agent.py|agent.py]] prepend `main/sia_core_v3/` onto `sys.path`.
- [[Files/CALIBRE/__init__.py|main/calibre_core/__init__.py]] prepends `main/sia_core_v3/` onto `sys.path`.
- [[Files/CALIBRE/kafka_io.py|main/calibre_core/kafka_io.py]] is a reverse compatibility shim dynamically importing and re-exporting symbols from `pulse.stream.kafka_io` (confirming `pulse` never imports `calibre_core`).

```mermaid
flowchart LR
    LIVE["SignalR Live / Captures / Simulator"] --> PULSE["main/backend/pulse\nFastAPI + Agents 01-06 + Kafka/Flink"]
    PULSE -->|"sys.path"| SIA["main/sia_core_v3\nPure Stdlib Epistemic Kernel"]
    CALIBRE["main/calibre_core\nArchiveBundles + C01-C13 + A1-A5"] -->|"sys.path"| SIA
    CALIBRE -.->|"shim kafka_io.py re-exports"| PULSE
    SIA --> WAL["SQLite WAL\n(sia_ledger.sqlite)"]
    PULSE --> PV["IdempotentVerdictSink\n(pulse_verdicts.sqlite)"]
```

[[00 - Start Here]] · [[Subsystems/PULSE Backend]] · [[Subsystems/Multi Agent System]] · [[Subsystems/SIA Core]] · [[Subsystems/CALIBRE Core]] · [[Subsystems/Integrity Bridge]] · [[Subsystems/Kafka Pipeline]] · [[Subsystems/Flink Processing]] · [[Subsystems/Frontend]] · [[Subsystems/Replay Architecture]] · [[Subsystems/Analytics & Evaluation]] · [[Subsystems/Circuits & Track Geometry]] · [[Subsystems/Data Acquisition & Captures]] · [[Subsystems/Verification & Testing]] · [[Subsystems/Configuration & Infra]]
