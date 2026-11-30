# Developer Learning Guide: Regaining Technical Ownership

This is the recommended route for an owner who needs both a coherent mental model and the ability to answer detailed questions from the code. It intentionally moves from purpose → runtime → contracts → specialized evidence → operations, rather than starting with a large generated file index.

## A seven-session curriculum

| Session | Goal | Read | Trace / prove to yourself |
|---|---|---|---|
| 1. Establish the boundary | Explain what PULSE, SIA, CALIBRE, and the vault are. | handbook 01–02; ledger entries A-PULSE-01/A-SIA-03/A-CAL-02 | Draw the master architecture from memory and label active vs optional vs historical. |
| 2. Follow an event | Understand normalisation and recipient routing. | handbook 03–04; `contracts.py`, `topics.py`, `normalizer.py`, `main.py` | Trace one `LAP_COMPLETED` from envelope to normalised topic and exact agents. |
| 3. Follow a conclusion | Distinguish finding, PULSE assessment, and SIA assessment. | handbook 07 and 06 | Find one specialist finding, its fusion condition, and any integrity witness. |
| 4. Understand time/replay | Explain session/run/source identity and seek. | handbook 10; `replay/controller.py`, `replay/processor.py` | Explain why seek uses `publish=False` and a fresh run ID. |
| 5. Understand durability | Name which state survives what. | handbook 09; `wal.py`, Kafka sink/consumer loop | Compare an SIA record hash chain with a Kafka coordinate primary key. |
| 6. Understand operation/UI | Explain how the cockpit first loads and stays current. | handbook 11; `api.ts`, `App.tsx`, router | Map one SSE event to the component state it changes. |
| 7. Defend claims/history | State what is tested, measured, inferred, or unknown. | handbook 12–14; Git diffs/reports | Build one claim card with A/B/C/D/E evidence. |

## The first files to know well

1. `main/backend/pulse/main.py` — the composition root and exact runtime subscriptions.
2. `main/backend/pulse/contracts.py` and `topics.py` — message language and stream routing.
3. `main/backend/pulse/stream/normalizer.py` and `replay/processor.py` — the canonical entrance path.
4. `main/backend/pulse/replay/controller.py` — session/run/seek/reconstruction semantics.
5. `main/backend/pulse/state/store.py` and `api/router.py` — projection/serving boundary.
6. `main/backend/pulse/integrity/agent.py` and `integrity/bridge.py` — PULSE-to-SIA translation.
7. `main/sia_core_v3/sia_core/{contract,evaluator,engine,verdict,wal}.py` — evidence policy, evaluation, revision, persistence.
8. `main/frontend/src/{App,api}.tsx` — browser state/transport boundary.
9. `main/calibre_core/{durable,archive,admission}.py` — offline provenance and portable verification.

## Investigation recipes

### “Why did no dashboard impact appear?”

1. Confirm selected session/run and source mode in replay/live status.
2. Locate envelope ID and normalised topic; check normaliser counters/rejection.
3. Inspect the intended specialist agent's input/outcome metrics and findings.
4. Inspect whether Agent 06 emitted an integrity state/witness that prevents confirmation.
5. Inspect fusion inputs/status before looking at frontend filtering.
6. Check `StateStore`/API payload, SSE event, and finally React display state.

### “Why does history look different after a seek?”

1. Confirm a fresh run ID was created and old run retired.
2. Check target index/lap/time and checkpoint selection.
3. Confirm reconstruction called `publish=False` under local-only transport.
4. Inspect whether source envelope time/ingest time changes knowledge-time treatment.
5. Query SIA history/as-of rather than comparing only the current head.

### “Can I call this claim verified?”

1. Identify the claim exactly.
2. Find its implementation path (A), matching tests/reports (B), and relevant history (C).
3. State conditions and limitations.
4. If motive or deployment truth is not present, label it D or E.
5. Link the evidence; never use the word “verified” for a UI screenshot alone.

## How to use the Obsidian vault

Open `docs/obsidian-codebase-map/` as an Obsidian vault. Start at `00 - Start Here`, then the architecture/runtime notes; use Canvas boards as spatial orientation only after reading their linked handbook explanation. Use `Files/` and audit CSVs for lookup after you know the question. Treat classification/relocation notes and historical reference material as archive context.

The useful reading modes are:

- **Sequential learning:** this guide → foundation/architecture → runtime → components → validation/history.
- **Incident/debugging:** start with the run/session and runtime lifecycle; follow boundaries using the recipe above.
- **Design review:** start with the relevant decision record, then implementation ledger and tests.
- **Research discussion:** start with methodology/validation reports and source regime, then code/data/caveats.

## A maintenance checklist for documentation changes

- Cite source paths, classes/functions, and line references for nontrivial current claims.
- Distinguish code behaviour, test/report result, Git history, interpretation, and unknown.
- Update the relevant handbook chapter, ledger, Obsidian landing/link, and Canvas explanation together.
- Do not replace a historical document; mark it historical and preserve its useful path/context.
- Validate Markdown/wikilinks/canvas JSON/geometry and confirm only approved documentation files changed.
- Add an ADR when a new boundary, durability guarantee, or external dependency is introduced.

## What “ownership regained” looks like

You are ready for a detailed technical discussion when you can answer the following without hand-waving:

- What enters PULSE, in what shape, and how source regimes differ.
- How a typed envelope is classified, routed, analysed, integrity-evaluated, fused, stored, and displayed.
- Why agents, SIA, Kafka/Flink, SQLite, replay, and CALIBRE are separate.
- Which outcomes are source facts, derived findings, integrity conditions, UI fallbacks, or historical reports.
- What survives failures, how seek reconstructs state, and where each evidence chain starts/ends.
- Which claims are implementation-supported, experimentally recorded, historically known, inferred, or unknown.

That is the standard this handbook is designed to support—not memorising every file name.
