# 08 — CALIBRE Core: Archives, Standalone Verification and Reference Specifications

> **Terms.** *Archive bundle*: a directory of files plus a manifest listing each file's size and SHA-256 digest. *Manifest digest*: a hash of the manifest itself. *Standalone verifier*: a script that checks a bundle using only the Python standard library. *Data regime*: the legal/evidential status of data — `PUBLIC`, `LICENSED`, `INSTITUTIONAL`, `LAB` in this package. *Domain pack*: a versioned vocabulary (scope levels, regimes) that keeps domain words out of the generic kernel.

---

## 1. What it is and why it exists

`main/calibre_core/` is a **companion library** for long-term, portable evidence. Its module docstring states the principle: "object storage is the record, not Kafka" — a bundle must stay verifiable after the Kafka cluster, Docker images and databases are gone [Code: `archive.py`]. It also holds *reference* specifications (A1–A5 agent archetypes, C01–C13 contracts, JSON Schemas, conformance vectors) that describe a fuller CALIBRE design than PULSE implements.

**It is not part of the running PULSE service.** A repository-wide search finds `calibre_core` imported only by its own tests and by `main/scripts/archive_capture.py` [Code: grep]. The only dependency in the opposite direction is `calibre_core/kafka_io.py`, which re-exports PULSE's Kafka module.

History: introduced in `1d96aa0` (archive, durable primitives, verifier) and `24d63cf` (agents, contracts, admission log, specs) with an implementation plan document that was later deleted (`git show 1d96aa0:docs/12-calibre-v4-implementation-plan.md`) [History].

---

## 2. Components

| Module | Role | Key symbols |
|---|---|---|
| `durable.py` | Stable primitives | `canonical_json` (sorted keys, compact, NaN forbidden; labelled `jcs-rfc8785-subset/1`), `digest_bytes`/`digest_json` (`sha256:<hex>`), `validate_digest`, `DataRegime`, `TimeScale` (UTC/TAI/GPS) + `TimeScaleReference` (leap-second table id and version required), `threshold_witness`, `DomainPack` |
| `archive.py` | Bundle creation and verification | `create_bundle`, `verify_manifest`, schema `calibre.archive.manifest/1.0` |
| `standalone_verifier.py` | Copied into each bundle as `verify_bundle.py` | `verify(bundle)`; CLI prints `OK` or `FAILED` |
| `batch.py` | Deterministic replay profile `batch-v1` | `BatchProfile.replay` → ordered record digest + result digest |
| `capture_archive.py` | Migration from a PULSE capture directory | `archive_legacy_capture` (default regime `LAB`) |
| `references.py` | Effective-dated references | `EffectiveReference` (valid_from/valid_to), `ReferenceRegistry.resolve` (rejects ambiguity) |
| `source_pack.py` | Source lineage and allowed claims | `SourceOrigin`, `SourcePack.independent`, `allowed_claims`, `f1_reference_source_pack` |
| `admission.py` | LOG v1.0 admission log | `AdmissionEntry`, `AdmissionLogWriter`, `AdmissionLogReader.verify/replay` |
| `agents/` | A1–A5 reference "archetypes" | `TimingAgent`, `VehicleTelemetryAgent`, `SpatialAgent`, `SessionContextAgent`, `FeedSupervisorAgent` on `AgentArchetype` (rules AR-1…AR-10) |
| `contracts/catalogue.py` | 13 reference contracts | `C01_lap_time_consistency` … `C13_rule_regime_consistency` |
| `circuits/geometry.py` | Gates, survey uncertainty, effective-dated layouts | `Gate` |
| `specs/*.json` | JSON Schemas BUN, DEC, EE, IA, LOG, PACK v1.0 + `conformance_vectors.json` | — |

[Code: each file]

---

## 3. How an archive works, step by step

```mermaid
sequenceDiagram
    participant C as Caller
    participant A as create_bundle
    participant D as Bundle directory
    participant V as verify_bundle.py
    C->>A: files, archive_id, pack, regime, time scale
    A->>D: refuse if destination exists, then copy each file
    A->>A: size and sha256 per entry, sorted by path
    A->>D: write calibre-manifest.json with manifest_digest
    A->>D: copy standalone_verifier.py as verify_bundle.py
    Note over D: years later, no project code needed
    V->>D: read manifest, recompute manifest digest
    V->>D: re-hash every entry, check sizes and safe paths
    V-->>C: OK or FAILED with reasons
```

*Figure 1 — Bundle lifecycle.* **How to read it:** the top half runs once when the bundle is created; the bottom half can run anywhere with only Python installed. Creation fails if the destination already exists, so a manifest cannot be silently amended [Code: `archive.py`].

Manifest fields: `schema`, `archive_id`, `created_at`, `canonicalization`, `pack`, `data_regime`, `time_scale`, `execution_profile` (`batch-v1`), `evaluator_capsule` (`python-stdlib-verifier/1`), `reference_bindings`, `entries[{path, media_type, size_bytes, digest}]`, `manifest_digest` [Code].

