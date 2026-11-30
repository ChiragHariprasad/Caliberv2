# Documentation Reconstruction Audit

> **Audit date:** 30 November 2026  
> **Scope:** documentation only. The application, tests, dependencies, infrastructure, databases, datasets, captures, and reports were read as evidence and were not edited.  
> **Primary rule:** implementation is the authority for present-tense behaviour; tests and preserved reports corroborate behaviour; Git diffs establish history; interpretations are labelled as such.

## Executive finding

The previous pass made the repository considerably easier to browse, but it did not meet the standard of a technical-ownership handbook. It created the right *shape*—an index, a ten-note handbook, a vault, file inventories, and eighteen Canvas files—but most explanations were summaries. The handbook's substantive chapters range from 381 to 935 words, rarely name the call sequence that implements a claim, and do not maintain a claim-by-claim evidence ledger. The Canvas files are valid and non-overlapping, but most are grids of same-sized file cards; they are navigation boards, not teaching diagrams with architectural layers, execution boundaries, or readable runtime paths.

This reconstruction preserves the useful organisation and the previous pass's honest cautions (notably that PULSE, SIA, and CALIBRE are distinct). It adds a source-referenced evidence ledger, a gap matrix, deeper handbook chapters, learning paths, diagram explanations, and a documented geometry review. It does **not** turn configuration or benchmark intent into a claim that a production cluster, live feed, or result is currently running.

## Method and evidence classification

| Mark | Meaning | Permitted phrasing |
|---|---|---|
| **A — implementation** | Directly read from current source/configuration. | “The code does …” |
| **B — executable evidence** | Test, benchmark, browser-validation record, or captured execution report. | “The test/report records …” |
| **C — history** | Git diff or preserved historical document. | “The change introduced …” |
| **D — interpretation** | Architectural explanation derived from A–C. | “The design appears intended to …” |
| **E — unknown** | Not established in repository evidence. | “The repository does not establish …” |

Evidence identifiers in the handbook resolve to [the ledger](handbook/00-evidence-ledger.md). A file path plus line reference is a location in the reviewed working tree; it is not a claim that the line has been executed in this environment.

## Investigation performed

1. Recorded the initial `git status --short`. It contained only the earlier documentation pass: `README.md`, `docs/DOCUMENTATION_INDEX.md`, the Obsidian startup/workspace notes, a new `docs/FORENSIC_AUDIT.md`, a new `docs/handbook/`, and a new `Canvas Guide.md`.
2. Read the prior handbook, index, README, vault landing/navigation notes, subsystem notes, and all eighteen Canvas JSON documents. Counted nodes/edges and checked pairwise rectangles for overlap.
3. Traced the live/replay pipeline from `pulse.main.lifespan` through `ReplayEventProcessor`, `StreamNormalizer`, topic handlers, agents, fusion, `StateStore`, REST/SSE, and the React client.
4. Traced SIA from PULSE's `IntegrityAgent` and bridge through `IntegrityEngine`, evaluator/ledger/index, canonical hashing, and `SIAWALStore`.
5. Traced CALIBRE's archive/admission/reference/contract boundary and verified that PULSE's FastAPI runtime does not import it as a live agent framework.
6. Inspected Kafka topic declarations, the Flink normaliser SQL and deployment manager, replay/seek mechanics, test modules, validation reports, and Git diffs for milestones rather than relying on commit subjects.

## Quality assessment of the previous output

### Canonical and handbook documents

