# 14 — Research Context and Prior Art

> **Evidence note.** Entries marked **[Doc]** come from the project's own literature and patent review (`docs/research/RESEARCH_AND_PRIOR_ART.md`, retrievable from git history; summarised here, not re-verified against the original sources). Entries marked **[Inferred]** are standard references added by this documentation because the code clearly implements or resembles the idea; they are offered as context for a reader or examiner, not as claims the project made.

---

## 1. Where the project sits

The work combines three research areas:

1. **Motorsport race strategy and lap-time modelling** — the PULSE analytics (pace baselines, tyre degradation, pit windows).
2. **Stream processing and event-driven architecture** — Kafka, Flink, replay, idempotency.
3. **Evidence integrity, provenance and temporal data** — SIA (contracts, lattice verdicts, diagnosis, bitemporal hash-chained revisions) and CALIBRE (portable verifiable archives).

The project's own conclusion is that the defensible contribution lies in **open academic publication, reproducible benchmarking and systems engineering**, not in patents [Doc: PULSE-ADR-016].

---

## 2. Motorsport strategy literature (project review)

| Work | What it does | Relation to PULSE |
|---|---|---|
| Heilmeier, Graf, Betz, Lienkamp (2020), "Application of Monte Carlo Methods to Consider Probabilistic Effects in a Race Simulation for Circuit Motorsport", *Applied Sciences* 10 | Lap-wise stochastic race simulation with fuel, tyre wear, pit variance, probabilistic safety cars | Motivates circuit-specific pit loss and explicit uncertainty instead of global constants [Doc] |
| Heilmeier, Thomaser, Graf, Betz (2020), "Virtual Strategy Engineer: Using Artificial Neural Networks for Making Race Strategy Decisions in Circuit Motorsport", *Applied Sciences* 10(21) 7805 | Neural pit-strategy policy | PULSE keeps models inspectable and scopes strategy as advisory [Doc] |
| Piccinotti, Politecnico di Milano thesis, "Open Loop Planning for Formula 1 Race Strategy Identification" | MDP / UCT planning under stochastic safety cars and traffic | Global optimality needs multi-agent rollouts; hence `ADVISORY_LOCAL_PIT_WINDOW_ONLY` [Doc] |
| Catapult RaceWatch (industry) | Synchronised telemetry, positioning, timing, radio, video for race control | PULSE claims no hardware parity; differentiator is SIA [Doc] |

---

## 3. Statistical methods used, with standard references [Inferred]

| Method in code | Where | Standard reference |
|---|---|---|
| Median and MAD-based robust scale (×1.4826) | `RollingCleanAirPaceEstimator` | Hampel (1974); Rousseeuw & Croux (1993) |
| Split-conformal / empirical-quantile prediction intervals | `baseline_comparison.py` revised model, estimator error quantiles | Vovk, Gammerman & Shafer (2005), *Algorithmic Learning in a Random World*; Lei et al. (2018) |
| Inverse-variance (precision-weighted) shrinkage of slopes | `FuelCompensatedDegradationModel` | Empirical-Bayes pooling (Efron & Morris, 1975) |
| Stint/session block bootstrap for confidence intervals | `generalization_phase_j.py` | Künsch (1989) block bootstrap; cluster bootstrap |
| Leave-one-race-out evaluation, causal walk-forward | evaluation harness | Standard time-series cross-validation practice |

---

## 4. Stream processing [Inferred]

| Concept in code | Reference |
|---|---|
| Durable partitioned log, consumer groups | Kreps, Narkhede, Rao (2011), "Kafka: a Distributed Messaging System for Log Processing" |
| Stream processing with checkpoints and watermarks | Carbone et al. (2015), "Apache Flink: Stream and Batch Processing in a Single Engine"; Akidau et al. (2015), "The Dataflow Model" |
| Idempotent consumption keyed by offsets; exactly-once transactions | Kafka KIP-98 (idempotent and transactional producers) |
| Replay from a log to rebuild state | Event sourcing (e.g. Kleppmann, *Designing Data-Intensive Applications*, 2017) |

---

## 5. Integrity, provenance and temporal data

### 5.1 Concepts the SIA kernel implements, and their nearest prior art [Inferred unless marked]