`archive_legacy_capture` packages a PULSE capture as `<bundle>/raw/envelopes.jsonl`, `<bundle>/legacy/capture_manifest.json`, `<bundle>/pack/source-pack.json`, `<bundle>/references/effective-references.json` (empty) and optionally `<bundle>/legacy/entry_list.json`, defaulting to regime `LAB` "without upgrading its evidence claim" because legacy captures lack licence and lineage records [Code]. Command-line wrapper: `main/scripts/archive_capture.py`.

---

## 4. Policy-neutral guard bands

`threshold_witness(observed, threshold, observed_uncertainty, threshold_uncertainty)` returns `ABOVE_THRESHOLD`, `BELOW_THRESHOLD` or `INDETERMINATE` (|margin| ≤ combined uncertainty) and "intentionally does not return pass/fail" [Code: `durable.py`]. Example: a pit-lane speed of 80.05 km/h against an 80.0 km/h limit with ±0.1 km/h uncertainty is `INDETERMINATE`, not a violation. (An older document describes a "continuous sigmoid uncertainty witness"; the code implements this three-way classification instead [Doc: PROJECT_HISTORY ADR-011 vs Code].)

---

## 5. Source packs and allowed claims

`f1_reference_source_pack()` declares `F1_FOM_TIMING` as the root; `PITWALL` and `TRACINGINSIGHTS` both depend on it (so they are never independent); `INSTITUTIONAL_LOOP_A/B` are independent but require an institutional agreement. `independent(a, b, regime)` is true **only** in the `INSTITUTIONAL` regime with approved, lineage-disjoint origins. `allowed_claims` restricts what a regime may claim: `LAB` → demonstration and method development only; `PUBLIC`/`LICENSED` → feed-health monitoring and forensic support; `INSTITUTIONAL` adds "independent corroboration when proven" [Code: `source_pack.py`]. This formalises the project's position that public F1 data cannot provide independent corroboration.

---

## 6. Admission log (LOG v1.0)

An append-only, hash-chained log of `ATOM`, `FACT`, `GUARD`, `TICK`, `CONFIG`, `SCHEDULE`, `VOID` entries. Each entry's digest covers `seq`, `knowledge_time`, `entry_type`, `payload` and `previous_digest`; the reader verifies sequence continuity, non-decreasing knowledge time, chain links and digests, then can **replay** the log into an SIA `IntegrityEngine` [Code: `admission.py`]. This is the intended deterministic bridge from durable records to verdicts; PULSE itself persists through the SIA WAL instead.

---

## 7. Reference agents and contracts

The A1–A5 archetypes follow ten rules (AR-1 "emit observations only, never integrity grades", AR-2 deterministic atom IDs, AR-3 raw span references, AR-4 never invent time or scope, AR-5 windows close by data not wall clock, AR-6 no cross-agent imports, AR-7 fixes are new versions that supersede, AR-8 declared failure catalogue, AR-9 bounded buffers with explicit overflow diagnostics, AR-10 batch/live parity) [Code: `agents/base.py`]. The C01–C13 catalogue covers lap time, sector sum, pit speed, kinematics, telemetry alignment, position/track consistency, session status, incident timing, weather reporting and advisory, feed integrity, monitor health and rule-regime consistency [Code: `contracts/catalogue.py`].

These are **not** the PULSE runtime agents or contracts. The UI shows them under "Target Archetypes" and the Integrity Board's "ALL 13" toggle as a reference catalogue [Code: `AgentsPipelineView.tsx`, `IntegrityMatrix.tsx`]. An older decision log mentions a `LIB_TO_RUNTIME_CONTRACT` mapping; no such mapping exists in the code [Doc vs Code: grep].

---

## 8. Design decisions and alternatives

See [04](04-decision-log.md) D27. Alternatives to directory bundles include tar/zip archives with detached signatures, content-addressed stores (e.g. IPFS, OCI artifacts) or transparency logs. The choice of plain directories plus a copied verifier maximises inspectability with zero dependencies [Inferred]. Note that `canonical_json` here is a *subset* of RFC 8785 (Python `json.dumps` with sorted keys), whereas SIA's `canon.jcs` implements RFC 8785 number formatting; the two are not byte-identical for all floats [Code: `durable.py` vs `sia_core/canon.py`].

## 9. Evidence

23 test functions [Code: `main/calibre_core/tests/`]: tagged digests, guard-band neutrality, effective references, bundle verification without project dependencies, payload tamper detection, deterministic batch replay, non-independence of shared public lineage, legacy capture archiving as `LAB`, the 13 contracts, A1–A5 behaviours, admission-log chaining and tamper detection, and six historical scenarios (Abu Dhabi 2021 safety-car restart timing, Monaco pit-lane guard band, expired layout reference, Saudi 2021 deceleration anomaly, Austria 2023 post-finality amendment, Belgium 2021 red-flag voiding).

## 10. Limitations

- Not integrated with PULSE; no runtime path produces bundles automatically.
- No compression, signing or encryption; SHA-256 only.
- Two parallel agent/contract families (runtime vs reference) can confuse readers.
- The historical-scenario tests use constructed evidence, not the captures.
