# 06 — Database Architecture & Forensic Audit

See [[Canvas/Database and WAL Topology.canvas]] and [[Audit/Database Inventory.csv]] *(historical pre-`d418732` ledger)*.

| Database Path | Size *(Observed)* | Journal Mode | Tables & Verified Row Counts | Primary Writer / Purpose |
|---|---|---|---|---|
| [[Files/Datasets/pulse_verdicts.sqlite|data/pulse_verdicts.sqlite]] | `2,580,480 B` *(+ `4,144,752 B` `-wal`, `32,768 B` `-shm`)* | `wal` | `verdicts (topic, partition, offset, key, value, created_at_utc)` = **`13,368` rows** | `IdempotentVerdictSink` (`pulse/main.py` -> `KAFKA` mode consumer idempotency; hardcoded path) |
| [[Files/Datasets/sia_ledger.sqlite|data/sia_ledger.sqlite]] | `13,352,960 B` *(+ `4,144,752 B` `-wal`, `32,768 B` `-shm`)* | `wal` | `sia_contracts`=`15`, `sia_atoms`=`1,783`, `sia_facts`=`253`, `sia_guards`=`0`, `sia_decisions`=`523`, `sia_assessments`=`2,780`, `sia_quarantine`=`345` | `SIAWALStore` (`PULSE_SIA_WAL_PATH` default from repo root) |
| [[Files/Backend/data/sia_ledger.sqlite|main/backend/data/sia_ledger.sqlite]] | `73,728 B` *(+ `0 B` `-wal`, `32,768 B` `-shm`)* | `wal` | `sia_contracts`=`5`, all other 6 SIA tables = `0` | Created/written when backend runs with `cwd=main/backend` using relative default |
| [[Files/Reports/phase_k_independent_audit/logs/demo_sia_ledger.sqlite|reports/phase_k_independent_audit/logs/demo_sia_ledger.sqlite]] | `27,021,312 B` | `wal` | `sia_assessments`=`3,776`, `sia_atoms`=`2,513`, `sia_contracts`=`10`, `sia_decisions`=`541`, `sia_facts`=`261`, `sia_guards`=`0`, `sia_quarantine`=`827` | Preserved Phase K 13-step independent demo WAL snapshot |
| [[Files/Generated/data_fastf1_cache|data/fastf1_cache/fastf1_http_cache.sqlite]] | `44,019,712 B` | `delete` | `redirects`=`0`, `responses`=`84` | Offline FastF1 HTTP response cache |

## Architecture & Consistency Boundaries

- **Active `-wal` / `-shm` Sidecars (Post-`d418732`):** Both `data/pulse_verdicts.sqlite` and `data/sia_ledger.sqlite` carry active uncheckpointed `-wal` (`4,144,752 B` each) and `-shm` (`32,768 B` each) sidecar files committed in `d418732`. `main/backend/data/sia_ledger.sqlite` also has a `32,768 B` `-shm` file (`0 B` `-wal`).
- **Uncoordinated Dual WAL Boundary:** `pulse_verdicts.sqlite` and `sia_ledger.sqlite` commit via separate `sqlite3` connections with no 2PC coordinator spanning both DBs and Kafka consumer commits; additionally `sync_engine()` deletes & re-inserts active session SIA rows during runtime sync (`~129 ms` p50 bottleneck on Agent 06).
- *(Historical pre-`d418732` note: prior to live SignalR work, `data/sia_ledger.sqlite` was `471,040 B` with `75` assessments and `0` sidecars; `PRAGMA integrity_check` passed cleanly at `07283f7`.)*
