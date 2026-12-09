# Agentic benchmark — execution check 2026-12-09

**BLOCKED:** `python main/backend/benchmarks/agentic/run.py` exited 1 before running the benchmark. The runner correctly rejected a changed frozen conversational fixture:

```text
FROZEN FIXTURE CHANGED: {'reports\\agent_benchmark\\fixtures\\conversational_extension.jsonl': '2d562b2c3dece977ce563bd42d31287d68ba9bf731ade576055cdb0855dc4b80'}. The benchmark refuses to run on modified fixtures.
```

The hash pinned in `main/backend/benchmarks/agentic/run.py` is `d86b0d3d49cd7272d1d86e7eb9ec918e8ada19b277424baefa861daf27d3cc15`. The core fixture currently hashes to its pinned value, `131c2bd3efd3d60fea592e2ff4f482180c6ea798e859e1c26b8392c61c6384e4`. Hashes use the runner's CRLF normalization. Neither fixture nor the pin was changed by this check. The fixture and benchmark scripts were untracked at the start of this check; the matching frozen bytes have not been recovered.

The pre-existing offline results and rating sheet were not regenerated or validated in this check. Live comparison was **NOT RUN**. No conclusion about model usefulness, offline reproducibility, or the value gate follows from this failed run.
