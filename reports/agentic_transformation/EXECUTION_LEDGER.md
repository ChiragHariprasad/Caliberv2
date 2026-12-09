# Agentic transformation execution ledger (phases 4–13)

Master ledger: [../engineering_transformation/EXECUTION_LEDGER.md](../engineering_transformation/EXECUTION_LEDGER.md). Branch `main`; every phase is one local commit `phase-N: …`; nothing is pushed.

## Phase 4 — Responsibility boundaries: PASSED (commit `2bbf9d5`)
- Docs:
  - [AGENT_RESPONSIBILITY_MATRIX.md](AGENT_RESPONSIBILITY_MATRIX.md): per agent inputs, outputs, owned and shared state, contracts and tests, mapped to the four logical groups.
  - [DETERMINISTIC_AGENT_BOUNDARIES.md](DETERMINISTIC_AGENT_BOUNDARIES.md).
- Decision AD-1: no consolidation and no behaviour change. A3/A4 already share one estimator set; merging classes would change topic contracts and replay accounting for no gain.
- Sources: `pulse/main.py` lifespan wiring and the agent modules. Graphify/Serena were used for symbol lookup and confirmed against the files.

## Phase 5 — Domain tools and snapshot: PASSED (commit `627f51c`)
**Files:** `pulse/analyst/{access,snapshot,intents,entities}.py`, `pulse/analyst/tools/*`, `pulse/analyst/domain/evidence.py`.

**Design:**
- `AnalystDataAccess` calls only read methods of StateStore and IntegrityAgent.
- `EvidenceSnapshot` is frozen. When pinned to lap N:
  - the cutoff is the earliest event time of any later-lap finding;
  - findings, assessment history and notices are filtered by parsed time;
  - verdicts are replaced by `verdict_as_of(cutoff)`, and later-lap verdicts are dropped.
- 30 tools are implemented. `compare_driver_laps` is NOT_SUPPORTED_BY_EXISTING_CODE.
- Toolsets per intent hold at most 10 tools (asserted at import).

**Deviations, recorded:**
- `state:` evidence refs were added (AD-4).
- The race-control timeline also returns official notices: their text had been unreachable.

**Commands:**

| Command | Result |
|---|---|
| `python -m pytest -q main/backend/tests/test_analyst_tools.py` | 93 passed |
| `test_analyst_boundary.py` | 6 passed |
| `test_analyst_entities.py` | 18 passed |

**Defects found and fixed during the phase:**
- String comparison of mixed ISO formats in snapshot cutoffs: now parsed datetimes.
- `get_integrity_findings` returned OUTPUT_TOO_LARGE: pagination now trims refs and artifacts.
- Intent misclassification ("degraded" matched DEGRADATION; "next year" was not out of scope; "SIA verdict for his lap times" was a compound): regexes and precedence were tightened.
- The boundary test re-imported `pulse.main` in-process and broke later app tests: it now runs in a subprocess.

**Hydrogen review:** joint review of phases 4–6, see Phase 6.

## Phase 6 — Evidence and grounding: PASSED (commit `phase-6`)
**Files:** `pulse/analyst/domain/{claims,answer}.py`, `pulse/analyst/verify/{numeric,classes,grounding}.py`. Design: [EVIDENCE_AND_GROUNDING_ARCHITECTURE.md](EVIDENCE_AND_GROUNDING_ARCHITECTURE.md).

The deterministic engine core (`domain/{lifecycle,plan,subject}.py`, `engine/{protocol,deterministic}.py`) is committed here because the Phase 6 golden valid answers come from it. Its API, store, UI and engine tests are Phase 8.

`python -m pytest -q main/backend/tests/test_analyst_validator.py` → **6 passed, 0 skipped**:
- Zero false rejections on 9 golden answers.
- 100% recall on at least 80 seeded faults across 10 fault kinds.
- V10 schema and V9 pit-assumption rules hold.
- The untrusted-echo rule is tested on real official-notice text.

**Defects found and fixed while building the golden set:**
- V3 rejected event names containing a year ("Las Vegas Grand Prix 2023"): verbatim trusted tool strings are now removed before number extraction; untrusted text is never removed.
- Renderers used page lengths (`len(items)`) instead of totals.
- Markers sat after the full stop.
- The INTEGRITY_VERIFIED class was not downgraded when the cited refs were not all HEALTHY.

**Hydrogen review (phases 4–6):** running (general-purpose subagent); reconciliation will be recorded here.
