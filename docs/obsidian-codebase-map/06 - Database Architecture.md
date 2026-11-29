# 06 — Database Architecture & Forensic Audit

See [[Canvas/Database and WAL Topology.canvas]] and [[Audit/Database Inventory.csv]].

| Database Path | Size | Journal Mode | `PRAGMA integrity_check` | Tables & Row Counts |
|---|---|---|---|---|
| [[Files/Datasets/sia_ledger.sqlite|data/sia_ledger.sqlite]] | 471,040 B | `wal` | `ok` | `sia_assessments`=75, `sia_atoms`=75, `sia_contracts`=10, `sia_decisions`=21, `sia_facts`=1, `sia_guards`=0, `sia_quarantine`=0 |
| [[Files/Backend/data/sia_ledger.sqlite|main/backend/data/sia_ledger.sqlite]] | 73,728 B | `wal` | `ok` | `sia_assessments`=0, `sia_atoms`=0, `sia_contracts`=5, `sia_decisions`=0, `sia_facts`=0, `sia_guards`=0, `sia_quarantine`=0 |
| [[Files/Reports/phase_k_independent_audit/logs/demo_sia_ledger.sqlite|reports/phase_k_independent_audit/logs/demo_sia_ledger.sqlite]] | 27,021,312 B | `wal` | `ok` | `sia_assessments`=3776, `sia_atoms`=2513, `sia_contracts`=10, `sia_decisions`=541, `sia_facts`=261, `sia_guards`=0, `sia_quarantine`=827 |
| [[Files/Generated/data_fastf1_cache|data/fastf1_cache/fastf1_http_cache.sqlite]] | 44,019,712 B | `delete` | `ok` | `redirects`=0, `responses`=84 |

## Live Sidecar Files (`-wal` / `-shm`)

- Zero uncheckpointed active `-wal` or `-shm` sidecar files on disk during post-migration forensic check.
- All 4 databases returned `PRAGMA integrity_check == ok`.
