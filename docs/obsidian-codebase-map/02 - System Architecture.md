# 02 — System Architecture & Three-Package Verdict

See [[Canvas/Master Architecture.canvas]] and [[Canvas/SIA Verification Architecture.canvas]].

## Forensic Verdict on the Three Implementation Areas

| Package | Location | Role | Verdict |
|---|---|---|---|
| **PULSE Backend** | `main/backend/pulse/` | Primary FastAPI server, ReplayController, StateStore, Kafka+Flink streaming, 5 specialist agents + IntegrityAgent 06, F1 scientific analytics | **MAIN (Active Application)** |
| **SIA Core v3** | `main/sia_core_v3/` | Pure Python stdlib (`__version__ = '3.0.0'`) Scoped Integrity Algebra, RFC 8785 JCS hashing, hash-chained verdicts, SQLite WAL store, formal/domain-independence tests | **MAIN (Authoritative Kernel)** |
| **CALIBRE Core** | `main/calibre_core/` | Companion v4 durable bundle/pack archival & standalone verifier (`scripts/archive_capture.py`), content-addressed AdmissionLog, A1-A5 reference agents (visualized in UI), historical controversy suites | **MAIN (Active Companion & Formal Suite)** |

### Verified Import & Sys.Path Bridges

- [[Files/Backend/pulse/__init__.py|main/backend/pulse/__init__.py]] prepends `main/sia_core_v3/` onto `sys.path`.
- [[Files/CALIBRE/__init__.py|main/calibre_core/__init__.py]] prepends `main/sia_core_v3/` onto `sys.path`.
- [[Files/CALIBRE/kafka_io.py|main/calibre_core/kafka_io.py]] dynamically imports and re-exports every symbol from `pulse.stream.kafka_io`.

[[00 - Start Here]] · [[Subsystems/PULSE Backend]] · [[Subsystems/Multi Agent System]] · [[Subsystems/SIA Core]] · [[Subsystems/CALIBRE Core]] · [[Subsystems/Integrity Bridge]] · [[Subsystems/Kafka Pipeline]] · [[Subsystems/Flink Processing]] · [[Subsystems/Frontend]] · [[Subsystems/Replay Architecture]] · [[Subsystems/Analytics & Evaluation]] · [[Subsystems/Circuits & Track Geometry]] · [[Subsystems/Data Acquisition & Captures]] · [[Subsystems/Verification & Testing]] · [[Subsystems/Configuration & Infra]]