| SIA mechanism | Code | Nearest prior art |
|---|---|---|
| Four-valued ordered verdict with AND = min / OR = max | `algebra.py` | Many-valued logics; Belnap (1977) "A useful four-valued logic" (note: Belnap's lattice is *not* a total order — SIA deliberately is) |
| Diagnosis by minimal hitting sets of conflicts, excluding only what all minimal diagnoses agree on | `evaluator.py::diagnose` | Reiter (1987), "A theory of diagnosis from first principles", *Artificial Intelligence* 32 |
| Independence from lineage closures; common-cause exposure by removing origins | `model.py::OriginRegistry`, resilience stage | Common-cause failure analysis in safety engineering; W3C PROV (2013) provenance graphs |
| Bitemporal valid time × knowledge time | `verdict.py::BitemporalIndex` | Snodgrass & Ahn (1985) temporal databases; SQL:2011 temporal tables |
| Hash-chained revisions | `verdict.py::make_record` | Haber & Stornetta (1991) time-stamping; append-only authenticated logs |
| Canonical JSON before hashing | `canon.py` | RFC 8785 JSON Canonicalization Scheme (2020) |
| Guard-banded thresholds (indeterminate within uncertainty) | `durable.py::threshold_witness`, contract `uncertainty` | Metrology guard-banding (ISO 14253-1 decision rules) |

### 5.2 Patent landscape (project review)

The project reviewed patents claim by claim and removed five previously mis-cited ones [Doc]. Verified overlaps it lists:

| Patent | Topic | Overlap noted by the project |
|---|---|---|
| US6020851A | Auto race monitoring system | live vehicle telemetry and positioning |
| US20080036587A1 | Race tracking system | live track-map rendering |
| US8713073B2 | Canonical schema for temporal data | valid/assertion time separation |
| US10445698B2 | Executable contracts on hash-linked records | computable contracts with immutable logs |
| US10614239B2, US11418345B2 | Cryptographically verifiable journal databases and digest proofs | hash-chained ledger and offline verification |
| US11567823B2 | Common-cause failure identification | origin dependency analysis |
| US11747360B2 | Cross-validating sensor modalities | multi-source fault isolation |
| US20180089328A1 | Quarantine of late/malformed metrics | late-evidence quarantine |
| US11943123B1 | Time-state analytics | watermark-bounded state spans |

Its scoring (not legal advice): broad platform 1.5/10, standalone SIA software 2.5/10, narrow hardware-interlock scope 4.0/10, with a recommendation not to file in the current software-only state, citing Indian Patents Act Section 3(k) and the 2025 CRI guidelines [Doc]. Who performed this review and whether counsel was consulted is **[Unknown]**.

---

## 6. Data sources and their terms (project review)

| Source | Project's stated position | Code reality |
|---|---|---|
| F1 live timing (`livetiming.formula1.com`, SignalR) | Public, unofficial; no paywall bypass; `.z` telemetry streams disabled by default | Implemented in runtime [Code] |
| F1 TV paywalled streams | Never accessed | No code for it [Code] |
| FastF1 | Used offline from cache for evaluation | `data/fastf1_cache/` [Code] |
| OpenF1, Jolpica | Offline caches; Jolpica described as CC BY-NC-SA | `data/openf1_cache/`, corpus scripts [Code] |

[Doc: RESEARCH_AND_PRIOR_ART]. The original charter excluded OpenF1 and required approved sources before live mode; see [04](04-decision-log.md) D25–D26 and the owner questions in [17](17-limitations-gaps-and-open-questions.md).

---

## 7. What an examiner might see as the research contribution

[Inferred from code and tests]

1. A deterministic, dependency-free integrity kernel that couples contract-based evidence evaluation, lineage-aware independence, conservative diagnosis, resilience analysis, finality with pre-admission quarantine, and bitemporal hash-chained revisions — with property tests for its invariants.
2. The integration of that kernel as a gate on analytical outputs in a streaming system (no confirmation without positive integrity evidence).
3. A causal, leakage-guarded evaluation protocol for lap-time baselines with calibrated intervals and abstention, reported honestly against naive baselines.
4. Engineering lessons: retrofitting durability, idempotency and security; the cost of integrity checking on throughput (SIA + WAL ≈ 89 % of replay time).

Weaknesses an examiner may raise are collected in [17](17-limitations-gaps-and-open-questions.md) and answered in [16](16-viva-faq.md).
