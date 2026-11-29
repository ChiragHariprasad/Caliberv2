# Audit Summary — PULSE Repository Archaeology & Post-Migration Verification

- **Project-Owned Non-Vault Files:** 696 (`MAIN=487`, `REDUNDANT=63`, `LEGACY=146`, `UNRESOLVED=0`)
- **Grouped Cache / Vendor / Generated Files:** 2,837 across 15 groups incl. `.coverage` (297,512,867 bytes)
- **Dependency Graph:** 828 verified edges across 696 files
- **SQLite Databases:** All 4 databases returned `PRAGMA integrity_check == ok`
- **Frontend Production Build (`main/frontend`):** `tsc -b && vite build` passed (`60 modules transformed`)
- **Documentation Guard (`main/scripts/check_docs.py`):** Passed (12/12 canonical docs valid)
- **Full Non-T2 Test Suite:** 458 passed, 0 failed, 0 skipped (non-T2: main/sia_core_v3/tests, main/calibre_core/tests, main/backend/tests --ignore=main/backend/tests/test_kafka_integration_t1_t10.py)

All 10 CSV ledgers + 14 index docs + 14 subsystem docs + 4 classification docs + all file notes + all 13 JSON canvases validated cleanly.