| Document | Assessment | Why | Disposition in this reconstruction |
|---|---|---|
| `README.md` | Requires substantial expansion | Strong operational overview (about 7,281 words) but mixes implemented, configured, and validated claims; it is not an ownership curriculum and has no evidence grade per claim. | Retained as the practical entry point; handbook is now the explanatory authority. |
| `docs/DOCUMENTATION_INDEX.md` | Requires complete rewriting | A 564-word directory list did not tell an owner which source is canonical for a question, what is historical, or how claims are evidenced. | Rebuilt as a task-oriented map to handbook, vault, source, and historical records. |
| Prior `docs/FORENSIC_AUDIT.md` | Requires complete rewriting | 338 words, no document-level rubric, no gap matrix, no claim ledger, and no Canvas visual assessment. | Replaced by this audit; its useful preservation/scope warning is retained. |
| `handbook/README.md` | Requires substantial expansion | It was a sensible table of contents, but offered no learning routes, confidence vocabulary, or source-of-truth hierarchy. | Retained and expanded as the handbook landing page. |
| `handbook/01-foundation-and-scope.md` | Requires substantial expansion | Good plain-language distinction between components, but weak original-problem, system-boundary, and objective evidence. | Supplemented by foundation, architecture, and history chapters. |
| `handbook/02-runtime-and-data-flow.md` | Requires substantial expansion | It identified the right path, but it gave only two walkthroughs and omitted the contracts, state transitions, detailed replay/seek, and broker semantics needed to diagnose runtime behaviour. | Retained as the overview; deeper runtime, streaming, persistence, and replay chapters are linked. |
| `handbook/03-pulse-backend.md` | Requires substantial expansion | Correctly distinguishes deterministic specialist agents from LLM agents, but only sketches each agent and its actual data structures. | Supplemented by PULSE and multi-agent chapters. |
| `handbook/04-sia-core.md` | Requires substantial expansion | Accurate high-level kernel description, but the four-state algebra, scopes/times, evaluator choices, revision/finality, and SQLite recovery needed worked examples. | Supplemented by the SIA and persistence chapters. |
| `handbook/05-calibre-core.md` | Requires substantial expansion | Correct boundary statement, but insufficient explanation of portable bundles, source regimes, A1–A5/C01–C13 artifacts, and compatibility shims. | Supplemented by CALIBRE and supporting-systems chapters. |
| `handbook/06-frontend-operations.md` | Requires substantial expansion | At 438 words it could not teach the React view hierarchy, fetch/SSE flow, controls, or degraded/offline state. | Supplemented by the frontend chapter. |
| `handbook/07-history-and-decisions.md` | Requires substantial expansion | Names useful milestones but does not compare real before/after diffs, document trade-offs, or separate recorded motive from inference. | Supplemented by historical-development and decision chapters. |
| `handbook/08-validation-and-evidence.md` | Requires substantial expansion | It names evidence categories but does not map claims to tests/reports or teach limitations of the scientific evidence. | Supplemented by research-and-validation chapter and ledger. |
| `handbook/09-limitations-and-open-questions.md` | Acceptable but too small | The honest uncertainty list is valuable; it lacked links to the corresponding source boundaries and consequences. | Retained as the uncertainty register and linked from the new work. |
| `handbook/10-supporting-subsystems.md` | Requires substantial expansion | It compresses several independent systems—streaming, replay, data, configuration, and validation—into 593 words. | Split conceptually across specialist chapters. |

### Obsidian vault and navigational notes

| Note or group | Assessment | Finding | Disposition |
|---|---|---|---|
| `00 - Start Here.md` | Requires substantial expansion | Useful directions but a dense inventory snapshot is not a newcomer’s learning route; several exact counts are historical snapshots, not current guarantees. | Rewritten as progressive learning and quick-reference entry point. |
| `01 - Repository Overview.md`, `02 - System Architecture.md`, `09 - Execution and Runtime Flow.md`, `10 - Tests and Validation.md`, `11 - Historical Development.md` | Requires substantial expansion | They correctly point to systems but are summaries rather than bridges into evidence-backed explanations. | Retained as vault navigation and cross-linked to handbook chapters. |
| `03 - Complete File Index.md`, `04 - File Dependency Map.md`, audit CSVs, and `Files/**` | Acceptable reference inventory | Large, generated-style inventory useful for lookup, but not suitable as primary learning material. | Retained; labelled reference-only. |
| `05 - Classification Overview.md`, `12 - Relocation Mapping.md`, classification notes | Historically useful but should be read as archive | These record migration/classification work, not current runtime architecture. | Retained with historical boundary. |
| `06 - Database Architecture.md`, `07 - Dataset Lineage.md`, `08 - Environment and Configuration.md`, `13 - Unresolved Dependencies.md` | Requires substantial expansion | Useful raw facts, but insufficient causal explanation and unclear distinction between present configuration and historical inventory. | Cross-linked to dedicated handbook chapters. |
| `Subsystems/*.md` | Requires substantial expansion | Most are 178–699 words; only data acquisition/configuration/validation are longer. They identify files but seldom trace their runtime use. | Retained as landing pages; deeper handbook chapters supply narrative. |
| `Canvas Guide.md` | Requires complete rewriting | It claimed validation from parsing/geometry alone and did not explain the visual language or give per-board reading instructions. | Rewritten with a visual legend, scope, and validation record. |

### Canvas assessment

All eighteen files parse as JSON, have unique node/edge identifiers, have no missing edge endpoints, and have zero pairwise bounding-box overlaps in the pre-reconstruction geometry. That is necessary but not sufficient. Their common weaknesses were: uniformly sized file cards, implicit layers, labels that encode implementation trivia rather than intent, excessive cross-layer connections, and no separate explanation of whether a path is active, optional, local-only, or historical.

