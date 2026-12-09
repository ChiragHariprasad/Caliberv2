# Fusion and SIA: diagnosis and fix (Phase 3)

Step A (diagnosis) was written before any Phase 3 code change. Evidence comes from
`main/scripts/golden_replay.py` runs at the Phase 2 checkpoint (`a7e947e`); the raw JSON is in
`phase2/` and `baseline/`.

## A1. Runtime contracts (`main/backend/pulse/integrity/contracts.py`)

| Contract | Scope | Evidence roles | Reference facts | Independence demanded | Fault model | Freshness (soft/hard) | Slot deadline + lateness |
|---|---|---|---|---|---|---|---|
| lap_time | DRIVER_LAP | lap_record | lap_start, session_t0 | none (corroboration INFORMATIONAL) | budget 1, resilience 0 | 10 s / 30 s | 15 + 60 s |
| sector_time | SECTOR | sector_record | none | none | budget 0, resilience 0 | 10 s / 30 s | 15 + 45 s |
| driver_position | DRIVER_LAP | position_report | none | none | budget 0, resilience 0 | 15 s / 45 s | 20 + 60 s |
| weather_observation | SESSION | weather_reading | none | none | budget 0, resilience 0 | 60 s / 120 s | 30 + 120 s |
| pit_speed | SECTOR | timing_speed, vehicle_speed, configured_distance | track_geometry, calibration_bias | MANDATORY corroboration (source depth 1) + resilience 1 | budget 1, resilience 1 | 5 s / 15 s | 10 + 30 s |

## A2. What actually produces DEGRADED

**The hypothesis in the brief is refuted.** The brief proposed that single-origin captures fail
independence requirements and that the evaluator reports this as DEGRADED. Four of the five contracts demand
no independence. In `sia_core/evaluator.py` (lines ~661-690), `COMMON_CAUSE_EXPOSURE` is an
informational resilience witness. It only lowers state when `resilience_requirement > 0`
(pit_speed only), and then only to SUSPECT. It is computed only when the decision was HEALTHY at tuple completion.

Measured witness sets on every DEGRADED verdict:

| Replay | DEGRADED | Witness set on those verdicts |
|---|---|---|
| Las Vegas | 348 / 495 | 345 × `{COMMON_CAUSE_EXPOSURE}` only; 3 × `{COMMON_CAUSE_EXPOSURE, LATE_EVIDENCE_ADMITTED}` |
| Monaco | 884 / 1,799 | 100% primary witness `COMMON_CAUSE_EXPOSURE` (see `phase2/f1-2026-monaco-sim.json` → `degraded_witness_sets`) |

There is no witness that could cause DEGRADED. The witness-chain trace explains why. I traced 40 Las Vegas DEGRADED verdicts (25 lap_time plus 15 of other contracts) role by role, using the timelines in each verdict.
`_leaf_timeline` (evaluator.py:292) adds `HEALTHY → SUSPECT` at `latest_obs + soft_age` and
`→ DEGRADED` at `latest_obs + hard_age`. The decision seals at slot cutoff, where `cutoff - latest_obs > hard_age`
for every one-shot record. So each record goes "stale" before its own decision finalises. For example,
position for driver 10 on lap 1 was observed at 06:00:12.5, became SUSPECT at 06:00:27.5 and DEGRADED at 06:00:57.5,
then sealed at the 06:01:20.5 cutoff. Lap_time for driver 10 on lap 2 was observed at 06:00:16.5 and DEGRADED at 06:00:46.5.
40 of 40 sampled verdicts are explained by freshness aging. One of them failed my first automated
check only because of a parsing bug in the check; manual inspection confirms it ages out at +30 s.

So the DEGRADED states come from two defects, at two layers:

1. **Contract layer (adapter configuration).** `freshness` is a property of continuously refreshed state.
   It was declared on roles that are one-shot records of their own decision scope (one lap time per driver-lap, one sector time per sector, the position reports of one lap).
   A recorded lap time does not decay. Its timeliness is already governed by the slot deadline/lateness (absent by deadline → DEGRADED, late → `LATE_EVIDENCE_ADMITTED`).
   With hard age < (cutoff − observation), every finalised record decision is DEGRADED regardless of evidence quality.
   Weather has the same arithmetic: hard 120 s < deadline 30 s + lateness 120 s. Its single SESSION decision seals 150 s after the first reading,
   so it can only finish HEALTHY if a second reading arrives within that window (Las Vegas: 1 HEALTHY; Monaco: 1 DEGRADED).
