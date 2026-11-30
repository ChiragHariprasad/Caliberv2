# Historical Development: Architecture Through Diffs

This timeline is reconstructed from Git diffs and therefore describes **what changed** with high confidence. A commit subject can be a helpful signpost, but the statements below are grounded in the changed files. Reasons are only called historical fact when evidence says so; otherwise they are marked interpretation. [C-HIST-01, C-HIST-02, C-HIST-03, C-HIST-04, C-HIST-05]

## Milestone timeline

| Period / commits | Before | Actual change | New architectural consequence |
|---|---|---|---|
| 12–13 Nov: `badc07f` → `1d96aa0` | Earlier scaffold/fragmented functionality | Added PULSE data models/API, SIA bridge/state/tests, backend core agents/streaming/replay, CALIBRE archive boundary, UI surfaces. | A recognisable PULSE runtime with source-to-agent-to-API path and embedded integrity appeared. |
| 13–14 Nov: `ee08714`, `e50ac39`, `3c1c6ed`, `f3c63d4` | First runtime shape | Added/refined integrity bridge, browser validation, configuration/compose and circuit/frontend work. | Operational and visual system context became more explicit. |
| 26 Nov: `5afd7b9`, `b836b8b`, `a24ff6c`, `f5fbc6a` | Pipeline worked but had fewer research/reliability artifacts | Added six-baseline evaluation/ablation; replay/SIA indexing/canonicalisation/checkpoint improvements; Kafka/security hardening; canonical docs. | Validation, replay durability/performance, and operational posture became first-class. |
| 27 Nov Phase J: `31a323b`, `c28c88f`, `232f9a3`, `148a6b5`, `fbc05d3` | Phase-I/PULSE architecture | Added 17-race/generalisation and SIA semantic tests; replay decomposition/WAL recovery; Kafka/Flink/6-agent/WAL sustained validation; control/SSE hardening. | The repository accumulated evidence around explicit boundaries and larger scenarios. |
| 29 Nov: `07283f7` | Current code and docs dispersed after rapid evolution | Reorganised repository, added Obsidian vault/inventories/canvas notes and relocated historical/generated material. | Navigation improved, but new docs needed clear current-vs-historical boundaries. |
| 29 Nov: `d418732` | Replay/simulator-oriented source modes | Added live SignalR ingestion, live UI, session/circuit changes, and populated data/sidecar artifacts. | Live source became an implemented additional ingress path, without removing replay/local modes. |
| 30 Nov: `240fe45` | Reorganised system with documentation gaps | Large README/documentation update. | Created an operational overview but did not fully reconstruct ownership rationale/evidence links. |

## Milestone narrative

### From typed service scaffold to an executable analysis path

The early November diffs create the current boundary vocabulary: PULSE contracts/API, SIA integration/state, agents, streaming, replay, and CALIBRE archival support. Before this, those systems were not all visible in the current tree; after, an event could be represented, processed, analysed, served, and integrity-evaluated. The code changes are a stronger historical claim than the commit labels alone. [C-HIST-01]

**Interpretation:** the emergence of the bridge and state store suggests the project moved beyond individual algorithms toward a system that had to expose/trace their outputs. That is consistent with the files changed, but the owner's original product motive is not fully recoverable from diffs. [D-ARCH-02, E-OPEN-01]

### From direct processing to validation/recovery/operational concerns

The 26 November changes added explicit analytical validation, performance/replay/SIA hardening, Kafka security work, and canonical documentation. The changed test files and benchmark reports show an architectural concern with evaluating claims and failure behaviours, not merely adding visible features. Replay changes in particular address scope indexing, canonicalisation, cloning, and checkpoint fallback; this aligns with the present design where seek is a controlled reconstruction. [C-HIST-03, A-PULSE-05]

### Phase J: larger evidence and boundary hardening

The Phase J sequence spread work across generalisation data/tests, replay/WAL behaviour, Kafka/Flink sustained validation, and security/SSE acceptance tests. Its historical significance is that the same conceptual pipeline was examined under more scenarios and operational edges. It does not prove a universal production-quality result; the reports/tests have their own conditions. [C-HIST-04, B-KAFKA-01, B-RESEARCH-01]

### Reorganisation and live ingestion

The 29 November reorganisation separates active, legacy, redundant, and vault/reference material. The subsequent live-ingestion diff adds `live_service.py`, `live_timing.py`, frontend live view/API changes, session registry changes, and SignalR-oriented tooling. This establishes an actual new input path. It does not erase the older replay/capture path or establish that every live provider stream is always available. [C-HIST-05, A-PULSE-09]

## Before/after architecture comparisons

| Concern | Earlier/currently historical shape | Current shape | Benefit | Cost |
|---|---|---|---|---|
| Input modes | Simulation/replay-centred | simulation, capture replay, and live SignalR converge on envelopes | Broader sources and shared downstream semantics | provenance/licensing/availability distinctions become crucial. |
| Replay | Linear playback oriented | run namespace, checkpoints, local-only seek reconstruction | Auditable navigation and isolation | state/checkpoint/WAL complexity. |
| Integrity | Bridge introduced then hardened | SIA contracts/ledger/revisions/WAL and API inspection | Explainable evidence condition and history | separate conceptual kernel/contract authoring. |
| Evaluation | Basic functionality | baselines, ablation, generalisation reports | More defensible research narrative | bounded datasets/protocols must not be oversold. |
| Documentation | scattered docs and reports | index/vault/handbook attempt | Navigability and history visibility | risk of inventories replacing understanding. |

## Historical evidence to consult

- Use `git show --stat`/diffs for the commits listed above when you need to prove a change.
- Use `reports/historical/` and `legacy/` as archived claims/artifacts, not as current operational instructions.
- Use `reports/phase_k_independent_audit/` as preserved demonstration/reproduction evidence with its date/environment constraints.
- Use current code and tests for present behaviour, even when an old report tells a different story.

## Unresolved history

The repository does not fully answer why particular alternatives were rejected, which deployment was the original target, or how the owner prioritised research versus production operation at each stage. These are genuine E-grade gaps. Future maintainers should add decision records rather than letting another large implementation period become a narrative archaeology exercise. [E-OPEN-01, E-OPEN-02]

**After this chapter, an owner should be able to discuss concrete architectural milestones without mistaking commit messages for evidence of motive.**
