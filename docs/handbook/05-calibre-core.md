# CALIBRE Core: Portable Provenance and Offline Verification

## Purpose and runtime boundary

`main/calibre_core/` is a companion platform for durable evidence artifacts. It defines source regimes, effective-dated references, agent archetypes, a hash-chained admission log, portable archive bundles, batch replay profiles, and conformance contracts. It is **not imported by the live PULSE FastAPI runtime**. This boundary matters: similar names and overlapping integrity concepts do not mean CALIBRE is Agent 06.

## Responsibilities

| Area | Files | What it does |
|---|---|---|
| Provenance primitives | `durable.py`, `source_pack.py`, `references.py` | Regime/time-scale values, canonical digests, source origin lineage, effective-dated references |
| Admission history | `admission.py` | Append/read hash-chained admission entries and verify tampering |
| Portable archives | `archive.py`, `standalone_verifier.py`, `capture_archive.py` | Create manifest-led bundles and verify them without project dependencies |
| Batch work | `batch.py` | Deterministic replay profile/results and archive validation |
| Archetypes | `agents/*.py`, `contracts/catalogue.py` | A1–A5 deterministic diagnostic agents and C01–C13 contract catalogue |
| Spatial context | `circuits/geometry.py` | Geometry gates/layout lookup for CALIBRE scenarios |
| Specifications | `specs/*.json` | Versioned DEC/EE/IA/LOG/PACK/BUN shapes and conformance vectors |

## How it connects to the rest of the repository

- `calibre_core/__init__.py` arranges access to SIA for its validation use cases.
- `calibre_core/kafka_io.py` is a reverse compatibility shim that re-exports from `pulse.stream.kafka_io`; this is not evidence of PULSE depending on CALIBRE.
- `main/scripts/archive_capture.py` uses `capture_archive.py` to produce portable artifacts.
- Tests cover CALIBRE as a separately executable package and exercise historical scenarios.

## Example execution

An archive workflow can take an eligible capture, create a bundle with `calibre-manifest.json`, digest its payload entries, and use `standalone_verifier.py` to confirm the manifest outside the repository. `AdmissionLogWriter` records ordered, hash-linked entries; `AdmissionLogReader` verifies them. This makes an offline result transportable without claiming the live PULSE state store is itself an archival record.

## Architectural decision: companion archive rather than live dependency

| Dimension | Explanation |
|---|---|
| Problem | Research inputs/results need provenance and independent reproducibility without putting archive packaging in the latency-sensitive live path. |
| Selected approach | A self-contained CALIBRE package adjacent to, but separate from, PULSE runtime. |
| Reasoning | **Implementation-supported inference:** PULSE has no CALIBRE import; scripts and tests use it for archives/conformance; its verifier avoids project dependencies. |
| Alternatives | Embed archive logic in PULSE; use a remote artifact service; treat filesystem captures as sufficient provenance. |
| Advantages | Portable verification, clear lifecycle, reusable non-live toolkit, reduced live coupling. |
| Disadvantages | Two related contract vocabularies and an import-path compatibility boundary increase cognitive load. |
| Why not alternatives | Embedding archive concerns would make runtime deployment/ownership harder; raw files alone lack manifest verification. |
| Evidence | `archive.py`, `standalone_verifier.py`, `capture_archive.py`, `test_durable_platform.py`, `test_agents_and_contracts.py`. |
| Current status | Active companion/offline capability; not on the FastAPI execution path. |

## Common misunderstanding

CALIBRE A1–A5 are not PULSE agents 01–05. They are independently tested archetypes, while PULSE agents are asynchronous event-bus participants with their own domain logic and metrics.