2. **Kernel layer (explainability defect).** The kernel lowers a decision's state for freshness, and for "no evidence by deadline" (`_absent_timeline`),
   **without emitting a witness**. `binding_witness()` then reports the highest-precedence witness present,
   here the informational `COMMON_CAUSE_EXPOSURE`. A verdict whose state no witness explains breaks SIA's own explainability contract.
   This was first read as a kernel defect. The attempted kernel change was reverted (see C.5): it broke kernel invariants, and no kernel defect was proven. *(Corrected after the independent review, section D.)*

## A3. Provenance, independence, scope, temporal, uncertainty, pit_speed

- **Provenance is honest.** `bridge._provider_to_origin` maps captures to one origin each: LAB_ARCHIVE (Las Vegas) and SYNTHETIC_SIM (Monaco).
  `ReplayController._load_session_envelopes` rewrites legacy `FIA_OFFICIAL*` provider claims to the archive origin and keeps the claim in `_legacy_source_claim`.
  `DEFAULT_ORIGINS` gives each a single upstream. Reference facts (lap_start, session_t0) are `PULSE_PIPELINE`-derived from the same feed and declared as such.
  No invented independent origins; no change needed.
- **Origin independence.** Every atom in both replays depends on one source lineage (`S:LAB_ARCHIVE|S:PULSE_LAB_COMPOSED_STREAM|S:PULSE_PIPELINE`, or the synthetic equivalent).
  Independence cannot be demonstrated, and only pit_speed demands it.
- **Scope.** Kernel scopes are correct (decision id = `contract@session|driver|lap[|sector]`, one-to-one with (contract, scope)).
  The Fusion attribution bug (alerts filed under the trigger event's driver) was fixed in Phase 2.
- **Temporal: the 238 Las Vegas quarantines**, classified one by one by code and contract (`quarantine_reasons`): 231 `POST_FINALITY_QUARANTINED|driver_position`, 7 `POST_FINALITY_QUARANTINED|weather_observation`.
  Position: DRIVER_TELEMETRY samples keep arriving for lap N after the lap-N position decision seals (first observation + 20 + 60 s, shorter than an ~95 s Las Vegas lap),
  so they are quarantined post-finality and excluded. Weather: one SESSION decision per session seals after 150 s, so every later reading is quarantined.
  Quarantine here is correct kernel behaviour. It excludes evidence and never changes a verdict. The weather contract only ever validates the first reading.
  That is a contract-design limitation (no time-windowed scope class exists), recorded and **not** changed.
  Retuning slot windows against these captures would be tuning on evaluation data.
- **Uncertain evidence.** `WITHIN_UNCERTAINTY → SUSPECT` exists only for constraints with an `uncertainty` band (pit_speed bounds). No runtime verdict used it.
- **pit_speed has zero instances.** It is SECTOR-scoped. PIT_SPEED/SPEED_TRAP payloads (Las Vegas: 8 + 82) carry no lap or sector, so `scope_projection` returns None and `_auto_open` never opens a decision.
  Monaco has no speed events at all. Its other roles (CAR_SENSOR `vehicle_speed`, TIMING_CONFIG `configured_distance`, reference facts `track_geometry`/`calibration_bias`) have no source in any capture.
  This is a source-data gap, not a role-map gap. No scope is fabricated.

## A4. How Fusion turned alerts into REJECTED (pre-fix)

`ConsequenceFusionEngine._detect_conflicts` collected **every** alert for the driver, plus session-level alerts, across all contracts and all laps,
via `_integrity_alerts_for(session, driver)`. Any `DEGRADED|VOID|QUARANTINED` produced `SIA_INTEGRITY_*`, and `_classify_v2_status` / the pace path then REJECTED the card.
Consequences, measured:

- One stale-aged lap_time on any lap rejected every later pace or strategy card for that driver (Monaco: 20/20 REJECTED).
- A weather (SESSION-scope, driver-less) DEGRADED would reject every driver's card, although no assessment depends on weather.
- Before Phase 2, alerts were keyed by the trigger event's subject driver. An IntegrityAgent tick revises decisions of many drivers, so a driver could be rejected by another driver's decision.
- `UNKNOWN` became `SIA_INTEGRITY_UNKNOWN`, which `_classify_v2_status` treated as a blocking conflict (PROVISIONAL). Correct outcome, wrong reason text.
- `QUARANTINED`/`VOID` became REJECTED, contrary to the semantics table: quarantined evidence is excluded, not a contradiction.

## B. Semantics adopted

| SIA state (for the exact contract and covering scope an assessment depends on) | Fusion effect |
|---|---|
| HEALTHY | none |
| SUSPECT | PROVISIONAL, reason `SIA_INTEGRITY_SUSPECT:<scope>:<witness>` cited |
| DEGRADED | REJECTED, reason `SIA_INTEGRITY_DEGRADED:<witness>` |
| UNKNOWN / insufficient (independence not established, no evidence yet) | PROVISIONAL, reason `SIA_INTEGRITY_UNKNOWN:insufficient_evidence:<scope>:<witness>`; never REJECTED or CONFIRMED |
| QUARANTINED / VOID | excluded; PROVISIONAL `evidence_quarantined` if it was the only support |

Dependencies: pace/vehicle assessments depend on `lap_time` for that driver's lap. Pit-window assessments depend on `lap_time` and `driver_position`
over the current stint's laps (`evidence_lap_range`; when unknown, all of that driver's laps, which fails closed).
Race-control exposure depends on no integrity contract. An alert applies only if its scope covers the dependency (Phase 2 `Dependency.covered_by`).

