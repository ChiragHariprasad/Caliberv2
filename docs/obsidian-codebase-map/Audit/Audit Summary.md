# Audit Summary — PULSE Repository Archaeology, Post-Migration & Live SignalR Status

- **Baseline Migration Snapshot (`07283f7`):** `696` project-owned files (`MAIN=487`, `REDUNDANT=63`, `LEGACY=146`, `UNRESOLVED=0`), `828` verified edges, `458` non-T2 passing tests, `check_docs.py` `12/12`, `tsc -b && vite build` clean. *(Preserved in immutable CSV ledgers `Audit/*.csv` from `07283f7`.)*
- **Post-`d418732` Additions (`complete_rewamp`):** Added `9` active project artifacts (`f1_live.py`, `f1_ui.py`, `main/scripts/f1_live_cli.py`, `main/backend/pulse/stream/live_timing.py`, `main/backend/pulse/stream/live_service.py`, `main/backend/pulse/circuits/data/lusail.json`, `main/backend/tests/test_live_timing_ingestion.py`, `main/frontend/src/components/live/LiveTimingView.tsx`, `data/pulse_verdicts.sqlite`) -> **`496 MAIN` files** (`705` total + `15` cache groups = `720` `Files/**/*.md` vault notes).
- **SQLite Databases Verified Read-Only (Post-`d418732`):**
  - `data/pulse_verdicts.sqlite` (`13,368` rows in `verdicts`, active `-wal`/`-shm`)
  - `data/sia_ledger.sqlite` (`2,780` assessments, `523` decisions, `1,783` atoms, `253` facts, `345` quarantine, `15` contracts, active `-wal`/`-shm`)
  - `main/backend/data/sia_ledger.sqlite` (`5` seeded contracts, `0` assessments, `-shm` sidecar)
  - `reports/phase_k_independent_audit/logs/demo_sia_ledger.sqlite` (`3,776` assessments, Phase K audit snapshot)
  - `data/fastf1_cache/fastf1_http_cache.sqlite` (`84` HTTP responses)
- **Current Pytest Static Collection (Read-Only):** **`464` non-T2 items** (`276` `sia_core_v3` + `23` `calibre_core` + `165` `backend`) + **`10` Kafka `T1–T10`** = **`474` total collected items**.
- **Documentation Guard (`main/scripts/check_docs.py`):** Passed (`12/12` canonical docs valid).
- **Visual Canvases (`Canvas/`):** `18` validated Obsidian JSON canvases (`13` repaired + `5` added) with zero disconnected nodes or broken file references.
