---
subsystem: SIA Core
package: main/sia_core_v3/
file_count: 24
tags:
  - subsystem
---

# SIA Core

> Pure stdlib Scoped Integrity Algebra kernel `v3.0.0` (`main/sia_core_v3/`): 4-state distributive lattice, bitemporal `V`/`K` timelines, RFC 8785 JCS, WAL (`276` tests).

- **Canonical Location:** `main/sia_core_v3/`
- **Total Mapped Artifacts:** 24 ({'LEGACY': 2, 'MAIN': 22})
- **Navigation:** [[00 - Start Here]] · [[02 - System Architecture]] · [[Canvas/SIA Verification Architecture.canvas]] · [[Canvas/SIA Core v3 Dependency Graph.canvas]]

## Architecture & Known Phase K Notes

- Zero third-party runtime dependencies (`ADR-01` / `PULSE-ADR-011`); imported via `sys.path` by both `main/backend/pulse/` and `main/calibre_core/`.
- Verified boundaries: `ScopeClass` is now imported at `engine.py:19`, while `_has_open_target_for_fact()` (`engine.py:180-194`) still skips `scope_in` across unrelated open instances for non-SESSION reference facts; Pattern P3 (`evaluator.py:536-556`) emits `WITHIN_UNCERTAINTY` witnesses while keeping in-bounds constraint state at `HEALTHY`.

## Component Inventory

## Component Inventory

| File Note | Classification | Category | Size |
|---|---|---|---|
| [[Files/Legacy/historical_results/sia_core_v3_demo_output.txt|legacy/historical_results/sia_core_v3_demo_output.txt]] | `LEGACY` | Historical Output | 8,241 B |
| [[Files/SIA/demo_scenarios.py|main/sia_core_v3/demo_scenarios.py]] | `MAIN` | Source | 5,270 B |
| [[Files/SIA/pytest.ini|main/sia_core_v3/pytest.ini]] | `MAIN` | Config | 48 B |
| [[Files/SIA/sia_core/__init__.py|main/sia_core_v3/sia_core/__init__.py]] | `MAIN` | Source | 1,527 B |
| [[Files/SIA/sia_core/algebra.py|main/sia_core_v3/sia_core/algebra.py]] | `MAIN` | Source | 5,280 B |
| [[Files/SIA/sia_core/calibration.py|main/sia_core_v3/sia_core/calibration.py]] | `MAIN` | Source | 1,825 B |
| [[Files/SIA/sia_core/canon.py|main/sia_core_v3/sia_core/canon.py]] | `MAIN` | Source | 5,924 B |
| [[Files/SIA/sia_core/contract.py|main/sia_core_v3/sia_core/contract.py]] | `MAIN` | Source | 17,627 B |
| [[Files/SIA/sia_core/engine.py|main/sia_core_v3/sia_core/engine.py]] | `MAIN` | Source | 22,068 B |
| [[Files/SIA/sia_core/evaluator.py|main/sia_core_v3/sia_core/evaluator.py]] | `MAIN` | Source | 35,739 B |
| [[Files/SIA/sia_core/ledger.py|main/sia_core_v3/sia_core/ledger.py]] | `MAIN` | Source | 8,844 B |
| [[Files/SIA/sia_core/model.py|main/sia_core_v3/sia_core/model.py]] | `MAIN` | Source | 12,022 B |
| [[Files/SIA/sia_core/timeclass.py|main/sia_core_v3/sia_core/timeclass.py]] | `MAIN` | Source | 3,463 B |
| [[Files/SIA/sia_core/verdict.py|main/sia_core_v3/sia_core/verdict.py]] | `MAIN` | Source | 10,589 B |
| [[Files/SIA/sia_core/wal.py|main/sia_core_v3/sia_core/wal.py]] | `MAIN` | Source | 20,640 B |
| [[Files/SIA/sia_core/witnesses.py|main/sia_core_v3/sia_core/witnesses.py]] | `MAIN` | Source | 6,771 B |
| [[Files/Legacy/historical_results/sia_core_v3_test_output.txt|legacy/historical_results/sia_core_v3_test_output.txt]] | `LEGACY` | Historical Output | 31,691 B |
| [[Files/SIA/tests/helpers.py|main/sia_core_v3/tests/helpers.py]] | `MAIN` | Test | 5,472 B |
| [[Files/SIA/tests/test_core.py|main/sia_core_v3/tests/test_core.py]] | `MAIN` | Test | 34,550 B |
| [[Files/SIA/tests/test_formal_invariants.py|main/sia_core_v3/tests/test_formal_invariants.py]] | `MAIN` | Test | 16,242 B |
| [[Files/SIA/tests/test_phase_j_sia_semantics.py|main/sia_core_v3/tests/test_phase_j_sia_semantics.py]] | `MAIN` | Test | 11,527 B |
| [[Files/SIA/tests/test_properties.py|main/sia_core_v3/tests/test_properties.py]] | `MAIN` | Test | 10,557 B |
| [[Files/SIA/tests/test_sia_domain_independence.py|main/sia_core_v3/tests/test_sia_domain_independence.py]] | `MAIN` | Test | 5,176 B |
| [[Files/SIA/tests/test_sia_durability_and_hardening.py|main/sia_core_v3/tests/test_sia_durability_and_hardening.py]] | `MAIN` | Test | 9,228 B |
