# PULSE Technical Ownership Handbook

This is the current, evidence-led explanation of the checked-out repository. It is deliberately separate from historical reports and generated Obsidian file notes: the handbook teaches the present implementation; reports preserve dated observations. Every substantial claim uses the [evidence ledger](00-evidence-ledger.md): **A** implementation, **B** test/report, **C** Git history, **D** interpretation, or **E** unknown.

## Recommended learning route

1. [Foundation and scope](01-foundation-and-scope.md) — problem, boundaries, objectives, vocabulary, and what PULSE does *not* claim.
2. [Complete system architecture](02-complete-system-architecture.md) — active versus optional/historical components and their interfaces.
3. [Runtime and data lifecycle](03-runtime-and-data-lifecycle.md) — startup, local replay, brokered live mode, and seek reconstruction.
4. [PULSE backend](04-pulse-backend-deep-dive.md) then [multi-agent architecture](07-multi-agent-architecture.md) — composition, contracts, findings, fusion, failure behavior.
5. [SIA](06-sia-deep-dive.md), [persistence](09-persistence-and-reliability.md), and [CALIBRE](05-calibre-deep-dive.md) — evidence, durability, and offline provenance boundaries.
6. [Streaming](08-kafka-and-flink.md), [replay](10-replay-and-verification.md), and [frontend](11-frontend.md) — operational execution and presentation.
7. [Validation](12-research-and-validation.md), [decisions](13-architectural-decisions.md), [history](14-historical-development.md), and the [learning guide](16-developer-learning-guide.md) — defend technical claims and continue ownership.

## Canonical chapters

| # | Topic | Chapter |
|---:|---|---|
| 0 | Claim/evidence rules and source map | [Evidence ledger](00-evidence-ledger.md) |
| 1 | Project foundation | [Foundation](01-foundation-and-scope.md) |
| 2 | Complete architecture | [Architecture](02-complete-system-architecture.md) |
| 3 | Runtime/data lifecycle | [Lifecycle](03-runtime-and-data-lifecycle.md) |
| 4 | PULSE | [Backend deep dive](04-pulse-backend-deep-dive.md) |
| 5 | CALIBRE | [CALIBRE deep dive](05-calibre-deep-dive.md) |
| 6 | SIA | [SIA deep dive](06-sia-deep-dive.md) |
| 7 | Multi-agent execution | [Agent architecture](07-multi-agent-architecture.md) |
| 8 | Kafka and Flink | [Streaming](08-kafka-and-flink.md) |
| 9 | Persistence/reliability | [State and durability](09-persistence-and-reliability.md) |
| 10 | Replay and verification | [Replay](10-replay-and-verification.md) |
| 11 | Frontend | [Cockpit/UI](11-frontend.md) |
| 12 | Research/validation | [Evidence limits](12-research-and-validation.md) |
| 13 | Decisions | [Architectural decisions](13-architectural-decisions.md) |
| 14 | Historical development | [History through diffs](14-historical-development.md) |
| 15 | Supporting systems | [Inputs/config/geometry/tools](15-supporting-subsystems.md) |
| 16 | Developer learning route | [Regain ownership](16-developer-learning-guide.md) |

The older concise notes in this directory remain useful orientation summaries. The chapters above are canonical for deep explanation. The Obsidian vault at `docs/obsidian-codebase-map/` is the visual counterpart; open that directory itself as the vault and start with `00 - Start Here.md`.