## C. Fixes (results appended after the re-run below)

1. **Provenance (bridge.py)**: unchanged. Origins per envelope were verified honest (A3 of this report); no origin is invented.
2. **Contracts (pulse/integrity/contracts.py)**:
   - Freshness removed from the 5 runtime contracts (6 freshness declarations). *(Count corrected in section D.)* Capture records are one-shot final facts; ageing them produced 100% of the DEGRADED verdicts with no value or timing violation (A2).
   - Added declared evaluation profiles `SINGLE_ORIGIN_CAPTURE` / `MULTI_ORIGIN` (`apply_evaluation_profile`, `evaluation_profile_for_origins`). SINGLE_ORIGIN makes MANDATORY corroboration INFORMATIONAL and resilience 0, and records the limitation `INDEPENDENCE_NOT_ESTABLISHED`. Quantitative checks are unchanged.
   - The profile comes from the session registry's `declared_source_origins` (`IntegrityAgent._evaluation_profile`), never from data quality.
3. **IntegrityAgent**: one derived `lap_start` fact per (session, driver, lap). This fixed conflicting derived reference facts in multi-origin input. The set is rebuilt on WAL restore.
4. **Fusion (pulse/agents/fusion.py, fusion_state.py)**:
   - `_dependency_for` declares the contracts and laps each assessment depends on, and `_integrity_reasons` applies the table above.
   - REJECTED happens only on `SIA_INTEGRITY_DEGRADED` or a contradiction.
   - Alerts whose contract Fusion has no dependency mapping for (undeclared, or not a runtime contract) apply to every contract-dependent assessment of the covered scope. This is fail-closed. A regression caught by `test_baseline_comparison` (ablation FPR 0.5) proved it necessary.
   - Output: `confidence_basis: "unavailable"`, `evidence_coverage` (deterministic share of dependency cells that are HEALTHY), `integrity_reasons`, `dependency`. No confidence number is fabricated. The UI shows "n/a — insufficient calibrated evidence".
5. **SIA kernel**: unchanged. An attempted `EVIDENCE_ABSENT`/`STALE_EVIDENCE` witness was reverted because it broke two kernel invariants pinned by existing tests:
   - no witness before the slot deadline (`test_phase_j_sia_semantics`)
   - no revision churn from clock ticks (`test_core` silent-feed and stationary-watermark tests)

   The kernel's timeline already encodes absence. No kernel defect was proven, so the kernel was not changed.
