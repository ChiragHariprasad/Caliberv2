# Evidence and grounding architecture (Phase 6)

Code: `pulse/analyst/domain/{evidence,claims,answer}.py`, `pulse/analyst/verify/{numeric,classes,grounding}.py`.
Tests: `tests/test_analyst_validator.py`.

## Evidence

- **`EvidenceRef`** is frozen, with `extra=forbid`. Its fields:
  - `ref_id` and `kind`. Kinds: finding, assessment, decision, ledger_entry, envelope, lap, stint, contract, evidence_atom, artifact, and `state`.
  - session, driver, lap, stint, event, finding, assessment, contract, decision and evidence ids.
  - `source`, `recorded_at`, `valid_time_interval`, `provenance`, `scope`.
  - `sia_status`, and `content_hash` (blake2b-128 of the referenced payload).
- **`state` refs** are an extension of the prompt's list. They cite a read of projected live state (session, metadata, integrity summary, one driver) at the snapshot sequence: `state:<key>@<seq>`. Without them, answers about current position or compound would cite nothing.
- Refs are built only by tool code (`ref_for_finding`, `ref_for_assessment`, `ref_for_verdict`, `ref_for_state`). The model never builds them.
- **`EvidenceClass`**, from strongest to weakest:
  - INTEGRITY_VERIFIED (5)
  - DIRECT_OBSERVATION and DETERMINISTIC_CALCULATION (4)
  - INFERENCE (3), HYPOTHESIS (2), UNCERTAIN (1), UNAVAILABLE (0)
- Each tool has a class ceiling, and `run_tool` clamps to it. INTEGRITY_VERIFIED survives only when every SIA status the result cites is HEALTHY.

## Answers

- `Claim(id=c<N>, text, evidence_class, evidence_refs[], values[ClaimValue(name, value, ref)], artifact_ids[], supports[])`.
- `DraftAnswer(status ∈ {ANSWERED, PARTIAL, ABSTAIN}, narrative, claims, caveats, unanswered, clarification)`. Every factual sentence of the narrative ends with a claim marker `[[cN]]`.
- `ValidatedAnswer` adds:
  - `analysis_mode` (DETERMINISTIC, LLM_VERIFIED, DETERMINISTIC_FALLBACK)
  - `confidence_label` and `segments`
  - `as_of`, `trace_id`, `validation_errors`, `fallback_reason`
- Numeric confidence never appears anywhere.

## Validator (deterministic, not an LLM)

Any error means the draft is not delivered as is. The deterministic engine abstains (`VALIDATION_FAILED`); the LLM engine retries once, then falls back (Phase 9).

| Rule | Checks |
|---|---|
| V1 | Every claim ref and artifact id exists in this execution's tool trace. |
| V2 | Every claim value equals a numeric scalar in the cited tool output. Display rounding and sign are tolerated. Numbers parsed out of strings never count. |
| V3 | Every number in the narrative and claim texts is grounded in tool output. Verbatim copies of trusted tool strings (names, labels such as "Las Vegas Grand Prix 2023") are removed first; untrusted text is excluded. Driver names must have come from a tool. |
| V4 | Every factual sentence carries a marker, and every marker names a claim. |
| V5 | A claim's class does not exceed the ceiling of the results that own its refs. INTEGRITY_VERIFIED needs HEALTHY SIA evidence. INFERENCE must rest on a direct or calculated claim. A claim without refs must be UNAVAILABLE or UNCERTAIN. |
| V6 | Integrity and status labels (HEALTHY/DEGRADED/CONFIRMED…) appear only if a tool returned them. |
| V7 | No lap after `as_of.lap`, and no foreign session id in the text or the refs. |
| V8 | No two claims give different values for the same quantity on the same evidence, or opposite signs. |
| V9 | No instruction-like content and no echo of untrusted text. A pit-window claim must carry its assumptions in caveats. |
| V10 | The draft parses against the strict schema (no extra fields, e.g. a numeric `confidence`). |

**Confidence label (rule-based, `verify/classes.py::confidence_label`):**
- INSUFFICIENT_EVIDENCE: the answer abstains, any evidence used is DEGRADED, UNKNOWN or UNAVAILABLE, or any claim is UNAVAILABLE.
- LOW: any SUSPECT, UNCALIBRATED or PRIOR_UNMEASURED evidence, or only inference-grade claims.
- MEDIUM: the answer is partial, or some claims are inference-grade.
- HIGH: otherwise.

## Results (`python -m pytest -q main/backend/tests/test_analyst_validator.py`)

- **Zero false rejections.** Nine golden answers from the deterministic engine, on a real Las Vegas replay prefix, all validate with `errors == []`.
- **100% seeded-fault recall.** Each golden answer is mutated with ten fault kinds, at least 80 mutants in total; every mutant is rejected. The fault kinds:
  - fabricated ref, altered claim value
  - ungrounded narrative number, invented state label
  - class upgrade, future lap, cross-session id
  - contradicting claim, obeyed injection, unmarked factual sentence
- Schema violations are rejected by V10, the pit-window claim without assumptions by V9, and the confidence label follows the rules above.
- `test_untrusted_text_echo_is_rejected` uses real official race-control notice text.
  - The first run skipped it: the race-control timeline read only A1 findings, so notice texts never reached the analyst.
  - The timeline now also returns official notices as items, with their text confined to `untrusted_text`, keyed by a content hash because upstream `notice_id` is truncated.
  - Pinned snapshots drop notices after the cutoff.

Result: 6 passed, 0 skipped.

## Correction after the phase 4–6 review

The two headline claims above held only for the seeded fault kinds. They did not hold in general:
- **Recall.** The review got 13 kinds of wrong statement past the validator. Each is now a regression case in `tests/test_analyst_review_fixes.py`, and every one is rejected:
  - swapped faster driver; negated comparison;
  - a value attributed to the wrong driver; an invented value name; a value name matched to an unrelated field;
  - explicit sign flip; a car number used as a quantity; numbers written in words; `P7`; `.9`;
  - integrity synonyms ("verified", "trustworthy");
  - an unmarked factual sentence without digits;
  - a marker pointing at an unrelated claim;
  - future laps written as "4th lap", "laps 2 through 4" or "L4".
- **False rejections.** Lap times written as `1:24.35` were refused. They are now read as 84.35 s and accepted.

What the validator now enforces, in addition to V1–V10 above:
- Numbers in a sentence must match the **cited** claims or the tool output behind them, not any number in the trace.
- Numbers followed by a seconds unit must match fields measured in seconds. Car numbers never ground a quantity.
- Claim values name a real field (or dotted path, e.g. `a.mean_lap_time_sec`) of the cited output and must equal it.
- Every driver named in a sentence must be named by, or be the subject of, a cited claim.
- A comparison's direction must agree with the tool's `faster` field. Negated comparisons are refused.
- Positive integrity wording needs an `INTEGRITY_VERIFIED` claim, which in turn needs HEALTHY **and FINAL** SIA decisions.
- Confidence is capped at LOW by non-final, uncalibrated or under-sampled evidence, and at MEDIUM by live (unpinned) state.

Known residual limit: the validator checks grounding, attribution and direction. It cannot prove that a free-text verb ("crashed", "pitted") is supported unless that sentence names a driver or number that the cited claim does not.
