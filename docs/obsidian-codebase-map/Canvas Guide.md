# Canvas Guide: Reading the Architecture Boards

The Canvas boards are teaching diagrams, not executable specifications and not a substitute for source code. Each board explains one architectural concern. Read the accompanying handbook chapter before using a diagram to make a technical claim.

## Visual language

| Colour/role | Meaning | Reading rule |
|---|---|---|
| Blue | Source, ingress, active PULSE runtime | Solid left-to-right edges normally carry events/control. |
| Purple | Evidence, integrity, durable records | Follow only edges labelled evidence, revision, WAL, or query; integrity is not a tactical output. |
| Green | Serving/UI/observable operations | These nodes consume a projection/API; they do not authoritatively create source facts. |
| Orange | Optional infrastructure or external/provider boundary | Read labels/notes for mode and availability conditions. |
| Grey | Historical, archive, reference, or explicit non-runtime boundary | Do not infer it starts with the PULSE service. |
| Red | Failure, quarantine, DLQ, or limitation path | It is an intentionally visible degraded/exception path. |

Directional arrows describe a specific relation named on the edge: `event`, `query`, `persists`, `rebuilds`, `serves`, `tests`, or `historical context`. They do **not** mean every connected component invokes every other component synchronously.

## Board catalogue

| Board | Question it answers | Primary explanation |
|---|---|---|
| [[Canvas/Master Architecture.canvas]] | What is active, optional, external, or offline? | [Architecture](../handbook/02-complete-system-architecture.md) |
| [[Canvas/Complete Data Lifecycle.canvas]] | How does a datum move from regime/source to UI/evidence? | [Runtime lifecycle](../handbook/03-runtime-and-data-lifecycle.md) |
| [[Canvas/Runtime Pipeline Flow.canvas]] | Where do local and brokered paths diverge/reconverge? | [Runtime lifecycle](../handbook/03-runtime-and-data-lifecycle.md) |
| [[Canvas/Multi-Agent Architecture.canvas]] | Which agents receive which canonical families and when does fusion run? | [Multi-agent architecture](../handbook/07-multi-agent-architecture.md) |
| [[Canvas/Kafka and Flink Streaming Graph.canvas]] | What are raw/normalised/DLQ/idempotency contracts? | [Kafka and Flink](../handbook/08-kafka-and-flink.md) |
| [[Canvas/CALIBRE Core Relationship Graph.canvas]] | What does CALIBRE own and why is it not the live runtime? | [CALIBRE](../handbook/05-calibre-deep-dive.md) |
| [[Canvas/SIA Core v3 Dependency Graph.canvas]] | What are the SIA kernel layers? | [SIA](../handbook/06-sia-deep-dive.md) |
| [[Canvas/SIA Verification Architecture.canvas]] | How do DEC, evidence, evaluation, revision, and WAL relate? | [SIA](../handbook/06-sia-deep-dive.md) |
| [[Canvas/PULSE Backend Dependency Graph.canvas]] | How does PULSE compose operations, agents, and serving? | [PULSE](../handbook/04-pulse-backend-deep-dive.md) |
| [[Canvas/Replay Architecture.canvas]] | How do select/play/seek/checkpoint/rebuild work? | [Replay](../handbook/10-replay-and-verification.md) |
| [[Canvas/Frontend Component Graph.canvas]] | How do React views, REST, SSE, and integrity polling relate? | [Frontend](../handbook/11-frontend.md) |
| [[Canvas/Database and WAL Topology.canvas]] | Which state is operational, SIA-durable, or offset-idempotent? | [Persistence](../handbook/09-persistence-and-reliability.md) |
| [[Canvas/Dataset Lineage Graph.canvas]] | How should source/capture/corpus/report lineage be read? | [Supporting systems](../handbook/15-supporting-subsystems.md) |
| [[Canvas/Infrastructure and Execution.canvas]] | What is local versus optional Docker/Kafka/Flink infrastructure? | [Streaming](../handbook/08-kafka-and-flink.md) |
| [[Canvas/Legacy vs Active Code Map.canvas]] | Which areas are active versus historical/reference material? | [History](../handbook/14-historical-development.md) |
| [[Canvas/Test Coverage Graph.canvas]] | Which test strata support which claims? | [Validation](../handbook/12-research-and-validation.md) |
| [[Canvas/Verification and Research Evidence.canvas]] | How do code tests, reports, and interpretations differ? | [Evidence ledger](../handbook/00-evidence-ledger.md) |
| [[Canvas/Relocation Plan.canvas]] | What was moved/classified during reorganisation? | [Historical development](../handbook/14-historical-development.md) |

## Design rules used in the reconstruction

- One concern per board; the master board deliberately omits file-level dependency detail.
- Landscaped left-to-right flow for runtime/data diagrams, top-to-bottom layers for internal-kernel diagrams.
- Comparable runtime nodes have consistent dimensions; layer/title notes are visually distinct.
- Active/optional/historical status is written in node text, not encoded only by colour.
- Edge labels are short verbs/nouns. Crossing edges are avoided by using phase/layer hubs rather than connecting every node to every other node.
- A file or note link appears only when it supports the board’s question; Canvas is not a duplicate of the file inventory.

## Validation record and limitation

The documentation reconstruction validates every `.canvas` as JSON, checks unique node/edge IDs, validates edge endpoints and file targets, calculates pairwise bounding-box overlap, and records node/edge counts. It also reviews layout intent: directional tiers, consistent node sizes, labelled boundaries, and limited cross-layer edges.

No graphical Obsidian preview is available in this environment. Therefore this guide does **not** claim a human visual inspection inside Obsidian. Geometry and structural validation are a practical proxy, and a maintainer should open the vault once in Obsidian at a normal zoom level to confirm font wrapping and any renderer-specific edge routing.

See [the documentation audit](../FORENSIC_AUDIT.md) for the quality gap that prompted the redesign and [the evidence ledger](../handbook/00-evidence-ledger.md) for claim-strength rules.
