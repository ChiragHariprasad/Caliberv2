# Phase K — Reproduction Commands Reference

**All commands run from:** `E:\Caliberv2` unless otherwise noted.  
**PYTHONPATH (set once per shell session):**
```powershell
$env:PYTHONPATH="E:\Caliberv2;E:\Caliberv2\backend;E:\Caliberv2\sia_core_v3"
```

---

## 0. Pre-Flight Verification

```powershell
# Git state
Set-Location E:\Caliberv2
git branch --show-current            # Expected: pulse-phase-j-rc
git rev-parse HEAD                   # Expected: fbc05d3...
git status --short                   # Expected: clean
git log --oneline -25
git tag -l                           # Expected: (empty)
git submodule status                 # Expected: (empty)

# Environment
python --version                     # Expected: 3.13.x
node --version                       # Expected: v22.x
npm --version                        # Expected: 10.x
docker --version                     # Expected: 29.x
systeminfo | Select-String "OS Name","OS Version","Total Physical Memory","Processor"
pip list --format=columns | Out-File reports\phase_k_independent_audit\logs\pip_list.txt
```

---

## 1. Docker Cluster Management

```powershell
# Start cluster
docker compose -f docker-compose.kafka.yml up -d

# Check health
docker compose -f docker-compose.kafka.yml ps
docker exec kafka-1 kafka-broker-api-versions --bootstrap-server localhost:29092

# Topic catalog verification
python -m pulse.stream.kafka_io --ensure --verify

# Full topic description
docker exec kafka-1 kafka-topics --bootstrap-server localhost:29092 --list
docker exec kafka-1 kafka-topics --bootstrap-server localhost:29092 --describe

# Broker configuration
docker exec kafka-1 kafka-configs --bootstrap-server localhost:29092 --entity-type brokers --entity-default --describe

# Flink dashboard
Invoke-RestMethod http://localhost:8081/jobs/overview | ConvertTo-Json -Depth 5
Invoke-RestMethod http://localhost:8081/overview | ConvertTo-Json -Depth 5

# Stop cluster (after all tests)
docker compose -f docker-compose.kafka.yml down
```

---

## 2. Full Test Suite (Non-T2)

```powershell
# All non-Kafka tests (SIA + calibre + backend minus T1-T10)
$env:PYTHONPATH="E:\Caliberv2;E:\Caliberv2\backend;E:\Caliberv2\sia_core_v3"
Set-Location E:\Caliberv2
python -m pytest sia_core_v3/tests calibre_core/tests backend/tests `
  --ignore=backend/tests/test_kafka_integration_t1_t10.py `
  -q --tb=short 2>&1 | Tee-Object -FilePath reports\phase_k_independent_audit\logs\non_t2_tests.log

# Expected: 457 passed, 0 failed, 0 skipped
```

---

## 3. Live Kafka Integration Tests (T1-T10)

```powershell
# Requires Docker cluster running
Set-Location E:\Caliberv2\backend
python -m pytest tests/test_kafka_integration_t1_t10.py -v --tb=short 2>&1 `
  | Tee-Object -FilePath ..\reports\phase_k_independent_audit\logs\kafka_t1_t10.log

# Expected: 10 passed, 0 failed, 0 skipped
```

---

## 4. SIA Core Tests (Detailed)

```powershell
# All SIA tests with verbose output
Set-Location E:\Caliberv2
python -m pytest sia_core_v3/tests/ -v --tb=short 2>&1 `
  | Tee-Object -FilePath reports\phase_k_independent_audit\logs\sia_tests.log

# Individual test files
python -m pytest sia_core_v3/tests/test_formal_invariants.py -v --tb=short
python -m pytest sia_core_v3/tests/test_phase_j_sia_semantics.py -v --tb=short
python -m pytest sia_core_v3/tests/test_properties.py -v --tb=short
python -m pytest sia_core_v3/tests/test_sia_domain_independence.py -v --tb=short
python -m pytest sia_core_v3/tests/test_sia_durability_and_hardening.py -v --tb=short
python -m pytest sia_core_v3/tests/test_core.py -v --tb=short
```

---

## 5. Scientific Evaluation Scripts

```powershell
# Baseline comparison (6-baseline evaluation)
python scripts/run_baseline_comparison.py 2>&1 `
  | Tee-Object -FilePath reports\phase_k_independent_audit\logs\baseline_comparison.log