6. **Regression fixtures**: `tests/test_phase3_integrity_semantics.py` covers single-origin clean, a real violation, multi-origin agreeing, multi-origin conflicting, late/quarantined, uncertain-within-tolerance, missing reference, and the Fusion state table.
   - Negative test: a real bounds violation (400 s lap) is DEGRADED. Its witnesses are `EXCLUDED_FAULTY_ORIGIN` with diagnosis `EXCLUDED_FAULTS`, and the primary witness is not COMMON_CAUSE. The dependent card is REJECTED.

### C.1 Re-run results (`reports/engineering_transformation/phase3/*.json`, sequential, unloaded machine)

| | Monaco baseline | Monaco Phase 3 | Las Vegas baseline | Las Vegas Phase 3 |
|---|---|---|---|---|
| SIA verdicts | 884 DEGRADED / 915 HEALTHY | 0 DEGRADED / 1799 HEALTHY | 348 DEGRADED / 147 HEALTHY | 0 DEGRADED / 495 HEALTHY |
| Quarantines | 14 | 14 (7 position + 7 weather, POST_FINALITY) | 238 | 238 (231 position + 7 weather, POST_FINALITY) |
| Cards | 20 REJECTED | 11 OBSERVED / 9 PROVISIONAL | 4 REJECTED / 16 PROVISIONAL | 20 PROVISIONAL |
| Fusion alerts held | 5,377 | 1,800 | 1,357 | 496 |
| Accounting gap (all 6 agents) | 0 | 0 | 0 | 0 |
| Live PI95 (harness) | 86.91% (704/810) | 86.91% (704/810), unchanged | n/a | n/a |
| Wall time | 152.3 s | 50.6 s | 20.9 s | 7.8 s |

Cause breakdown:
- Every baseline DEGRADED had freshness ageing as its only cause. The primary witness was COMMON_CAUSE_EXPOSURE, an informational witness, so no genuine violation was present. All of them disappear.
- There are now zero DEGRADED verdicts, so the exit gate "every DEGRADED is attributable to a genuine violation" holds trivially on the replays. The negative tests prove that genuine violations still degrade and reject.
- Las Vegas cards are PROVISIONAL because pit-window calibration is `PRIOR_UNMEASURED` and SIA decisions are not yet finalized. This is genuinely insufficient evidence, which is a correct outcome.
- Monaco OBSERVED cards are direct pace observations. No card is REJECTED because of an unrelated scope or an unmet independence condition.

Wall time dropped because ageing no longer mints SIA revisions; PI95 is identical. Full offline suite: `521 passed, 18 skipped` (`phase3/pytest_full.txt`).

## D. Independent (Hydrogen) review of phases 1-3 and its reconciliation

The review ran on `git diff 63ca62b..f789a11`. Its probes called the real code paths. Each finding was verified, then fixed or recorded below.
Regression tests are in `main/backend/tests/test_fusion_review_fixes.py`, and the updated fixtures are in `test_fusion.py`, `test_multi_agent_pipeline.py` and `test_fusion_state.py`.

