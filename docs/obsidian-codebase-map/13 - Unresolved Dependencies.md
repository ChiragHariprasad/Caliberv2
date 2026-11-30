# 13 — Unresolved Dependencies and Operational Questions

> The previous structural classification found zero unresolved *file-placement* items. That is not the same as having zero architectural questions. See [Limitations and Open Questions](../handbook/09-limitations-and-open-questions.md) for active implementation/deployment uncertainties.

All architectural ambiguities investigated in Phase X are **100% resolved** (`UNRESOLVED = 0`).

1. `backend/pulse`, `sia_core_v3`, and `calibre_core` -> ALL THREE proven `MAIN` and actively coupled (`sys.path` injection, `kafka_io` dynamic wrapper, durable v4 archive verification, formal tests).
2. `AgentOperationsView.tsx`, `BroadcastBanner.tsx`, `LeaderboardTable.tsx`, `RaceControlView.tsx`, `AtomViewer.tsx`, `RequirementsTree.tsx`, `TelemetryBar.tsx` -> proven `0` importers across `main/frontend/src/`, cleanly archived to `legacy/historical_code/frontend_v1_components/` with `npm run build` (`tsc -b && vite build`) verified green.
3. `scripts/test_*.py` (6), `scripts/verify_app_browser.py`, `scripts/verify_redesign_pages.py`, `test.sql`, `scratch/*.py` -> `0` runtime/test callers, cleanly archived under `legacy/archived_scripts/`.
4. `.coverage` -> `GENERATED` coverage binary; `docs/obsidian-codebase-map/` -> Obsidian knowledge graph (`MAIN`).
