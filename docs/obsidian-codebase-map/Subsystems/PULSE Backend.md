---
subsystem: PULSE Backend
package: main/backend/pulse/
file_count: 25
tags:
  - subsystem
---

# PULSE Backend

> PULSE Backend core FastAPI app, config, topics, contracts, security, and lifecycle.

- **Canonical Location:** `main/backend/pulse/`
- **Total Mapped Artifacts:** 25 ({'MAIN': 18, 'LEGACY': 7})
- **Navigation:** [[00 - Start Here]] · [[02 - System Architecture]] · [[Canvas/Master Architecture.canvas]]

## Component Inventory

| File Note | Classification | Category | Size |
|---|---|---|---|
| [[Files/Backend/.env|main/backend/.env]] | `MAIN` | Config | 293 B |
| [[Files/Backend/.env.example|main/backend/.env.example]] | `MAIN` | Config | 359 B |
| [[Files/Backend/data/sia_ledger.sqlite|main/backend/data/sia_ledger.sqlite]] | `MAIN` | Database | 73,728 B |
| [[Files/Backend/Dockerfile|main/backend/Dockerfile]] | `MAIN` | Config | 208 B |
| [[Files/Backend/pulse/__init__.py|main/backend/pulse/__init__.py]] | `MAIN` | Source | 233 B |
| [[Files/Backend/pulse/api/__init__.py|main/backend/pulse/api/__init__.py]] | `MAIN` | Source | 66 B |
| [[Files/Backend/pulse/api/router.py|main/backend/pulse/api/router.py]] | `MAIN` | Source | 21,564 B |
| [[Files/Backend/pulse/api/security.py|main/backend/pulse/api/security.py]] | `MAIN` | Source | 1,428 B |
| [[Files/Backend/pulse/config.py|main/backend/pulse/config.py]] | `MAIN` | Source | 6,654 B |
| [[Files/Backend/pulse/contracts.py|main/backend/pulse/contracts.py]] | `MAIN` | Source | 6,108 B |
| [[Files/Backend/pulse/intelligence/__init__.py|main/backend/pulse/intelligence/__init__.py]] | `MAIN` | Source | 129 B |
| [[Files/Backend/pulse/intelligence/groq_client.py|main/backend/pulse/intelligence/groq_client.py]] | `MAIN` | Source | 5,538 B |
| [[Files/Backend/pulse/main.py|main/backend/pulse/main.py]] | `MAIN` | Source | 20,997 B |
| [[Files/Backend/pulse/topics.py|main/backend/pulse/topics.py]] | `MAIN` | Source | 3,698 B |
| [[Files/Backend/pyproject.toml|main/backend/pyproject.toml]] | `MAIN` | Config | 1,141 B |
| [[Files/Backend/pyrightconfig.json|main/backend/pyrightconfig.json]] | `MAIN` | Config | 48 B |
| [[Files/Legacy/historical_results/backend_reports/e2e_report.json|legacy/historical_results/backend_reports/e2e_report.json]] | `LEGACY` | Historical Report | 11,123 B |
| [[Files/Legacy/historical_results/backend_reports/full_race/e2e_report.json|legacy/historical_results/backend_reports/full_race/e2e_report.json]] | `LEGACY` | Historical Report | 10,822 B |
| [[Files/Legacy/historical_results/backend_reports/full_race/e2e_report.md|legacy/historical_results/backend_reports/full_race/e2e_report.md]] | `LEGACY` | Historical Report | 1,363 B |
| [[Files/Legacy/historical_results/backend_reports/full_race/pipeline_trace.json|legacy/historical_results/backend_reports/full_race/pipeline_trace.json]] | `LEGACY` | Historical Report | 2,042 B |
| [[Files/Legacy/historical_results/backend_reports/full_race/stage_reconciliation.csv|legacy/historical_results/backend_reports/full_race/stage_reconciliation.csv]] | `LEGACY` | Historical Report | 536 B |
| [[Files/Legacy/historical_results/backend_reports/pipeline_trace.json|legacy/historical_results/backend_reports/pipeline_trace.json]] | `LEGACY` | Historical Report | 7,696 B |
| [[Files/Legacy/historical_results/backend_reports/stage_reconciliation.csv|legacy/historical_results/backend_reports/stage_reconciliation.csv]] | `LEGACY` | Historical Report | 265 B |
| [[Files/Backend/requirements.txt|main/backend/requirements.txt]] | `MAIN` | Config | 204 B |
| [[Files/Datasets/sia_ledger.sqlite|data/sia_ledger.sqlite]] | `MAIN` | Database | 471,040 B |
