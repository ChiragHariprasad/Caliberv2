# Research and Validation: What the Evidence Supports

The repository contains a substantial mix of unit tests, integration tests, retained benchmark JSON, browser screenshots, and historical reports. That is valuable—but only if each result is read at the correct strength. This chapter explains what the validation apparatus measures, how to reproduce/inspect it, and what it does not establish. [B-PIPE-01, B-SIA-01, B-RESEARCH-01, B-E2E-01]

## Validation strata

| Stratum | Main evidence | Question it can answer | Boundary |
|---|---|---|---|
| Core correctness | SIA/CALIBRE/backend unit and property tests | Does specified code produce expected output for supplied inputs? | Does not prove external input truth or production capacity. |
| Integration/vertical slice | backend pipeline/replay/live/Kafka tests | Do selected components interoperate under fixtures/test infrastructure? | Environment configuration and optional services matter. |
| Scientific/analytical evaluation | baseline, ablation, generalisation scripts/reports | How did the named method perform on the recorded data/protocol? | Generalisation depends on data, labels, causal assumptions, and methodology. |
| Operational benchmark | replay/Kafka sustained/latency reports | What was measured under the recorded hardware/config/workload? | Not a permanent SLA. |
| Browser/e2e evidence | screenshots, demo/reproduction reports | Was a documented UI scenario demonstrated at a recorded time? | Not a substitute for test assertions or current deployment health. |
| Documentation validation | link/canvas/geometry checks | Is the knowledge base navigable and structurally coherent? | Does not prove software behaviour. |

## Test architecture

The SIA suite includes core, property, formal invariant, phase-semantics, hardening/durability, and domain-independence tests. These establish deterministic kernel contracts: scope/time/evaluator/algebra/finality/WAL behaviour under defined cases. The CALIBRE suite checks agent/contract behavior, archive durability/provenance, and named historical scenarios. Backend tests span contracts, agents, fusion, integrity, streaming/Kafka, replay, API, security, fault injection, acquisition provenance, browser cockpit, and analytical baselines. [B-SIA-01, B-CAL-01, B-PIPE-01, B-REPLAY-01, B-LIVE-01, B-KAFKA-01]

The practical way to learn from a test is not merely to count it. Pick the test name that names your claim, read its setup, identify the input contract and expected assertion, then find the production entry point it invokes. A test called `test_scenario_*` may be a superb regression example without constituting independent empirical evidence about that real-world event.

## Analytical/benchmark artifacts

The repository includes baseline comparison, ablation study, phase-J generalisation, replay, and Kafka sustained benchmark artifacts alongside scripts under `main/scripts/`. The code names causal intervals, bootstrapping, clean-air/pace modeling, and ablation variants; reports preserve the numerical result of a run. Use both together: the script explains method/configuration and the result records one execution. [B-RESEARCH-01]

When reporting a result, state:

1. the artifact path and generation script;
2. source/cache/data regime and date span;
3. unit of analysis and exclusions;
4. metric and comparison/baseline;
5. uncertainty/interval methodology if recorded;
6. whether it is a test, a benchmark, or a scientific validation report;
7. limitations/selection effects.

Without these, a headline metric becomes a claim about a system rather than an observation about a protocol.

## Historical and live data caution

Historical captures, FastF1/OpenF1 caches, live SignalR translation, and simulation are not interchangeable source regimes. The code and metadata expose provider/licence/provenance fields and CALIBRE supplies source-pack vocabulary. A capture can be valuable for deterministic replay while still being lab-composed or derived from shared public sources. Do not describe its evidence as independently corroborated merely because two modules consumed it. [A-PULSE-05, A-CAL-01]

Live ingestion code and browser demonstration material prove that an integration was implemented/tested under recorded conditions. They do not establish perpetual availability, provider permission/SLA, or that a current run is receiving every stream. [A-PULSE-09, B-LIVE-01, B-E2E-01, E-OPEN-02]

## Reproducibility workflow

1. Begin with the relevant report and identify the script/test named by it.
2. Inspect the script's arguments, cache/data paths, environment/infrastructure prerequisites, and output path.
3. Verify the data/capture manifest and source regime before comparing results.
4. Run the smallest applicable test first; use infrastructure-dependent tests only in a suitable environment.
5. Save a new result separately and compare exact settings; do not overwrite historical reports to make numbers look current.
6. Report discrepancy as a difference in environment/input/code/version until traced—never silently update documentation figures.

## What remains unproven

- There is no repository-only proof of a production deployment/SLA, independently governed data source, or long-term operational retention plan. [E-OPEN-02]
- No finite benchmark suite proves future-race performance or causality outside its stated protocol. [E-OPEN-03]
- A passing test covers its defined condition, not every branch/subsystem interaction absent from the test. [B-PIPE-01]

## Developer learning checkpoint

For one dashboard assertion, create a mini claim card: *source type → envelope event ID → responsible agent → finding/assessment → integrity status/witnesses → test/report evidence → limitation*. If any arrow is missing, call the result provisional in your explanation.

**After this chapter, an owner should be able to defend what has been tested/measured, reproduce the evidence path, and stop short of claims the repository cannot support.**
