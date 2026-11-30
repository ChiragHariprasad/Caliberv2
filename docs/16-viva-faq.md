# 16 — Viva / Examiner FAQ

> Answers are short and point to the evidence. Where the honest answer is "not proven" or "unknown", it says so.

## A. Purpose and scope

**1. What problem does the project solve, in one sentence?**
It explains how race events change each driver's competitive situation and, separately, certifies whether the evidence behind each conclusion is adequate and provably unchanged — see [01](01-project-overview.md) §2.

**2. Who is the user?**
Intended: race strategists and analysts (cockpit) and integrity reviewers (audit views). Actual: researchers and examiners; the system has not been deployed for a team [Doc: charter; Code: no deployment configuration beyond local Docker].

**3. What are PULSE, SIA and CALIBRE, and how do they relate?**
PULSE is the streaming application; SIA is the integrity kernel embedded in PULSE's Agent 06; CALIBRE is the research umbrella and an archive library that the runtime does not use — [03](03-system-architecture.md) §1.

**4. Is any of the data real?**
The live mode consumes the real public F1 timing feed. The offline evaluation uses real FastF1 and OpenF1 race data. All ten replay captures are synthetic or lab-composed (identical generated driver grids, even for 2021 races) — [11](11-data-captures-and-circuits.md) §2.

**5. What is explicitly out of scope?**
Video, radio, mechanical diagnosis, energy models, automatic pit calls, penalties, and claiming a replay is live [Doc: charter]; globally optimal strategy [Code: `is_globally_optimal = False`].

## B. Architecture choices

**6. Why Kafka instead of function calls or a simple queue?**
Recorded rationale: independent scaling, replayability, fault isolation, no direct dependency chain (ADR-003). In practice all agents still run in one process, so the realised benefits are durable replayable logs, consumer-group recovery and broker fault tolerance (tests T1–T10) — [04](04-decision-log.md) D01.

**7. What does Flink actually do?**
Validates that `event_id` and `event_type` exist, de-duplicates by `event_id` (first record, 5-minute state), and routes 9 raw topics to 5 normalised topics. No event-time logic or feature computation, although that was the original intent — [05](05-streaming-pipeline.md) §5.2.

**8. Then why keep Flink?**
The repository does not record why it was kept after its role shrank **[Unknown]**. It does provide checkpointed, independently restartable normalisation that is exercised in reliability tests; it can be switched off (Python fallback) — [04](04-decision-log.md) D05.

**9. Is the pipeline exactly-once?**
No. The runtime is at-least-once with idempotent consumption: manual offset commits after processing plus a SQLite table of processed `(topic, partition, offset)`. Kafka transactions are tested against the broker (T5) but the transactional processor class is unused — [05](05-streaming-pipeline.md) §4.

**10. How is ordering per driver guaranteed?**
Raw topics are partitioned by a driver slot; but Flink re-keys normalised topics by `event_id`, so per-driver order is not guaranteed after Flink (Phase K DEF-08). SIA's evaluation is order-insensitive within a knowledge instant (property test), which mitigates this for integrity — [07](07-sia-integrity-engine.md) §10.

**11. Why SSE and not WebSockets?**
Not recorded **[Unknown]**. SSE suits one-way push, reconnects natively, supports `Last-Event-ID` resume (implemented with a 500-event buffer) and needs no dependency — [09](09-api-and-security.md) §3.

**12. What happens if Kafka or Flink is down?**
Kafka down in `KAFKA` mode: start-up fails (fail-fast). Flink down: backend falls back to the Python normaliser unless `PULSE_FLINK_REQUIRED=true`. `MEMORY` mode needs neither — [03](03-system-architecture.md) §4.

## C. Agents and analytics

**13. Are the agents AI?**
No. They are deterministic event handlers with statistical models; no machine learning and no LLM in any decision path. A Groq LLM client exists but has never been called — [06](06-pulse-agents-and-fusion.md) §1.

**14. Why five (now six) agents rather than one model?**
Recorded: each has a measurable domain; fusion must be deterministic and revisable (ADR-005/006). This buys explainability and testability. An ablation of *agents as units* was not done; ablations cover model components and the integrity gate — [04](04-decision-log.md) D09.

**15. How does fusion decide CONFIRMED?**
No conflicts, empirical calibration, and either a healthy-and-final integrity verdict or independent corroboration. A missing integrity alert never confirms — [06](06-pulse-agents-and-fusion.md) §8.4.

**16. Is the "1–3 lap forecast" a statistical forecast?**
No. The horizon is fixed at two laps and the position range is a fixed rule (e.g. −1 to 0 when in traffic); only the time-gain range comes from the models — [06](06-pulse-agents-and-fusion.md) §8.6.

**17. How do you avoid data leakage in the lap-time evaluation?**
Predictions are made before each lap is observed (causal), intervals between cars are reconstructed from crossing order using only earlier cars, regression coefficients are fitted on training folds only, and a test asserts zero future leakage — [12](12-testing-validation-benchmarks.md) §5.1; `test_zero_future_leakage_across_all_6_baselines`.

**18. Does your model beat the baselines?**
On each model's own predicted laps it has the lowest MAE (0.509 s LORO). On *identical* laps the naive previous-lap predictor has lower MAE (0.486 vs 0.529 s on unseen 2023–24 races). The model's real advantage is well-calibrated, narrower 95 % intervals (94.4 % coverage, 3.28 s width) and abstention on unstable laps — [12](12-testing-validation-benchmarks.md) §5.2.

