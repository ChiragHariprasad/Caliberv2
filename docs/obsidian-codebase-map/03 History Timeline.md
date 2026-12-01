---
title: History Timeline
tags: [caliber, history, git]
status: current
related: ["[[04 Decisions]]", "[[16 Gaps and Open Questions]]"]
---

# History Timeline

**TL;DR** — 40 commits between 2026-11-05 and 2026-11-30; the first commit is a 15.7k-line dump of an already-working PULSE v0.1, so pre-git history is unknown. Eras below are grouped by what the diffs changed. Canvas: `Canvas/08 Evolution Timeline.canvas`. Narrative and reconciliation with older history docs: [02-history-and-evolution](../02-history-and-evolution.md).

## Eras

| Era | Date | Commits | First appearance of… |
|---|---|---|---|
| E1 scaffold | 11-05 | `8404aee` | `pulse/{agents,api,stream,simulator,state,intelligence,testing}`, Flink SQL, React app, docs 00–11 (charter, ADR-001…020) |
| E2 replay + cockpit V1 | 11-05 | `7840c8a` `19e10d3` `bd6c354` `43d98a0` | `circuits/`, `replay/controller.py`, `sessions/registry.py`, first capture, acquisition scripts, benchmark runs 1–3 |
| E3 Kafka + SIA + CALIBRE | 11-12…13 | `badc07f` `ce6659e` `1d96aa0` `b928445` `a6f8e85` `ee08714` | `docker-compose.kafka.yml`, `stream/kafka_io.py`, `sia_core_v3/`, `pulse/integrity/`, `calibre_core/{archive,durable,standalone_verifier,…}`, `replay/processor.py` |
| E4 corpus + UI redesign | 11-14 | `24d63cf` `e50ac39` `3c1c6ed` `f3c63d4` | `calibre_core/{admission,agents,contracts,specs}`, `data/f1_corpus`, `data/fastf1_cache`, 9 OSM circuits, 7 captures, `frontend/src/components/{integrity,logic_lab,agents,replay,shell,trackside,shared}` |
| E5 docs | 11-22…23 | `9925090` `1297a09` | screenshots |
| E6 Phase H/I | 11-25…26 | `9f1af40` `0017377` `a130ef7` `e9dadbb` `5afd7b9` `b836b8b` `a24ff6c` `f5fbc6a` | `analytics/pace_and_tyre.py`, `sia_core/wal.py`, `analytics/baseline_comparison.py`, `api/security.py`, `CHANGELOG.md` |
| E7 Phase J + K | 11-27…28 | `148a6b5` `31a323b` `c28c88f` `232f9a3` `fbc05d3` `bc80bb0` `e4ad031` `e8d8063` `a7b7692` | `analytics/generalization_phase_j.py`, `data/openf1_cache`, `reports/phase_k_independent_audit/` |
| E8 reorg | 11-29 | `07283f7` | `main/`, `legacy/`, `redundant/`, old 714-file vault |
| E9 live timing | 11-29 | `d418732` | `stream/live_timing.py`, `stream/live_service.py`, `f1_live.py`, `f1_ui.py`, `lusail.json` |
| E10 docs | 11-30 | `240fe45`, PR #3 `22acdd6` | — |

Branches (all merged): `kafka-v2` → `1297a09`, `pulse-reconstruction` → `f5fbc6a`, `pulse-phase-j-rc` → `a7b7692`, `complete_rewamp` → `240fe45` [History].

## Replaced or reversed things (visible in diffs)

| Change | Commits | Note |
|---|---|---|
| `aiokafka` → confluent producer | `8404aee` → `badc07f` | EOS motive recorded, transactions unused |
| Original docs deleted twice, archived | `ee08714`, `f5fbc6a`, `07283f7` | original ADR table only in git |
| "No OpenF1" reversed | ADR-011 `8404aee` vs `31a323b` | rationale unknown |
| v1 UI components archived | `3c1c6ed`, `07283f7` | `legacy/historical_code/` |
| Hard-coded constants removed | `0017377`, `a130ef7`, `5afd7b9` | tests now forbid them |
| Durability + security retrofitted | `0017377`, `a24ff6c`, `148a6b5` | WAL, API key, CORS |
| Live public feed added | `d418732` | charter said live only after approval |

## Useful git commands (read-only)

```text
git log --reverse --date=iso --name-status
git show 8404aee:docs/09-decision-log.md
git log --diff-filter=A --format="%h %ad" -- main/sia_core_v3/sia_core/wal.py
git log -S get_groq_analyst --oneline
```

Related: [[04 Decisions]] · [[16 Gaps and Open Questions]]
