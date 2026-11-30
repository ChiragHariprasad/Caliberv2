# Supporting Subsystems: Sources, Geometry, Configuration, and Tools

The headline components—PULSE, SIA, CALIBRE, Kafka, and Flink—only work in context. This chapter names the supporting systems that determine what inputs mean, how sessions are selected, how tracks are rendered, and which commands can generate or validate artifacts. These are not “miscellaneous”; they are the assumptions beneath the visible application.

## Data acquisition and provenance

PULSE accepts three materially different regimes:

| Regime | Entry point | Characteristics | Ownership caution |
|---|---|---|---|
| Simulation | `simulator/scenarios.py`, `ScenarioRunner` | Deterministic constructed envelopes for UI/pipeline scenarios | Useful for behavior demonstration, not historical truth. |
| Capture/historical replay | session registry + `captures/*/envelopes.jsonl` | Reproducible sequence selected by metadata/capture ID | Inspect manifest/source/provider/license and compatibility remapping. |
| Live | `stream/live_service.py`, `live_timing.py` | SignalR frames/deltas translated into envelopes | Implemented connection/parser path; availability/completeness/licensing still environment/provider dependent. |

The F1 corpus, FastF1/OpenF1 caches, capture manifests, and reports are inputs/evidence artifacts with different provenance. Use `SourceRef`/quality and CALIBRE source packs where a conclusion needs a lineage explanation. A cache file's presence does not make it an authoritative or independent source. [A-PULSE-02, A-PULSE-05, A-PULSE-09, A-CAL-01]

## Circuit geometry

`pulse.circuits.models` defines a typed circuit geometry model including position mode, corners, DRS zones, pit-lane geometry, and sector boundaries. `catalogue.py` loads available circuit JSON, lists it for API consumers, interpolates progress positions, and resolves driver position. The frontend uses circuit geometry for presentation, while CALIBRE has a separate `circuits/geometry.py` context/gate representation for its own scenarios. [A-PULSE-06, A-CAL-03]

The two geometry modules should not be casually merged in documentation: similarly named tracks may have different role-specific representations. When a rendered car position looks wrong, determine whether the issue began in source progress, PULSE catalogue interpolation, component coordinate mapping, or a CALIBRE test geometry assumption.

## Sessions and configuration

`sessions/registry.py` is the lookup layer for session metadata. `config.py` is the runtime environment model; it controls mode, broker/Flink requirement, paths, security posture, and related operational options. Do not copy a local `.env` into documentation or assume its secret values are defaults; the safe sources are `Settings` and `.env.example`. [A-PULSE-01, A-PULSE-05]

`docker-compose.kafka.yml` describes infrastructure configuration in the repository. It should be read alongside topic/manager code and reproduction evidence: compose existence means an intended runnable topology, not that an external cluster or all services are up in the reader's environment. [A-KAFKA-01, A-KAFKA-03]

## Analytics modules

`analytics/pace_and_tyre.py` contains rolling clean-air pace estimation, fuel/degradation, and pit-window logic. `baseline_comparison.py` and `generalization_phase_j.py` assemble evaluation records and statistical summaries used by research scripts. These computations feed or evaluate PULSE analytical behaviour; they should be read together with assumptions and tests rather than presented as universal racing laws. [B-RESEARCH-01]

## Tooling and validation scripts

`main/scripts/` contains acquisition, archival, replay/Kafka/latency benchmark, browser capture, circuit generation, scientific evaluation, and document-check utilities. A script is an executable recipe, not automatic evidence that it was recently run. When using one, record command parameters, input cache/capture, output path, environment prerequisites, and version/commit. [B-RESEARCH-01, B-E2E-01]

## Project classification and historical material

The repository intentionally contains `legacy/`, `redundant/`, and report/archive material. The Obsidian file index and classification/relation notes make it discoverable. Use current modules under `main/` and root deployment configuration as the starting point for present behaviour; use historical trees to explain evolution or reproduce an old result. The relocation Canvas is a historical navigation aid, not a runtime topology diagram. [C-HIST-05]

## Supporting-system failure triage

| Symptom | First boundary to check |
|---|---|
| Empty selected session | registry metadata, capture existence, availability status, not React styling first. |
| Wrong track position | envelope progress/driver state → PULSE circuit catalogue → frontend map. |
| Live view silent | live status/SignalR translator/emitter/transport mode before normalised agents. |
| Kafka setup mismatch | topic verifier/compose/manager/job status and selected `PULSE_*` values. |
| Reproduced benchmark differs | exact script, cache/data, environment, committed code, report conditions. |
| Provenance assertion unclear | source/manifest/provider/licence fields and CALIBRE source pack, not a filename alone. |

**After this chapter, an owner should be able to place “supporting” code on the correct side of the input, configuration, presentation, or historical boundary rather than treating it as unowned glue.**
