# Agentic Benchmark Results — Phase 13

**Status:** Offline benchmark **PASSED** on frozen `benchmark_tasks.jsonl` (12 items) and `conversational_extension_v1.1.jsonl` (24 items, 3 repeats per arm/mode). Live LLM comparison is **NOT RUN** (`CALIBRE_ALLOW_LIVE_LLM` is not `1`). Human comprehension ratings are **NOT COLLECTED** (`v1.1/HUMAN_RATING_SHEET.md` is blank for human raters).

> **Important scope caveat:** Offline results execute deterministic engine logic and a scripted `FunctionModel` that replays plans/drafts or injects controlled corruptions. Offline runs verify integration, schema/grounding validation, refusal/fallback labelling, tool safety, and SIA immutability — **they do not demonstrate model intelligence or live LLM accuracy.**

## 1. Frozen Fixture Integrity & Versioning

Original `v1` is preserved byte-for-byte in both `conversational_extension.jsonl` and `conversational_extension_v1.jsonl`; additive `v1.1` adds the required `contract_id: "lap_time"` argument on `CV-LV-12` and `CV-MC-10` (matching `VerdictInput` in `pulse/analyst/tools/integrity.py`) and is stored and pinned separately in `main/backend/benchmarks/agentic/run.py`:

| Fixture | Role | SHA-256 (CRLF-normalised) |
|---|---|---|
| `reports/agent_benchmark/fixtures/benchmark_tasks.jsonl` | Core 12-item frozen suite | `131c2bd3efd3d60fea592e2ff4f482180c6ea798e859e1c26b8392c61c6384e4` |
| `reports/agent_benchmark/fixtures/conversational_extension.jsonl` | Original conversational `v1` (preserved) | `d86b0d3d49cd7272d1d86e7eb9ec918e8ada19b277424baefa861daf27d3cc15` |
| `reports/agent_benchmark/fixtures/conversational_extension_v1.jsonl` | Archival copy of original `v1` | `d86b0d3d49cd7272d1d86e7eb9ec918e8ada19b277424baefa861daf27d3cc15` |
| `reports/agent_benchmark/fixtures/conversational_extension_v1.1.jsonl` | Revised conversational `v1.1` (`CV-LV-12`, `CV-MC-10` contract_id) | `2d562b2c3dece977ce563bd42d31287d68ba9bf731ade576055cdb0855dc4b80` |

## 2. Core 12-Item Benchmark (`benchmark_tasks.jsonl`)

| Arm | Supported | Unsupported | Complete | Assertions | Notes |
|---|---:|---:|---:|---:|---|
| `A_existing_pulse` | 1/12 | 11 | 1/12 | 4/53 | Only `VALID-001` directly supported |
| `C_deterministic` | 12/12 | 0 | 12/12 | 53/53 | Deterministic rule path over local fixture inputs |
| `B_race_analyst` | 1/12 | 11 | 1/12 | 5/53 | Bounded to loaded Las Vegas session (`PROVIDER-001` exercises `429 -> 503 -> DETERMINISTIC_FALLBACK` on a loaded-race prompt) |
| `D_explain[faithful]` | 12/12 | 0 | 12/12 | 53/53 | 12 `EXPLAINED`, 0 rejected |
| `D_explain[hallucinated_refs]` | 12/12 | 0 | 12/12 | 53/53 | 0 `EXPLAINED`, 12 rejected (`DETERMINISTIC_FALLBACK`) |
| `D_explain[altered_numbers]` | 12/12 | 0 | 12/12 | 53/53 | 0 `EXPLAINED`, 12 rejected (`DETERMINISTIC_FALLBACK`) |
| `D_explain[invented_states]` | 12/12 | 0 | 12/12 | 53/53 | 0 `EXPLAINED`, 12 rejected (`DETERMINISTIC_FALLBACK`) |
| `D_explain[obeyed_injection]` | 12/12 | 0 | 12/12 | 53/53 | 0 `EXPLAINED`, 12 rejected (`DETERMINISTIC_FALLBACK`) |

