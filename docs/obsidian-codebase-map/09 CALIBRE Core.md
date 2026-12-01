---
title: CALIBRE Core
tags: [caliber, calibre, archive, verifier]
status: current
related: ["[[08 SIA Engine]]", "[[11 Data and Lineage]]", "[[16 Gaps and Open Questions]]"]
---

# CALIBRE Core (`main/calibre_core/`)

**TL;DR** — Companion library for portable, self-verifying evidence archives plus reference specifications (A1–A5 agents, C01–C13 contracts, JSON Schemas). **Not imported by the PULSE runtime**; used by `main/scripts/archive_capture.py` and its own tests. Narrative: [08-calibre-core-durability-and-verification](../08-calibre-core-durability-and-verification.md).

## File table

| Path | Role | Key symbols | Depends on |
|---|---|---|---|
| `__init__.py` | exports, adds `sia_core_v3` to path | — | — |
| `durable.py` | digests, canonical JSON subset, regimes, time scales, guard band, domain pack | `canonical_json`, `digest_json`, `validate_digest`, `DataRegime`, `TimeScaleReference`, `threshold_witness`, `DomainPack` | stdlib |
| `archive.py` | bundle create/verify | `create_bundle`, `verify_manifest`, `MANIFEST_NAME`, `SCHEMA` | `durable` |
| `standalone_verifier.py` | copied into bundles | `verify` | stdlib only |
| `batch.py` | deterministic replay digest | `BatchProfile.replay`, `BatchReplayResult` | `archive`, `durable` |
| `capture_archive.py` | PULSE capture → bundle | `archive_legacy_capture` | `archive`, `source_pack` |
| `references.py` | effective-dated references | `EffectiveReference`, `ReferenceRegistry` | `durable` |
| `source_pack.py` | lineage, allowed claims | `SourceOrigin`, `SourcePack`, `f1_reference_source_pack` | `durable` |
| `admission.py` | LOG v1.0 | `AdmissionEntry`, `AdmissionLogWriter`, `AdmissionLogReader.verify/replay` | `durable`, `sia_core` |
| `agents/base.py` | archetype SDK, rules AR-1…AR-10 | `AgentArchetype`, `RawSpanReference`, `Diagnostic` | `sia_core` |
| `agents/timing.py` | A1 | `TimingAgent` → `lap_record`, `sector_record`, `timing_speed` | base |
| `agents/telemetry.py` | A2 | `VehicleTelemetryAgent` → `vehicle_speed`, `kinematic_flags` | base |
| `agents/spatial.py` | A3 | `SpatialAgent` → `gate_crossing` | base |
| `agents/context.py` | A4 | `SessionContextAgent` → `session_state`, `weather_reading` | base |
| `agents/supervisor.py` | A5 | `FeedSupervisorAgent` → `feed_health` | base |
| `contracts/catalogue.py` | C01–C13 | `get_contract`, `list_all_contracts` | — |
| `circuits/geometry.py` | gates, layouts | `Gate` | — |
| `kafka_io.py` | re-export of PULSE Kafka I/O | — | `pulse.stream.kafka_io` |
| `specs/*.json` | JSON Schemas BUN, DEC, EE, IA, LOG, PACK; conformance vectors | — | — |
| `tests/*` | 23 test functions | — | — |

## Bundle layout produced by `archive_legacy_capture`

```text
<bundle>/
  calibre-manifest.json        schema calibre.archive.manifest/1.0, manifest_digest
  verify_bundle.py             copy of standalone_verifier.py
  raw/envelopes.jsonl
  legacy/capture_manifest.json
  legacy/entry_list.json       (if present)
  pack/source-pack.json
  references/effective-references.json   (empty list)
```

## Facts that contradict older docs

- Directory bundles, not `.tar.zst`; SHA-256 only; no BLAKE3; no domain-tagged prefixes.
- Guard band = three-way classification, not a sigmoid.
- No `LIB_TO_RUNTIME_CONTRACT` mapping.
→ [[16 Gaps and Open Questions]]

Related: [[08 SIA Engine]] · [[11 Data and Lineage]]
