# 12 — Relocation Mapping & Post-Migration Verification

> **All 696 project-owned files verified (`Verification Status = VERIFIED`).** Full table: [[Audit/Relocation Manifest.csv]].

## Summary of Controlled Relocation

- **`MAIN` -> `main/` (`backend`, `calibre_core`, `sia_core_v3`, `docker`, `scripts`, `frontend`):** Relocated cleanly while preserving root `captures/` (10 canonical sessions), `data/`, `docs/`, `reports/`, `pytest.ini`, `pyrightconfig.json`, `docker-compose.kafka.yml`, `.env`, `.env.example`, `README.md`, `CHANGELOG.md`, `.gitignore`.
- **`REDUNDANT` -> `redundant/` (63 files):** `9` root duplicate reports -> `redundant/redundant_reports/`; `12` capture alias files (3 dirs) + `42` duplicate PNGs -> `redundant/verified_duplicate_assets/`.
- **`LEGACY` -> `legacy/` (146 files):** Moved to `legacy/historical_documents/`, `legacy/historical_results/`, `legacy/archived_scripts/`, `legacy/historical_code/`.
