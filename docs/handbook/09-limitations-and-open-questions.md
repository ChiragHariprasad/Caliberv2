# Limitations, Dormant Paths, and Open Questions

## Implemented limitations

| Item | Evidence | Consequence |
|---|---|---|
| Public/live source lineage is not independent corroboration | `SourcePack` semantics, live timing implementation, repository methodology | Multiple public feed representations must not be presented as independent ground truth |
| Live feed availability/schema are external dependencies | `live_timing.py`, `LiveTimingService` | Live mode may fail or yield partial data; it is not an SLA-backed provider integration |
| Flink is optional unless configured required | `Settings.flink_required`, `main.py` fallback | Kafka mode may run the Python normaliser; deployments must be explicit about the desired guarantee |
| Frontend omits control auth headers | `main/frontend/src/api.ts`, `api/integrity.ts` | Browser control actions need design work when external-control auth is enforced |
| StateStore is not durable | `state/store.py` versus WAL stores | Process restart loses dashboard projections; replay/WAL are the rebuild/audit mechanisms |
| SQLite is local-process oriented | `wal.py`, `kafka_io.py` | Multi-host concurrent write/backup/retention requirements would require an operational data-store decision |
| Groq narrative client is unwired | `intelligence/groq_client.py` import/call search | It is not part of current runtime outcomes despite settings support |
| Reports have timestamps | `reports/` JSON/MD and Git history | Do not present retained results as a fresh execution |

## Questions the repository cannot answer

- Which alternatives were explicitly evaluated by the original author for Kafka/Flink, SQLite, multi-agent boundaries, or the SIA algebra? The repository proves the chosen implementation and records some rationale, but not a complete decision study.
- What operational ownership, retention policy, backup policy, or deployment SLO applies to `data/*.sqlite` in an external environment? No production runbook/automation establishes this.
- What end-user authentication/authorization experience is intended once control endpoints are protected? The backend policy exists; browser credential flow does not.
- Whether the PULSE backend Dockerfile is a complete standalone deployment image with SIA available depends on build context and packaging not exercised here.

## Suggested learning checkpoint

Before changing the system, trace one replay envelope through `main.py` and `ReplayEventProcessor`, then trace one `IntegrityAgent` conversion through the SIA engine, and finally compare the API response consumed by the frontend. That three-part trace prevents the two most common misconceptions: treating CALIBRE as live runtime code, and treating a SIA integrity state as a race strategy prediction.
