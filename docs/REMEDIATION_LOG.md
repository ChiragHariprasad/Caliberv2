# Remediation log

One entry per change: ID, files, why, test evidence. Newest phase last.

Test environment: Python 3.12.3, dependencies installed from `main/backend/requirements.lock` (`uv pip sync`). "With Kafka" means the 3-broker cluster from `docker-compose.kafka.yml` was running locally. Flink was not running.

## Phase 0: Baseline

### Baseline before any change (commit `220f98e`)
- `python -m pytest -q` with unpinned deps (FastAPI 0.165.0, Python 3.13): **1 failed, 454 passed, 19 skipped**.
  - The failure is `test_phase10_audit_regressions.py::test_api_routes_deduplicated_and_validation_enforced` (`assert 0 == 1`).
- Frontend `npx tsc -b`: OK.

### P0-01: Pin FastAPI below 0.137 and add a lockfile (CH-23 part 1, O-1)
- **Files:** `main/backend/pyproject.toml`, `main/backend/requirements.txt`, `main/backend/requirements.lock` (new, `uv pip compile pyproject.toml --extra dev --python-version 3.12 --universal`).
- **Why:** FastAPI 0.137.0 started wrapping included routers in `_IncludedRouter`, so `app.routes` no longer lists `/api/replay/status`. I bisected it with a 6-line app:
  - `0.136.3` → `/api/x` listed;
  - `0.137.2`, `0.140.0`, `0.165.0` → `None`.
  - The test itself is correct. I didn't change it because it relies on public behaviour and the alternative uses a private class.
- **Evidence:**
  - With the lockfile (FastAPI 0.136.3, Python 3.12, Kafka off): **455 passed, 19 skipped, 0 failed**.
  - With the 3-broker cluster up: **467 passed, 7 skipped, 0 failed**.
  - Remaining skips: 6 need Flink, and 1 needs a FastF1 cache at a path the test expects (`test_phase3_f1_scientific.py:210`).
