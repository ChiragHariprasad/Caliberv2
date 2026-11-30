# Foundation, Purpose, and Scope

> Read this as the conceptual entry point, then use [the evidence ledger](00-evidence-ledger.md) and [complete architecture](02-complete-system-architecture.md) for the source-backed detail. The original rationale is only partly recoverable, so claims about motivation are deliberately narrower than claims about implementation.

## Plain-language explanation

PULSE is a Formula 1 race-analysis workbench. It accepts recorded, simulated, or live timing-derived events; turns them into one canonical event shape; lets specialist components reason about race control, track conditions, vehicle pace, and tyre strategy; and presents the resulting findings in a browser cockpit. In parallel, it asks a separate question: *is the evidence for a decision sufficiently timely, consistent, scoped, and auditable?* That second question is answered by SIA, not by the tactical agents. [A-PULSE-01, A-PULSE-02, A-PULSE-07, A-PULSE-08]

The project is therefore not an autonomous race-control system and does not claim privileged F1 data. Most reusable evaluation material is explicitly `LAB`, `SYNTHETIC`, or public-source-derived. PULSE is a research and operational demonstrator for evidence-aware stream analytics. This is a boundary supported by source-regime/provenance code and preserved artifacts; it is not a statement that every file in the repository has the same provenance quality. [A-CAL-01, A-PULSE-05, E-OPEN-02]

## What exists, and why

| Subsystem | What it is | Why it exists | Runtime relationship |
|---|---|---|---|
| `main/backend/pulse` | FastAPI application, event stream, replay/live controllers, five domain agents, one integrity adapter, and state projection | Deliver a responsive race-session pipeline and API | Active runtime core |
| `main/sia_core_v3/sia_core` | Standard-library integrity algebra kernel | Separate evidentiary validity from domain predictions; preserve bitemporal, hash-chained verdicts | Called by PULSE `IntegrityAgent` |
| `main/calibre_core` | Portable archive, admission-log, source-pack, reference, and conformance toolkit | Make historical/lab evidence portable and independently verifiable | Companion/offline package; PULSE does not import it at runtime |
| `main/frontend` | React/Vite cockpit | Present API snapshots and SSE updates as operational views | Browser client of PULSE |
| `captures/`, `data/`, `reports/` | Inputs and retained evidence | Support replay, scientific exercises, and reproducibility | Data/report inputs; not all are live inputs |

The source boundary above is evidenced by `pulse/main.py` importing the SIA bridge and by `calibre_core/kafka_io.py` re-exporting PULSE Kafka symbols in the opposite direction. PULSE's FastAPI lifespan constructs PULSE agents, not CALIBRE archetypes. [A-PULSE-01, A-CAL-03]

## Product objective and constraints

The early November diffs establish that PULSE contracts/API, SIA integration/state/tests, agent/stream/replay functionality, CALIBRE archive support, and UI work entered the codebase in a concentrated series of changes. This is strong evidence that the project evolved into an F1 event pipeline with provenance and a dashboard; it is not evidence for an external business deployment, safety-critical decision role, or the full set of alternatives the original owner considered. [C-HIST-01, E-OPEN-01]

Current code establishes these constraints:

- Domain predictions carry calibration/limitations and can remain insufficient or unknown; `VehicleResponseAgent`, `TyreStrategyAgent`, and `ConsequenceFusionEngine` have explicit tests for refusing confirmation under missing, uncalibrated, or conflicting evidence.
- `Settings.validate_security_posture()` rejects wildcard CORS, weak/no API keys when controls are exposed, and external deployments using local CORS defaults.
- Historical replay uses event-derived logical knowledge time in the SIA bridge, so rebuilding after seek does not replace historical knowledge with wall-clock time.
- The default configured transport is Kafka; `MEMORY` is the test/local path. Flink is preferred when it is reachable but can fall back to the Python normalizer unless `PULSE_FLINK_REQUIRED=true`. A configured default is not evidence that Kafka/Flink is running in the reader’s environment. [A-PULSE-01, A-KAFKA-03]

## Terminology

| Term | Meaning in this repository |
|---|---|
| Envelope | `pulse.contracts.EventEnvelope`, the canonical input passed through normalisation and dispatch. |
| Finding | A specialist-agent observation or analysis output; it is not automatically a confirmed recommendation. |
| Assessment | Agent 05's fused consequence/forecast result, stored in `StateStore`. |
| DEC | Decision Evidence Contract, a declarative SIA contract defining roles, scopes, timing, constraints, and fault model. |
| SIA assessment/verdict | SIA's integrity state for a decision instance, including witnesses and a hash-chain revision record. Distinct from PULSE `Assessment`. |
| Knowledge time (`K`) | When the system was entitled to know a fact; kept separate from event/valid time. |
| Capture | A directory containing canonical JSONL envelopes plus session/entry/manifest metadata. |
| LAB regime | A declared research/synthetic/hybrid provenance regime. It must not be presented as official live telemetry. |

## Current scope versus aspiration

Implemented paths include replay, simulation, public SignalR live ingestion, Kafka/Flink normalisation, SIA persistence, REST/SSE delivery, and a React cockpit. The `GroqRaceAnalyst` wrapper exists but is not constructed by the normal FastAPI lifespan, so narrative enrichment is not an active processing dependency. The standalone `f1_live.py` and `f1_ui.py` are separate tools, not substitutes for the FastAPI runtime. [A-PULSE-01, A-PULSE-09]

The preserved benchmark reports are evidence of particular experiments. They do not prove production accuracy or independently sourced telemetry. See [Research and validation](12-research-and-validation.md) before quoting them.

## How the objectives are achieved

The project’s objectives are realised through separable mechanisms rather than one opaque model:

| Objective | Mechanism | Evidence boundary |
|---|---|---|
| Turn disparate race inputs into common processing | Typed envelope plus normalisation/topic routing | Present implementation. [A-PULSE-02, A-PULSE-03] |
| Analyse distinct racing questions | Four specialist stateful agents | Present implementation and focused tests. [A-PULSE-07, B-PIPE-01] |
| Avoid treating every observation as equally trustworthy | SIA contract/evidence/time/scope evaluation plus witnesses | Present implementation and SIA tests. [A-SIA-01, A-SIA-02, B-SIA-01] |
| Let users inspect state and history | `StateStore`, REST/SSE, React cockpit, integrity endpoints | Present implementation. [A-PULSE-06, A-FE-01] |
| Study/replay known material | registry/capture replay, run namespaces, checkpoints, local reconstruction | Present implementation and replay tests. [A-PULSE-05, B-REPLAY-01] |
| Preserve portable evidence artifacts | CALIBRE bundle/admission/reference facilities | Present companion implementation and tests. [A-CAL-02, B-CAL-01] |

The objectives are therefore achievable in the implementation’s documented scope. They do not imply that the system autonomously controls a race, has universal data authority, or offers production guarantees absent from deployment evidence.

**Remember:** PULSE generates and presents analytical interpretations; SIA evaluates the integrity of supporting evidence; CALIBRE packages and verifies offline evidence artifacts.
