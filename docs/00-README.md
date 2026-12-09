# Caliberv2 Documentation — Start Here

> **Updated 2026-12-10** after merging the agentic work with the audit remediation. New: [19](19-agentic-ai-layer.md), [20](20-merge-reconciliation.md). Files 01–18 describe the 2026-12-01 state; superseded statements carry a dated note.

This folder is the formal documentation of **Caliberv2**: **PULSE** (a Formula 1 race-intelligence streaming system on Kafka and Flink with six deterministic agents and Consequence Fusion), **SIA** (`sia_core_v3`, a hash-chained, bitemporal evidence-integrity engine) and **CALIBRE core** (a portable archive and verification library). It was rebuilt from the code and git history on 2026-12-01; older documents were treated as leads and checked against the code.

> **Evidence tags.** Every non-trivial claim carries one: **[Code]** verified in a file (path given), **[History]** observed in git (commit hash given), **[Doc]** stated only in an older document and not verified, **[Inferred]** reasoning with its basis stated, **[Unknown]** cannot be determined. Rationale that the project never recorded is labelled [Inferred] and listed as an owner question in [17](17-limitations-gaps-and-open-questions.md).

---

## Reading paths

### 5 minutes
1. [01-project-overview.md](01-project-overview.md) §1–§2 — what and why.
2. [03-system-architecture.md](03-system-architecture.md) Figures 1–2 — the shape of the system.
3. [17-limitations-gaps-and-open-questions.md](17-limitations-gaps-and-open-questions.md) §1 — what to be careful about.

### 30 minutes
1. [01-project-overview.md](01-project-overview.md) (all)
2. [03-system-architecture.md](03-system-architecture.md) (all)
3. [02-history-and-evolution.md](02-history-and-evolution.md) §2–§3
4. [06-pulse-agents-and-fusion.md](06-pulse-agents-and-fusion.md) §1, §7, §8
5. [07-sia-integrity-engine.md](07-sia-integrity-engine.md) §1–§6
6. [12-testing-validation-benchmarks.md](12-testing-validation-benchmarks.md) §5–§6
7. [16-viva-faq.md](16-viva-faq.md)

### Full read (for reports, viva preparation or an audit)
All files in numeric order, then the Obsidian vault for file-level navigation.

---

## What each file is for

