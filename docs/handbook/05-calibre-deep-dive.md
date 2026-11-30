# CALIBRE Core: Provenance, Archives, and Offline Verification

CALIBRE is the repository's companion toolkit for durable evidence artifacts and conformance-style processing. It should be understood as a **separate capability boundary**, not as PULSE renamed. PULSE's FastAPI startup imports and instantiates PULSE agents; CALIBRE's modules are used by scripts/tests and can package or verify results outside the web-service path. [A-PULSE-01, A-CAL-01, A-CAL-02]

## What problem CALIBRE addresses

A dashboard projection is useful while an operator is looking at it, but it is a poor artifact for independent later review: it may be in memory, dependent on a running service, and unclear about source lineage. CALIBRE offers structures for describing a domain/source regime, binding values to digestable artifacts, selecting references by effective date, recording admissions in a hash-linked log, and assembling a bundle a standalone verifier can inspect. [A-CAL-01, A-CAL-02]

This is not the same problem as live PULSE analytics. CALIBRE's value is portability and reproducibility of selected artifacts; PULSE's value is timely event processing, projections, control surfaces, and analytical presentation.

## Core components

| Area | Files and key objects | How it works |
|---|---|---|
| Durable vocabulary | `durable.py`: `DataRegime`, `TimeScale`, canonical JSON/digests, `DomainPack`, `ThresholdWitness` | Establishes stable representation and described operating regime rather than opaque blobs. |
| Source lineage | `source_pack.py`: `SourceOrigin`, `SourcePack`; `references.py`: `EffectiveReference`, `ReferenceRegistry` | Represents provenance and effective-dated reference selection; a shared public source can be declared non-independent. |
| Admissions | `admission.py`: `AdmissionEntry`, `AdmissionLogWriter`, `AdmissionLogReader` | Adds ordered entries whose digest incorporates predecessor state; the reader can detect tampering/broken sequence. |
| Portable archive | `archive.py`: `create_bundle`, `verify_manifest`; `standalone_verifier.py` | Writes a manifest describing files/digests and verifies without importing the full project. |
| Batch operation | `batch.py`: `BatchProfile`, `BatchReplayResult` | Describes deterministic profile/replay work with archive verification. |
| Domain archetypes | `agents/*.py`, `contracts/catalogue.py`, `circuits/geometry.py` | Provides A1–A5 deterministic diagnostic archetypes, C01–C13 catalogue contracts, and geometry context. |
| Versioned schemas | `specs/*.json` | Records shape/conformance artifacts such as DEC, EE, IA, LOG, PACK, BUN. |

## A concrete archive flow

1. A source capture or selected output is eligible for archival. Its provenance/source pack and any domain/reference material are assembled.
2. `create_bundle()` writes payload members plus a `calibre-manifest.json` with their digests. It rejects unsafe traversal paths rather than writing arbitrary filesystem paths. [A-CAL-02]
3. The result can be moved independently of the runtime. `verify_manifest()` or `standalone_verifier.py` recalculates the described checks and reports errors.
4. If the workflow needs a chronological admission record, `AdmissionLogWriter` adds records linked to their predecessor digest; `AdmissionLogReader` verifies the chain. [A-CAL-02]

The hard limit is important: a verified bundle says its recorded payload and manifest are internally consistent. It cannot independently prove that an upstream provider's data was true or that two labels drawn from the same public source are independent corroboration. The source-regime model exists precisely to avoid overclaiming that distinction. [A-CAL-01]

## CALIBRE agents and contracts are not PULSE agents

CALIBRE's A1–A5 types are `TimingAgent`, `VehicleTelemetryAgent`, `SpatialAgent`, `SessionContextAgent`, and `FeedSupervisorAgent`; its C01–C13 catalogue spans lap time, sector sum, pit speed, kinematics, alignment, position, session status, incident timing, weather, feed integrity, monitoring, and rule regime. Their tests demonstrate deterministic atom emission, diagnostics, durable packaging, historical scenarios, and catalogue presence. [A-CAL-03, B-CAL-01]

PULSE's Agent 01–06 have overlapping domain names but live in a different package and are wired to PULSE topics/state/API. A compatibility `calibre_core.kafka_io` re-export points toward PULSE's Kafka I/O module; that direction supports migration/interoperability, not the claim that the PULSE web service calls CALIBRE during each event. [A-CAL-03, A-PULSE-01]

## Architectural choice and alternatives

| Option | Benefit | Cost/why not the current boundary |
|---|---|---|
| Put archive packaging in PULSE's hot path | One package/one deployment story. | Couples portable-artifact concerns to latency-sensitive event serving and complicates lifecycle ownership. |
| Store raw files only | Minimal code. | Does not give a verifier a manifest/digest/lineage contract. |
| Use a remote artifact/provenance service | Could centralise governance/scaling. | No such service or operational requirement is established in the repository. |
| **Current: adjacent CALIBRE toolkit** | Reusable, standalone-verifiable artifacts with a separate test boundary. | Similar terminology and a compatibility shim can confuse ownership. |

The final row is implementation-supported; the rationale comparison is interpretation, not a quoted historical ADR. [A-CAL-02, D-ARCH-01]

## Worked example: historical scenario material

The CALIBRE historical-scenario tests instantiate contracts/archetypes around named F1 situations. A passing test establishes that its supplied evidence produces the expected deterministic contract behaviour. A bundle built from such inputs can preserve that test artifact with hashes. It does **not** independently establish the real-world sports conclusion; that would need provenance and methodological evidence outside a unit test. [B-CAL-01, E-OPEN-03]

## Common misconceptions

- **“A digest makes data authoritative.”** It makes a specific representation tamper-evident, not necessarily correct.
- **“A shared public source counts as two independent sources.”** The CALIBRE model explicitly has lineage vocabulary to avoid that leap. [A-CAL-01]
- **“A CALIBRE contract is automatically registered in SIA/PULSE.”** Contract catalogs and PULSE's default integrity contracts are separate code paths. [A-CAL-03, A-PULSE-08]
- **“CALIBRE is dormant because it is not in the FastAPI path.”** No; it is active as an offline/reusable package with its own tests and scripts. [B-CAL-01]

**After this chapter, an owner should be able to decide whether a change belongs in PULSE's live pipeline, SIA's evidence kernel, or CALIBRE's portable artifact boundary.**
