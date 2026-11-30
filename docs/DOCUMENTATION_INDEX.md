# PULSE Documentation Index

This is the canonical map for a reader regaining technical ownership. It deliberately separates current implementation explanation, executable evidence, historical material, and the Obsidian lookup vault. Start with the handbook; do not begin with a generated file inventory.

## Source-of-truth hierarchy

| Question | First source | Then corroborate with |
|---|---|---|
| What does the checked-out system do now? | [Technical Ownership Handbook](handbook/README.md) and source referenced in its [evidence ledger](handbook/00-evidence-ledger.md) | Relevant tests and API/contracts. |
| What evidence supports a specific claim? | [Evidence ledger](handbook/00-evidence-ledger.md) | Named test, report, Git diff, or source location. |
| How did an architecture decision evolve? | [Historical development](handbook/14-historical-development.md) | Actual Git diffs and archived reports. |
| How do I run/read operational details? | [README](../README.md) and [runtime lifecycle](handbook/03-runtime-and-data-lifecycle.md) | `config.py`, compose, scripts, environment-specific validation. |
| What did a historical report claim? | `legacy/` or `reports/` document itself | Its date, input, command, and the current implementation. |
| Where is a file or dependency reference? | [Obsidian vault](obsidian-codebase-map/00%20-%20Start%20Here.md) | The actual file, not the generated note alone. |

## Recommended route

1. [Foundation and scope](handbook/01-foundation-and-scope.md)
2. [Complete system architecture](handbook/02-complete-system-architecture.md)
3. [Runtime and data lifecycle](handbook/03-runtime-and-data-lifecycle.md)
4. [PULSE backend](handbook/04-pulse-backend-deep-dive.md), [SIA](handbook/06-sia-deep-dive.md), and [CALIBRE](handbook/05-calibre-deep-dive.md)
5. [Agents](handbook/07-multi-agent-architecture.md), [streaming](handbook/08-kafka-and-flink.md), [persistence](handbook/09-persistence-and-reliability.md), [replay](handbook/10-replay-and-verification.md), and [frontend](handbook/11-frontend.md)
6. [Validation](handbook/12-research-and-validation.md), [decisions](handbook/13-architectural-decisions.md), [history](handbook/14-historical-development.md), and [learning guide](handbook/16-developer-learning-guide.md)

## Current explanatory material

| Material | Use it for | Important boundary |
|---|---|---|
| [Technical Ownership Handbook](handbook/README.md) | Source-referenced architecture, runtime, subsystems, trade-offs, history, learning. | It points to code/tests/history rather than replacing them. |
| [Forensic Audit](FORENSIC_AUDIT.md) | Quality assessment of the prior documentation, gap matrix, scope/validation record. | It audits documentation; it is not a product specification. |
| [README](../README.md) | Operational overview, setup, API/configuration orientation. | Use the handbook for deeper explanation and evidence qualification. |
| `architecture/` | Focused historical/current architecture notes. | Reconcile any claim with the handbook ledger/current code. |
| `decisions/`, `research/`, `validation/`, `METHODOLOGY.md` | Detailed decision/research/benchmark context. | Reports and named counts are dated evidence with stated conditions. |

## Obsidian vault

Open [`docs/obsidian-codebase-map/`](obsidian-codebase-map/) directly as an Obsidian vault.

- [Start Here](obsidian-codebase-map/00%20-%20Start%20Here.md) offers sequential and question-driven routes.
- [Canvas Guide](obsidian-codebase-map/Canvas%20Guide.md) explains the 18 boards, their colour/arrow language, and visual-validation limits.
- `Subsystems/` provides concise landing pages; the handbook provides deep narrative.
- `Files/` and `Audit/*.csv` are inventories/lookups, not primary evidence or tutorial prose.

## Historical and generated material

`legacy/`, historical results, archived scripts, `reports/`, and vault relocation/classification notes are preserved because they can establish what happened at a point in time. They are not automatically current instructions. The [history chapter](handbook/14-historical-development.md) and evidence grades tell readers how to use them safely.

## Claim-writing rule

Use the handbook’s convention: **A** = current code/configuration; **B** = test/report result; **C** = Git/history; **D** = interpretation; **E** = unknown. Never promote a report, screenshot, comment, default configuration, or generated file note into a stronger claim than its evidence supports.
