# Agentic transformation baseline (before Phase 4)

Recorded at commit `f789a11` (Phase 3). The rollback tag is `pre-master-v2-20261209-1106`.

| Item | Baseline | Evidence |
|---|---|---|
| LLM callers in PULSE | **0** | `grep -rn "groq_client\|get_groq_analyst" main/backend/pulse`: the only importer is the re-export in `pulse/intelligence/__init__.py`, which has no importers of its own. |
| LLM SDKs installed | `groq` imported only by dead `pulse/intelligence/groq_client.py`; `pydantic_ai` not installed | `pip show pydantic-ai-slim` → not found |
| Conversational analyst | none | — |
| Deterministic agents | A1 EventControl, A2 TrackState, A3 VehicleResponse, A4 TyreStrategy, A5 ConsequenceFusionEngine, A6 IntegrityAgent (SIA) | [AGENT_RESPONSIBILITY_MATRIX.md](AGENT_RESPONSIBILITY_MATRIX.md) |
| Offline test suite | 521 passed, 18 skipped (Phase 3) | `reports/engineering_transformation/phase3/pytest_full.txt` |
| Python / pydantic / fastapi | 3.13.12 / 2.9.1 / 0.115.0 | `pip show` |

## Frozen benchmark inputs (pre-existing, untracked; hashed, not modified)

The earlier benchmark specification in `reports/agent_benchmark/` is reused unchanged. Phase 13 recomputes these hashes before running and refuses to run if any differs.

| File | sha256 |
|---|---|
| AGENT_BENCHMARK_DESIGN.md | `886843863e7c648ba5a03f68c10a00bd2cffb56d4586250458d401371ca075a0` |
| AGENT_EFFECTIVENESS_REPORT.md | `82b741928595cd429cf95e6e7a75f7b03970514b2257b0fbc80cf5e44333e057` |
| BASELINE_COMPARISON.md | `f1d071f901e1b40cd38c61e9c9da0f75828c8a6b7ead8b520eb7ef71830e3a2b` |
| EVALUATION_METRICS.md | `775d3bdec0f686a395ac2ba80667f89dc0da1cea2058d10f6f9d3779534b8674` |
| EXPERIMENTAL_RESULTS.md | `0bcce4f4a5b3dca6ce18f0a33bc6c99c2e4265a7c6b33d9a323a409322e6abde` |
| TASK_DATASET_SPECIFICATION.md | `7462949b94cf417ad14b950446c8d294bab1d4c8eac6a0da72ddd17d3415661d` |
| fixtures/benchmark_tasks.jsonl (12 tasks) | `131c2bd3efd3d60fea592e2ff4f482180c6ea798e859e1c26b8392c61c6384e4` |

`reports/agent_architecture/` (36 pre-existing untracked reports from an earlier session) is left untouched.