| # | Finding | Verdict | Fix |
|---|---|---|---|
| 1 | A DEGRADED verdict arriving after a card was built never rejected it. Lap decisions seal 15+60 s after the lap; the card is built at LAP_COMPLETED. | Confirmed (probe) | A SIA revision re-evaluates every current card in its scope from the card's source finding. A superseding version (`trigger.type = SIA_REEVALUATION`) is emitted only when the status changes. Test: `test_late_degraded_rejects_the_card_built_before_it`. |
| 2 | A pit-window card could be CONFIRMED with zero SIA evidence (independent corroboration alone). This contradicted row "UNKNOWN / insufficient" of section B. | Confirmed | CONFIRMED requires finalized HEALTHY SIA over the card's whole dependency. Otherwise the card is PROVISIONAL with basis `SIA_INTEGRITY_UNKNOWN:insufficient_evidence:dependency_not_fully_covered`. Corroboration only qualifies the basis (`..._CORROBORATED`). |
| 3 | CONFIRMED with partial coverage: any one HEALTHY cell sufficed. | Confirmed (probe: 1/8 cells) | `_cells()` counts contract × lap cells. CONFIRMED needs every cell covered, HEALTHY and finalized. |
| 4 | Accounting gap under concurrent dispatch: `_input_open` was a single flag. | Confirmed (probe: received 2, accounted 1) | The flag is now a counter of open inputs. Test: `test_concurrent_inputs_are_all_accounted`. |
| 5 | `close_session` ran on stop/pause, but `start()` resumes the same session and run, which forked the version chain. | Confirmed (code) | Replay `stop()` and live stop no longer close. Reset, switch and completion still do. |
| 6 | An undeclared session got the relaxed SINGLE_ORIGIN profile. | Confirmed | Undeclared (`None`) now gets MULTI_ORIGIN (strict). Every registry session with data declares its origins explicitly. Test added. |
| 7 | A scope-less alert inherited the trigger event's driver. | Confirmed | The driver is never injected; a scope without a driver is session-wide. Test added. |
| 8 | `evidence_coverage` could exceed 1, and with no laps it used cells seen as the denominator. | Confirmed | Coverage is HEALTHY cells / declared cells, in [0, 1], plus `sia_cells` counts. Test added. |
| 9 | A lap serialised as "12.0" by SIA missed the integer lap index (fail-open). | Confirmed (latent) | `canonical_lap()` is used on both sides. Test added. The `vehicle_response` fallback to lap 2 for a missing lap is **not changed** and is recorded as remaining debt: every capture carries integer laps, and changing it alters baselines. |
| 10 | Weak tests: alerts always arrived before the card; pit CONFIRMED rules were untested; a dead `probe_idx`. | Confirmed | Late-alert and coverage tests added; `probe_idx` removed. Fixtures now send contract-scoped SIA decisions, as IntegrityAgent emits them. |
| 11 | Report claims: "6 contracts", "kernel gets a minimal fix", and a no-evidence row contradicted by #2. | Confirmed | Corrected in place, marked *(corrected)*. Row B now holds (fix #2). `Fusion.reset()` now also clears `closed_heads`. |

**Deliberate test and fixture changes:**
- `test_fusion_independently_corroborated_evidence_confirms` previously expected CONFIRMED with no SIA decision at all. That expectation is the defect in finding 2. The test now expects PROVISIONAL with the insufficient-evidence basis, then CONFIRMED once the SIA decisions arrive (after the card, which exercises finding 1).
- The ablation harness `_ablate_sia_and_fusion_gating` previously sent one contract-less, scope-less SIA alert. It now sends one decision per pit-card contract scoped to the driver. The scenario `valid_multi_agent_clean` (no SIA) is relabelled not confirmable (`valid_multi_agent_no_sia`) per row B.
- The thresholds (`fpr == 0`, `precision == 1.0`) are unchanged.

### D.1 Re-run after the review fixes (`reports/engineering_transformation/phase3_review/*.json`)

| | Monaco (Phase 3) | Monaco (now) | Las Vegas (Phase 3) | Las Vegas (now) |
|---|---|---|---|---|
| SIA decisions DEGRADED | 0 | 0 | 0 | 0 |
| Cards | 11 OBSERVED / 9 PROVISIONAL | 20 PROVISIONAL | 20 PROVISIONAL | 20 PROVISIONAL |
| Quarantines | 14 | 14 | 238 | 238 |
| Accounting gap / unpaired outcomes | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| PI95 coverage | 86.91% | 86.91% | n/a | n/a |

**Why Monaco's 11 OBSERVED cards are now PROVISIONAL:**
- Each was built before any SIA decision on its lap existed, and absence was not a conflict for an OBSERVED pace card.
- With re-evaluation, the provisional (not yet finalized) HEALTHY decision for the card's lap now reaches the card, which becomes PROVISIONAL with `SIA_EVIDENCE_NOT_FINALIZED`.
- The final lap's decisions never seal: the capture has no later events to move the SIA clock past the 15+60 s deadline.
- The other 9 cards were PROVISIONAL before the fix and still are; 6 of them cite `INSUFFICIENT_SAMPLE_SIZE`.
- 187 historical versions come from re-evaluation: one per status change, never per alert.

**Remaining limitation (not changed):** an OBSERVED pace card whose lap has no SIA decision yet stays OBSERVED until the first decision arrives. That is the pre-existing pace rule; re-evaluation corrects the card as soon as SIA speaks.