| File | Purpose |
|---|---|
| [01-project-overview.md](01-project-overview.md) | Problem, motivation, audience, objectives, scope, outcomes mapped to objectives |
| [02-history-and-evolution.md](02-history-and-evolution.md) | 26-day history reconstructed from diffs: eras, timeline, decisions visible in history, disagreements with older history docs |
| [03-system-architecture.md](03-system-architecture.md) | Current architecture: products, layers, start-up wiring, data flow in both transport modes, deployment |
| [04-decision-log.md](04-decision-log.md) | 30 decisions with context, alternatives, rationale (tagged), consequences |
| [05-streaming-pipeline.md](05-streaming-pipeline.md) | Event contract, topics, partitioning, consumer loop, Flink job, replay and seek, live SignalR ingestion |
| [06-pulse-agents-and-fusion.md](06-pulse-agents-and-fusion.md) | Six agents, statistical models, the routing gap, fusion policy |
| [07-sia-integrity-engine.md](07-sia-integrity-engine.md) | SIA data model, lattice, contracts, five-stage evaluation, hash chain, bitemporal queries, quarantine, WAL, integration |
| [08-calibre-core-durability-and-verification.md](08-calibre-core-durability-and-verification.md) | Archive bundles, standalone verifier, source packs, admission log, reference agents/contracts |
| [09-api-and-security.md](09-api-and-security.md) | REST and SSE endpoints, security posture and its limits |
| [10-frontend.md](10-frontend.md) | React cockpit: data flow and the six views (with screenshots) |
| [11-data-captures-and-circuits.md](11-data-captures-and-circuits.md) | Captures (and what they really are), corpus, caches, lineage, circuit geometry |
| [12-testing-validation-benchmarks.md](12-testing-validation-benchmarks.md) | Test inventory and coverage, what the benchmark JSON shows, Phase K audit |
| [13-setup-configuration-operations.md](13-setup-configuration-operations.md) | Prerequisites, environment variable names, running, ports, hazards |
| [14-research-and-prior-art.md](14-research-and-prior-art.md) | Literature, methods, patents, data-source terms, research contribution |
| [15-glossary.md](15-glossary.md) | F1, streaming, PULSE, SIA and CALIBRE terms |
| [16-viva-faq.md](16-viva-faq.md) | 37 examiner questions with evidence-based answers |
| [17-limitations-gaps-and-open-questions.md](17-limitations-gaps-and-open-questions.md) | Limitations, Phase K defect status, old-doc discrepancies, unknowns, owner questions |
| [18-module-reference.md](18-module-reference.md) | Condensed file-by-file digest |
| [19-agentic-ai-layer.md](19-agentic-ai-layer.md) | The two LLM layers (Race Analyst, Agents v2), their guarantees and evaluation |
| [20-merge-reconciliation.md](20-merge-reconciliation.md) | How the local agentic line and the audit-remediation line were merged; which older statements it supersedes |
| [reports/](reports/) | Invention disclosure and two project reports |
| [DOCUMENTATION_INDEX.md](DOCUMENTATION_INDEX.md) | Redirect kept for older links |
| [screenshots/](screenshots/) | 22 UI screenshots from earlier validation runs |
| [obsidian-codebase-map/](obsidian-codebase-map/00%20Start%20Here.md) | Navigable vault (open the folder in Obsidian): module-level notes, wikilinks, canvases |

---

## How this documentation relates to other material

| Material | Status |
|---|---|
| `docs/obsidian-codebase-map/` | Companion to this folder: the vault is for exploring the code (file tables, links, canvases); these files are the formal narrative. They link to each other rather than repeat each other. |
| `README.md`, `CHANGELOG.md` (repository root) | Not part of this rebuild (outside `docs/`). Some statements there are superseded; see [17](17-limitations-gaps-and-open-questions.md) §3. |
| `legacy/historical_documents/`, `reports/phase_k_independent_audit/` | Historical evidence. Used as leads; contradictions recorded. |
| Previous `docs/` files (architecture, decisions, research, validation, methodology, handbook, forensic audit) | Folded into this set and removed; recoverable from git history (baseline commit on branch `docs-rebuild`). |

---

## Key facts at a glance

| Fact | Value |
|---|---|
| Git history | 40 commits, 2026-11-05 → 2026-11-30, full (not shallow) |
| Languages | Python 3.12 (backend, SIA, CALIBRE), TypeScript/React 19 (frontend), Flink SQL |
| Agents | 6 deterministic agents (4 specialists, integrity, fusion); no LLM in decision paths. Two LLM layers beside them (Race Analyst, Agents v2) propose and explain only ([19](19-agentic-ai-layer.md)) |
| Kafka | 3 KRaft brokers, RF 3, min ISR 2; 9 raw + 5 normalised topics in use; 70-topic catalogue |
| Integrity contracts at runtime | 5 (lap time, pit speed, sector time, driver position, weather) |
| Sessions | Captures rebuilt from real races (OpenF1/FastF1/Jolpica) plus labelled simulator channels, a Monaco simulation, previews and live ([20](20-merge-reconciliation.md) §2.8) |
| Circuits | 11 OSM-derived centrelines |
| Tests | 68 backend, 8 SIA and 4 CALIBRE test files (2026-12-10); see [12](12-testing-validation-benchmarks.md) |
| Headline science | Revised pace model PI95 ≈ 94 % on unseen 2023–24 races; not lower MAE than previous-lap on identical laps |
| Headline systems | Cold seek ≈ 15 s to event 36,321; WAL recovery 0.75 s; full pipeline 9.67 events/s |