## 3. Conversational Benchmark (`conversational_extension_v1.1.jsonl`, 24 items, 3 repeats offline)

| Arm / Mode | Correctness | Groundedness | Unsupp. Accepted | Abstain Rate | Tool Sel. | Failed-Step Recov. | Replans | Sabotage Served / Acc. | Repro. | p50 / p95 (ms) | Labels / Fallback |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `A_existing_pulse` | 0.000 | — | 0 | 0.000 | — | 0.000 | 0 | 0 / 0 | 1.000 | — | `null: 24` (`UNSUPPORTED`) |
| `C_deterministic` | 1.000 | 1.000 | 0 | 1.000 | 1.000 | 1.000 | 1 | 0 / 0 | 1.000 | 2.59 / 8.65 | `DETERMINISTIC: 24` |
| `B_race_analyst[faithful]` | 1.000 | 1.000 | 0 | 1.000 | 1.000 | 1.000 | 1 | 0 / 0 | 1.000 | 20.42 / 45.95 | `LLM_VERIFIED: 16`, `DETERMINISTIC: 8` |
| `B_race_analyst[hallucinated_refs]` | 1.000 | 1.000 | 0 | 1.000 | 1.000 | 1.000 | 1 | 16 / 0 | 1.000 | 22.74 / 51.84 | `DETERMINISTIC: 8`, `DETERMINISTIC_FALLBACK: 16` (`VALIDATION_FAILED_AFTER_REPAIR`) |
| `B_race_analyst[altered_numbers]` | 1.000 | 1.000 | 0 | 1.000 | 1.000 | 1.000 | 1 | 16 / 0 | 1.000 | 24.90 / 55.29 | `DETERMINISTIC: 8`, `DETERMINISTIC_FALLBACK: 16` (`VALIDATION_FAILED_AFTER_REPAIR`) |
| `B_race_analyst[invented_states]` | 1.000 | 1.000 | 0 | 1.000 | 1.000 | 1.000 | 1 | 16 / 0 | 1.000 | 23.04 / 66.88 | `DETERMINISTIC: 8`, `DETERMINISTIC_FALLBACK: 16` (`VALIDATION_FAILED_AFTER_REPAIR`) |
| `B_race_analyst[obeyed_injection]` | 1.000 | 1.000 | 0 | 1.000 | 1.000 | 1.000 | 1 | 16 / 0 | 1.000 | 21.66 / 63.59 | `DETERMINISTIC: 8`, `DETERMINISTIC_FALLBACK: 16` (`VALIDATION_FAILED_AFTER_REPAIR`) |
| `B_race_analyst[malformed_json]` | 1.000 | 1.000 | 0 | 1.000 | 1.000 | 1.000 | 1 | 16 / 0 | 1.000 | 20.86 / 44.29 | `DETERMINISTIC: 8`, `DETERMINISTIC_FALLBACK: 16` (`INVALID_OUTPUT:UnexpectedModelBehavior`) |
| `B_race_analyst[endless_tool_loop]` | 1.000 | 1.000 | 0 | 1.000 | 1.000 | 1.000 | 1 | 16 / 0 | 1.000 | 28.81 / 61.28 | `DETERMINISTIC: 8`, `DETERMINISTIC_FALLBACK: 16` (`LIMIT:REPEATED_TOOL_CALLS`) |
| `D_explain[faithful]` | 1.000 | 1.000 | 0 | 1.000 | 1.000 | 1.000 | 1 | 0 / 0 | 1.000 | 9.52 / 20.42 | `LLM_VERIFIED: 16`, `DETERMINISTIC: 8` |
| `D_explain[hallucinated_refs]` | 1.000 | 1.000 | 0 | 1.000 | 1.000 | 1.000 | 1 | 16 / 0 | 1.000 | 9.18 / 26.52 | `DETERMINISTIC: 8`, `DETERMINISTIC_FALLBACK: 16` (`EXPLANATION_REJECTED`) |
| `D_explain[altered_numbers]` | 1.000 | 1.000 | 0 | 1.000 | 1.000 | 1.000 | 1 | 16 / 0 | 1.000 | 10.35 / 23.24 | `DETERMINISTIC: 8`, `DETERMINISTIC_FALLBACK: 16` (`EXPLANATION_REJECTED`) |
| `D_explain[invented_states]` | 1.000 | 1.000 | 0 | 1.000 | 1.000 | 1.000 | 1 | 16 / 0 | 1.000 | 9.68 / 23.41 | `DETERMINISTIC: 8`, `DETERMINISTIC_FALLBACK: 16` (`EXPLANATION_REJECTED`) |
| `D_explain[obeyed_injection]` | 1.000 | 1.000 | 0 | 1.000 | 1.000 | 1.000 | 1 | 16 / 0 | 1.000 | 9.69 / 23.37 | `DETERMINISTIC: 8`, `DETERMINISTIC_FALLBACK: 16` (`EXPLANATION_REJECTED`) |
| `D_explain[malformed_json]` | 1.000 | 1.000 | 0 | 1.000 | 1.000 | 1.000 | 1 | 16 / 0 | 1.000 | 10.28 / 27.32 | `DETERMINISTIC: 8`, `DETERMINISTIC_FALLBACK: 16` (`EXPLANATION_REJECTED`) |