| Canvas | Assessment | Reconstruction goal |
|---|---|---|
| `Master Architecture` | Complete rewrite | Teach system boundaries before dependencies. |
| `Complete Data Lifecycle` | Complete rewrite | Separate source provenance, acquisition, runtime, durability, and presentation. |
| `Runtime Pipeline Flow` | Complete rewrite | Show the brokered/local fork and reconvergence. |
| `Multi-Agent Architecture` | Complete rewrite | Show Agent 01–04/06 inputs and Agent 05 fusion ordering. |
| `Kafka and Flink Streaming Graph` | Complete rewrite | Make raw/normalised/DLQ/idempotent-consumer contracts legible. |
| `CALIBRE Core Relationship Graph` | Complete rewrite | Make companion/offline boundary unambiguous. |
| `SIA Core v3 Dependency Graph` | Complete rewrite | Present kernel layers, not every source file as equal. |
| `SIA Verification Architecture` | Complete rewrite | Show DEC → evidence → evaluator → revision/WAL queries. |
| `PULSE Backend Dependency Graph` | Complete rewrite | Distinguish composition root, operational services, agents, and serving layer. |
| `Replay Architecture` | Complete rewrite | Show select/play/seek/checkpoint/local rebuild and output surfaces. |
| `Frontend Component Graph` | Complete rewrite | Show shell/views/API/SSE/state relationships. |
| `Database and WAL Topology` | Complete rewrite | Show the separate responsibilities of both SQLite stores. |
| `Dataset Lineage Graph` | Complete rewrite | Identify source regime and provenance boundaries. |
| `Infrastructure and Execution` | Complete rewrite | Separate local processes from optional Docker/Kafka/Flink infrastructure. |
| `Legacy vs Active Code Map` | Substantial rewrite | Keep as a classification/audit board, not runtime map. |
| `Test Coverage Graph` | Complete rewrite | Map test strata to claims and infrastructure qualification. |
| `Verification and Research Evidence` | Complete rewrite | Separate code tests, reports, benchmarks, and interpretations. |
| `Relocation Plan` | Historically useful; substantial rewrite | Retain only as an archived migration map with no implication of runtime ownership. |

## Documentation gap matrix

| Ownership question | Previous coverage | Missing evidence/explanation | Reconstruction location |
|---|---|---|---|
| Why PULSE exists and what it does not claim | Partial | Problem statement, system boundary, terms, success conditions | handbook 01, 02 |
| What actually starts and executes | Partial | Lifespan wiring, transport-mode branch, subscriptions, teardown | handbook 03 |
| How a source event becomes a dashboard update | Partial | `EventEnvelope`, normalisation/routing, agents, fusion, store, SSE | handbook 03, 04, 07, 11 |
| What “multi-agent” means here | Partial | Deterministic local processes, state/reset/failure and fusion relationships | handbook 07 |
| What SIA mathematically means | Partial | State lattice, scope/time alignment, DEC role evaluation, witnesses/finality | handbook 06, 09 |
| What persists across failure | Partial | SIA WAL schema/recovery versus Kafka-coordinate idempotency versus in-memory projections | handbook 09 |
| What Kafka/Flink actually does | Partial | Declared topic catalogue, optional deployment, Python fallback, delivery limits | handbook 08 |
| How replay differs from live | Partial | Run namespace, checkpoint, local-only seek, session/capture policy | handbook 10 |
| How frontend receives and represents state | Sparse | REST snapshot fallback, SSE callbacks, view hierarchy, control/auth caveat | handbook 11 |
| Whether CALIBRE is active runtime code | Partial | Explicit dependency direction, archive/admission/contract role | handbook 05 |
| How claims were tested or measured | Partial | Tests vs reports vs non-reproducible/historical evidence | handbook 12 |
| Why architecture changed | Sparse | Before/after diffs, documented motive vs inference, trade-offs | handbook 14, 13 |
| How a new maintainer should learn/diagnose | Missing | Ordered reading and concrete source-trace exercises | handbook 16 |
| How to read diagrams | Sparse | Legend, active/optional/historical convention, per-board explanations and geometry review | Canvas Guide, vault landing |

## Statements not upgraded to facts

- The repository contains Kafka/Flink infrastructure and reproduction records; it does **not** establish that a live cluster is currently healthy.
- `f1-live-current` and SignalR ingestion are implemented; it does **not** prove perpetual availability, a public provider SLA, or that every stream is licensed for all uses.
- Test/benchmark reports establish the recorded test conditions and outcomes, not a general production-SLA guarantee.
- The presence of a Groq wrapper does not make an LLM an active component of the deterministic PULSE execution path.
- Git diffs establish what changed. Unless a design note explicitly states a motive, the motive is marked interpretation rather than historical fact.

## Final validation plan

Before handoff, the reconstruction will check Markdown and wikilinks, Canvas JSON/edge/file targets, duplicate IDs, pairwise geometry, link destination existence, and `git diff --name-only` against the initial status. A graphical Obsidian preview is not available in this environment; the quality report will state that limitation rather than claiming a visual inspection that did not occur.
