---
title: PULSE Technical Ownership Vault
status: CURRENT-EVIDENCE-LED
repository: E:/Caliberv2
---

# Start Here: PULSE Technical Ownership Vault

> Open `docs/obsidian-codebase-map/` itself as the Obsidian vault. This vault is a navigation and reference layer; the [Technical Ownership Handbook](../handbook/README.md) is the source-led learning path.

## Choose your route

### I am returning to the project and need the whole story

1. [Handbook: Foundation](../handbook/01-foundation-and-scope.md)
2. [Handbook: Complete Architecture](../handbook/02-complete-system-architecture.md)
3. [Handbook: Runtime Lifecycle](../handbook/03-runtime-and-data-lifecycle.md)
4. [Handbook: PULSE](../handbook/04-pulse-backend-deep-dive.md), [SIA](../handbook/06-sia-deep-dive.md), and [CALIBRE](../handbook/05-calibre-deep-dive.md)
5. [Handbook: Learning Guide](../handbook/16-developer-learning-guide.md)

### I am diagnosing a runtime or UI observation

1. [[09 - Execution and Runtime Flow]]
2. [[Subsystems/PULSE Backend]] → [[Subsystems/Multi Agent System]] → [[Subsystems/Integrity Bridge]]
3. [[Canvas/Runtime Pipeline Flow.canvas]] and [[Canvas/Multi-Agent Architecture.canvas]]
4. [Replay and verification](../handbook/10-replay-and-verification.md) or [Frontend](../handbook/11-frontend.md), as appropriate

### I am evaluating a claim, benchmark, or historical report

1. [Evidence Ledger](../handbook/00-evidence-ledger.md)
2. [[10 - Tests and Validation]] and [[11 - Historical Development]]
3. [Research and Validation](../handbook/12-research-and-validation.md)
4. [Historical Development](../handbook/14-historical-development.md)

### I need to find a specific file, dataset, dependency, or relocation record

Use [[03 - Complete File Index]], [[04 - File Dependency Map]], `Files/`, and `Audit/`. These are reference inventories: consult the underlying source/data file before treating a note as evidence.

## Mental model in five sentences

1. **PULSE** is the active FastAPI/replay/live/agent/projection/UI-serving system.
2. **SIA Core v3** is PULSE’s embedded, decision-scoped integrity kernel; it evaluates evidence conditions and revision history, not racing strategy.
3. **CALIBRE** is an adjacent offline provenance/archive/conformance toolkit, not the PULSE web-service runtime.
4. **Kafka/Flink** are implemented optional transport/normalisation infrastructure; local/replay uses the same later canonical handler semantics without requiring that cluster.
5. **StateStore**, SIA WAL, and Kafka-coordinate SQLite represent different state/durability roles. [Evidence Ledger](../handbook/00-evidence-ledger.md)

## Vault sections

| Section | Use |
|---|---|
| [[01 - Repository Overview]] / [[02 - System Architecture]] | Concise orientation to active boundaries. |
| [[06 - Database Architecture]] / [[07 - Dataset Lineage]] / [[08 - Environment and Configuration]] | Supporting fact lookup; validate present configuration/source claims against code/metadata. |
| [[09 - Execution and Runtime Flow]] / [[10 - Tests and Validation]] / [[11 - Historical Development]] | Runtime, evidence, and evolution bridges into the handbook. |
| `Subsystems/` | One-page landing notes for PULSE, agents, SIA, CALIBRE, streaming, frontend, replay, data, and infrastructure. |
| `Canvas/` | Eighteen single-concern diagrams. Read [[Canvas Guide]] first. |
| `Audit/` and `Files/` | CSV/file-note lookup material; not a tutorial or a substitute for source code. |
| `Classification/` and `12 - Relocation Mapping` | Historical migration/classification records, not current runtime topology. |

## Diagram entry points

Read [[Canvas Guide]] before a board. For orientation begin with [[Canvas/Master Architecture.canvas]], then [[Canvas/Runtime Pipeline Flow.canvas]], then the focused board for your question.

```text
System boundary      Master Architecture
Actual event path    Runtime Pipeline Flow
Agent/fusion path    Multi-Agent Architecture
Evidence integrity   SIA Verification Architecture
State/recovery       Database and WAL Topology + Replay Architecture
Brokered mode        Kafka and Flink Streaming Graph
```

## Evidence discipline

The handbook labels evidence as:

- **A** current implementation/configuration
- **B** test or retained execution report
- **C** Git/history
- **D** architectural interpretation
- **E** unknown

Avoid two common mistakes: calling a historical inventory count a current runtime fact, and calling a screenshot or configured default a live production guarantee. The [Forensic Audit](../FORENSIC_AUDIT.md) explains the prior documentation gaps and the reconstruction standard.

## Historical inventory note

The vault retains inventories, graphs, classification ledgers, migration mappings, reports, and legacy notes because they are useful forensic material. Counts and labels in those files are snapshots of the migration/validation work that produced them. Do not update them casually to match a new checkout; preserve the historical context and add a dated current evidence note where needed.