**19. Are there known bugs in the evaluation?**
Yes: wet-compound detection never matches (DEF-05) and the red-flag detector matches "CHEQUERED FLAG" (DEF-06), so wet and interruption stratifications are unreliable — [12](12-testing-validation-benchmarks.md) §5.4.

**20. Does the live service use the evaluated model?**
Partly. Agent 03 uses the same estimator but without the evaluation-only interval wrapper (DEF-07). Agent 04's lap-based learning does not run in the live service because `LAP_COMPLETED` is not routed to it — [06](06-pulse-agents-and-fusion.md) §7.

## D. SIA integrity engine

**21. What does "HEALTHY" actually guarantee?**
That for the contract, at knowledge time K, all required roles had in-scope, fresh, agreeing evidence, constraints held, and required corroboration/resilience were met. It does not guarantee the underlying world is correct — only that the evidence meets the contract — [07](07-sia-integrity-engine.md) §3.

**22. Why a four-state total order? Isn't information lost?**
Yes, by design: `AND(UNKNOWN, SUSPECT) = UNKNOWN`. The full multi-dimensional detail (roles, witnesses, envelope, resilience, finality) is kept in the verdict content; the decision to keep the scalar lattice is PULSE-ADR-010. Fusion currently uses only the scalar (DEF-03) — [04](04-decision-log.md) D13.

**23. How is "independent source" defined?**
Two observations are independent only if the dependency closures of their origins are disjoint in the lineage graph. Public F1 sources all descend from the official timing feed, so they never corroborate each other; in practice runtime corroboration depth is 0 — [07](07-sia-integrity-engine.md) §2.

**24. How does diagnosis avoid blaming the wrong source?**
It enumerates minimal sets of at most *f* origins explaining all conflicts and excludes an observation only if every minimal explanation excludes it; with two disagreeing sources it reports ambiguity rather than choosing (Reiter-style diagnosis) — [07](07-sia-integrity-engine.md) §5.

**25. What is "bitemporal" here, concretely?**
Each verdict revision has a valid-time timeline and a knowledge time; `as_of(decision, K)` returns what was concluded with knowledge up to K, and the ledger forbids knowledge-time regression so past answers never change — [07](07-sia-integrity-engine.md) §6.

**26. What does the hash chain prove, and what not?**
It proves that the stored revision history has not been altered or reordered since it was written (tests detect tampering and reordering). It does not prove who wrote it (no signatures) and does not protect against an attacker who rewrites the whole chain and database — [07](07-sia-integrity-engine.md) §11.

**27. What happens to evidence that arrives after a decision is final?**
It is quarantined before admission and logged (`POST_FINALITY_QUARANTINED`); the final verdict and its hashes do not change. The fact-level check ignores scope (residual DEF-01) — [07](07-sia-integrity-engine.md) §7.

**28. Is SIA domain-specific?**
The algebra and evaluator are generic; scope field names are F1-specific. A test runs a clinical ICU telemetry contract at session scope — [07](07-sia-integrity-engine.md) §2.

## E. Durability, replay, performance

**29. What survives a crash?**
SIA ledger, decisions and revision chains (SQLite WAL) and the processed-offset table. Display state, findings, assessments and replay checkpoints are in memory and are rebuilt by replay — [04](04-decision-log.md) D18.

**30. How fast is seeking and recovery?**
Cold seek to event 36,321 of 72,642: ~15 s (89 % in SIA + WAL); warm seeks 0.3–1.2 s; WAL restart recovery 0.75 s with exact hash match — [12](12-testing-validation-benchmarks.md) §6.

**31. What is the end-to-end throughput?**
Broker alone: tens of thousands of messages per second. Full pipeline with Flink, six agents and SIA WAL: 9.67 events/s, p95 latency ~72 s in a 110 s sustained test — far below a full race's event rate; integrity persistence is the bottleneck — [12](12-testing-validation-benchmarks.md) §6.

## F. Security, ethics, data rights

**32. Is the API secure?**
Mutating endpoints need a shared API key when exposed; start-up fails closed on unsafe configuration. Read endpoints and SSE are unauthenticated; no users/roles; plaintext Kafka — suitable for local research only — [09](09-api-and-security.md) §4.

**33. Is using the live timing feed and OpenF1 data allowed?**
The project's review calls the live feed public but unofficial and says no paywall is bypassed; the original charter required approved sources and excluded OpenF1. The legal position is not documented in the repository — owner question in [17](17-limitations-gaps-and-open-questions.md).

**34. Were the captures' false "FIA official" claims fixed?**
At load time: the replay loader relabels them and keeps the original claim in the payload; the files themselves still carry the old claims — [05](05-streaming-pipeline.md) §6.1.

## G. Process and evidence

**35. How was the code written, and how do you know it works?**
Per the owner, mostly by AI coding agents. Evidence of function comes from 288 test functions, committed benchmark JSON, an independent-style audit (Phase K: 35/47 claims reproduced, 12 partially, 0 contradicted) and this documentation's code reading. Tests were not re-run for this documentation — [12](12-testing-validation-benchmarks.md).

**36. What would you change first?**
Route `LAP_COMPLETED` to Agent 04 and race events to Agent 03; forward multi-dimensional integrity content to fusion; fix DEF-02/04/05/06; make the UI send the API key and honour data regimes in its wording; integrate the calibrated interval into the live estimator; make SIA persistence incremental — derived from [17](17-limitations-gaps-and-open-questions.md).

**37. What is novel?**
See [14](14-research-and-prior-art.md) §7: the combination of contract-based, lineage-aware, bitemporal, hash-chained integrity verdicts used as a confirmation gate in a streaming analytics system, with property-tested invariants and honest causal evaluation. Individual mechanisms have prior art.