# Phase J 17-race generalization (LORO, walk-forward, external holdout)
python scripts/run_phase_j_generalization.py 2>&1 `
  | Tee-Object -FilePath reports\phase_k_independent_audit\logs\generalization.log

# Scientific test suites
Set-Location E:\Caliberv2\backend
python -m pytest tests/test_phase3_f1_scientific.py tests/test_baseline_comparison.py `
  tests/test_phase_i_scientific_semantics.py -v --tb=short 2>&1 `
  | Tee-Object -FilePath ..\reports\phase_k_independent_audit\logs\scientific_tests.log
```

---

## 6. Replay & Performance Benchmarks

```powershell
# Phase J replay benchmark (cold seek, warm seek, WAL recovery)
python scripts/benchmark_phase_j_replay.py 2>&1 `
  | Tee-Object -FilePath reports\phase_k_independent_audit\logs\replay_benchmark.log

# Cold seek profiling
python scripts/profile_cold_seek.py 2>&1 `
  | Tee-Object -FilePath reports\phase_k_independent_audit\logs\cold_seek_profile.log

# Replay/durability tests
Set-Location E:\Caliberv2\backend
python -m pytest tests/test_phase_i_replay_and_durability.py tests/test_replay_processing.py -v --tb=short 2>&1 `
  | Tee-Object -FilePath ..\reports\phase_k_independent_audit\logs\replay_tests.log
```

---

## 7. Kafka Sustained Benchmark (Tier 1 + Tier 2)

```powershell
# Requires Docker cluster running
python scripts/benchmark_phase_j_kafka_sustained.py 2>&1 `
  | Tee-Object -FilePath reports\phase_k_independent_audit\logs\kafka_sustained.log

# Copy generated JSON to audit artifacts
Copy-Item reports\benchmarks\phase_j_kafka_sustained.json `
  reports\phase_k_independent_audit\benchmarks\phase_j_kafka_sustained_reproduced.json -ErrorAction SilentlyContinue
```

---

## 8. Security Tests

```powershell
Set-Location E:\Caliberv2\backend
python -m pytest tests/test_phase_j_security.py -v --tb=short 2>&1 `
  | Tee-Object -FilePath ..\reports\phase_k_independent_audit\logs\security_tests.log
```

---

## 9. Documentation Checker

```powershell
Set-Location E:\Caliberv2
python scripts/check_docs.py 2>&1 `
  | Tee-Object -FilePath reports\phase_k_independent_audit\logs\doc_check.log
```

---

## 10. Frontend Build

```powershell
Set-Location E:\Caliberv2\frontend
npm run build 2>&1 `
  | Tee-Object -FilePath ..\reports\phase_k_independent_audit\logs\frontend_build.log
```

---

## 11. E2E Backend Startup (for Demo Walkthrough)

```powershell
# Clean SIA ledger
Remove-Item E:\Caliberv2\data\demo_sia_ledger.sqlite* -ErrorAction SilentlyContinue

# Start backend
$env:PYTHONPATH="E:\Caliberv2;E:\Caliberv2\backend;E:\Caliberv2\sia_core_v3"
$env:PULSE_TRANSPORT_MODE="KAFKA"
$env:PULSE_FLINK_REQUIRED="true"
$env:PULSE_ENV="development"
$env:PULSE_REQUIRE_CONTROL_AUTH="false"
$env:PULSE_SIA_WAL_PATH="E:\Caliberv2\data\demo_sia_ledger.sqlite"
python -m uvicorn pulse.main:app --host 127.0.0.1 --port 8000

# In a separate terminal: start frontend preview
Set-Location E:\Caliberv2\frontend
npm run preview -- --port 5173 --host 127.0.0.1
```

---

## 12. Utility: Create Output Directory Structure

```powershell
$base = "E:\Caliberv2\reports\phase_k_independent_audit"
@("raw","screenshots","logs","benchmarks") | ForEach-Object {
    New-Item -ItemType Directory -Path "$base\$_" -Force | Out-Null
}
Write-Host "Phase K output directories created at $base"
```

---

## 13. Utility: Copy Benchmark Artifacts for Comparison

```powershell
$src = "E:\Caliberv2\reports\benchmarks"
$dst = "E:\Caliberv2\reports\phase_k_independent_audit\raw"
Copy-Item "$src\phase_j_generalization.json" "$dst\original_phase_j_generalization.json"
Copy-Item "$src\phase_j_replay_benchmarks.json" "$dst\original_phase_j_replay_benchmarks.json"
Copy-Item "$src\phase_j_kafka_sustained.json" "$dst\original_phase_j_kafka_sustained.json"
Copy-Item "$src\baseline_comparison.json" "$dst\original_baseline_comparison.json"
Copy-Item "$src\ablation_study.json" "$dst\original_ablation_study.json"
```