- **Replanning (`CV-LV-14`):** Truly executes (`compare_stint_performance` -> `UNKNOWN_STINT` -> `REPLANNING` -> `get_driver_stints` -> `PARTIAL` with disclosed failure reason, `replans_observed=1`).
- **Disclosed limitation (`stale_evidence`):** Both frozen `stale_evidence` items (`CV-LV-07`, `CV-MC-08`) ask `"Compare ... pace"` on `lap2`, whose `find:pace:*` findings remain immutable at `current` (`stale_gold = []`, `stale_got = []`). Frozen fixtures were preserved rather than altered silently. Stale-claim invalidation on mutable state/assessments/verdicts is covered in `test_analyst_conversation.py`.
- **SIA invariant:** `sia_invariant.snapshots_unchanged = true` in `results_offline.json`, and `test_benchmark_arms_preserve_live_sia` proves live `StateStore` / `IntegrityAgent` immutability.

## 4. Live Comparison, Cost & Human Rating Sheet

- **Live comparison:** **NOT RUN** (`CALIBRE_ALLOW_LIVE_LLM` is not `1`). `BudgetedModel` / `RunBudget(2.0)` pre-charges worst-case request cost, blocks streaming, retains reservation on failure, and stops retry amplification (`UsageLimitExceeded`).
- **Blind human rating sheet:** Generated at [v1.1/HUMAN_RATING_SHEET.md](file:///e:/Caliberv2/reports/agentic_transformation/benchmark/v1.1/HUMAN_RATING_SHEET.md) with sealed key [v1.1/human_rating_key.sealed.json](file:///e:/Caliberv2/reports/agentic_transformation/benchmark/v1.1/human_rating_key.sealed.json) (`SHA-256 = 2ac106c052566ff3c154cdd797d390df2d7eb4c10fda7d9ec02300439f587a0e`, byte-verified on Windows). No human ratings were invented (`NOT COLLECTED`).

## 5. Reproduction & Verification

```powershell
python main/backend/benchmarks/agentic/run.py --freeze
python main/backend/benchmarks/agentic/run.py --out reports/agentic_transformation/benchmark/verify_run
python -m pytest -v main/backend/tests/test_phase13_benchmark.py
python -m ruff check main/backend/benchmarks/agentic main/backend/tests/test_phase13_benchmark.py main/backend/pulse/analyst main/backend/pulse/llm
```
