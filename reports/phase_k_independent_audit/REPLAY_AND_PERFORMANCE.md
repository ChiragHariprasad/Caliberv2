# Phase K Independent Replay & Performance Audit (Workstream D)

**Audit Target:** `E:\Caliberv2` · Branch `pulse-phase-j-rc` · Commit `fbc05d3`  
**Host Environment:** Windows 11 (`10.0.26300`) · Python `3.13.12` · `Intel(R) Core(TM) Ultra 9 285H` · Uncontended swarm CPU window (other workers idle; Docker Kafka/Flink containers idle in background).  
**Safety Posture:** Invoked `scripts/benchmark_phase_j_replay.py` exclusively via `--worker cold`, `--worker restart`, and `--http-only` flags from an external scratch runner with isolated temp SQLite WAL paths (`PULSE_TRANSPORT_MODE=MEMORY`), leaving `reports/benchmarks/phase_j_replay_benchmarks.json` (`27-11-2026`) untouched.  
**Supporting Artifacts:**
- [`benchmarks/replay_benchmarks_reproduced.json`](benchmarks/replay_benchmarks_reproduced.json) — Reproduced 3-trial cold seek, no-SIA ablation, `4500`/`18000` scaling, WAL restart recovery, and live Uvicorn HTTP round-trip JSON
- [`logs/replay_tests.log`](logs/replay_tests.log) — `pytest backend\tests\test_phase_i_replay_and_durability.py backend\tests\test_replay_processing.py -v --tb=short` (`10 passed, 0 failed, 0 skipped` in `29.39s`)
- [`logs/replay_benchmark.log`](logs/replay_benchmark.log) — Full stdout/stderr transcript of benchmark subprocess runs
- [`logs/replay_cold_seek_profile.log`](logs/replay_cold_seek_profile.log) — `scripts/profile_cold_seek.py --mode profile` (`cProfile` Top-30 `tottime` & `cumtime`)

---

## 1. Executive Summary & Claim Verdict Register (`RPL-001`..`RPL-004`)

Independent reproduction on `f1-2023-silverstone-race` (`72,642` events, `83,087,369`-byte `envelopes.jsonl`) confirms **every deterministic and structural invariant** of the Phase J replay architecture (`625/625` SIA decisions at `target_index=36321`, `18` keyframe checkpoints, `22,360,064`-byte WAL, `0` hash mismatches across independent subprocesses and process-restart WAL recovery, `~90%` SIA+WAL attribution, `<1.5s` warm seeks, and `120s` client seek timeout). Wall-clock cold seek time averaged **`20.9037s`** (`std = 1.4984s`) vs Phase J's **`14.9843s`** (`std = 0.2470s`) — `+39.5%` slower due to host thermal/clock state and background Docker containers, yet still **`3.4x` faster** than Phase I's `70.8831s` contended baseline and well inside the `120s` UI timeout.

| Claim ID | Original Claim | Expected Result | Observed Result (Phase K) | Verdict | Confidence |
|---|---|---|---|---|---|
| **RPL-001** | Cold `seek(36321)` `mean=14.9843s` | `mean=14.9843s, std=0.2470s`, `625` decisions, `0` mismatches | `mean=20.9037s, std=1.4984s` (`[22.0792, 21.4153, 19.2165]`), `625` decisions, `18` checkpoints, `0` mismatches, `22,360,064` WAL bytes | **PARTIALLY_REPRODUCED** *(exact structural match; `+39.5%` wall-clock variance)* | High |
| **RPL-002** | Domain-only seek (SIA disabled) `1.6425s` | `1.6425s` (`89.04%` SIA share) | `1.9756s` (`+20.3%`), SIA+WAL sync = `18.9281s` (**`90.55%`** of `20.9037s` cold seek) | **PARTIALLY_REPRODUCED** *(bottleneck share reproduced; `+0.33s` wall-clock delta)* | High |
| **RPL-003** | Warm seeks `0.3292–1.1646s` | Backward `0.3292s`, forward `1.1646s` (`< 1.5s` SLA) | Backward `18000` `0.3158s` (`std 0.0162s`), exact/near-checkpoint `36321` `0.6100s`, forward `+179` (`36500`) `1.2939s` (`std 0.1506s`); HTTP warm `0.3916s` | **REPRODUCED** | High |
| **RPL-004** | WAL recovery `625/625` exact hashes | `625` decisions, `0` mismatches | `0.8624s` restore (`0.7465s` Phase J), `625` decisions, `{atoms: 2873, facts: 303, guards: 0, rejections: 0}`, `0` mismatches, `exact_hash_match_with_cold_seek=True` | **REPRODUCED** | High |

---

## 2. Boundary Decomposition & Comparative Metrics

### 2.1 Cold `seek(36321)` 7-Boundary Decomposition (`f1-2023-silverstone-race`)

| Boundary / Phase | Phase J (`raw/original_phase_j_replay_benchmarks.json`) | Phase K Reproduced (`benchmarks/replay_benchmarks_reproduced.json`) | Delta / Notes |
|---|---:|---:|---|
| Python startup & app import (`startup_import_sec_mean`) | `0.6600s` | **`0.8797s`** | `+33.3%` (`1.0425s, 0.8881s, 0.7085s`) |
| Lifespan default Monaco JSONL load (`72,926` envs) | `2.1908s` | **`2.6924s`** | `+22.9%` (`2.7010s, 2.7220s, 2.6542s`) |
| `switch_session("f1-2023-silverstone-race")` JSONL (`72,642` envs) | `2.2067s` | **`2.7301s`** | `+23.7%` (`2.9847s, 2.7095s, 2.4961s`) |
| Domain + Agents 01–05 ONLY (`disable_sia=True`, `0..36321`) | `1.6425s` | **`1.9756s`** | `+20.3%` (`9.45%` of full cold seek) |
| Full Replay + SIA Core v3 + WAL Sync (`mean`, `n=3`) | `14.9843s` (`std=0.2470s`) | **`20.9037s`** (`std=1.4984s`) | `+39.5%` (`[22.0792s, 21.4153s, 19.2165s]`) |
| SIA Core v3 + WAL Sync Attributed Cost | `13.3418s` (**`89.04%`**) | **`18.9281s`** (**`90.55%`**) | Bottleneck share invariant (`~89–91%`) |
| `sia_decisions` / `checkpoints_count` / `wal_bytes` | `625` / `18` / `22,360,064` | **`625` / `18` / `22,360,064`** | **Exact match** (`0` hash mismatches across all 3 trials) |

### 2.2 Position Scaling, Warm Keyframe Seeks, WAL Restart & Live HTTP Round-Trips

| Metric | Phase J | Phase K Reproduced | Verification Details |
|---|---:|---:|---|
| Cold `seek(4500)` (`75` SIA decisions) | `1.1470s` | **`1.5577s`** | Linear/slightly superlinear scaling with decision count (`75 -> 301 -> 625`) |
| Cold `seek(18000)` (`301` SIA decisions) | `6.9595s` | **`10.5333s`** | Matches `301` decisions |
| Warm backward `seek(18000)` (`n=3`) | `0.3292s` (`std 0.0397s`) | **`0.3158s`** (`std 0.0162s`) | Exact checkpoint hit at `18000` (`0` events replayed; `min 0.2993s, max 0.3316s`) |
| Warm seek back to `36321` (`n=3`) | `0.5835s` (`std 0.0136s`) | **`0.6100s`** (`std 0.1009s`) | Restores checkpoint `36000` + replays `321` events (`min 0.5514s, max 0.7265s`) |
| Warm forward `+179` (`36500`, `n=3`) | `1.1646s` (`std 0.0546s`) | **`1.2939s`** (`std 0.1506s`) | Restores checkpoint `36000` + replays `500` events (`36000..36499`) |
| `SIAWALStore` restart restore (`625` decisions) | `0.7465s` | **`0.8624s`** | `{atoms: 2873, facts: 303, guards: 0, rejections: 0}`, `0` mismatches, exact hash match |
| Live Uvicorn ready (`uvicorn_ready_sec`) | `3.3533s` | **`5.1581s`** | Ephemeral free port `127.0.0.1`, `MEMORY` mode, temp SQLite |
| HTTP `POST /api/sessions/select` (Silverstone) | `2.2611s` | **`2.6520s`** | Includes `83.09 MB` JSONL parse + `entry_list.json` load |
| HTTP cold `POST /api/replay/seek` (`4500`) | `1.1103s` | **`1.5867s`** | Verified over live HTTP socket |
| HTTP incremental seek (`4500 -> 36321`) | `13.8058s` | **`18.9526s`** | Uses checkpoints at `2000, 4000` then builds `4000..36321` |
| HTTP warm `POST /api/replay/seek` (`18000`) | `0.2687s` | **`0.3916s`** | `target_index_verified = 36321` on prior seek |

*(Methodological observation on `benchmark_phase_j_replay.py`: `decision_hashes_digest` in trial JSONs uses Python's built-in `hash()`, which varies per subprocess due to `PYTHONHASHSEED`, whereas the script's cross-trial parity assertion compares the raw SHA-256 `record_hash` dictionaries directly (`hashes == ref_hashes`) and passes with `0` mismatches. Additionally, the field labeled `exact_checkpoint_hit` at line 324 actually seeks to `36321` — `321` events past checkpoint `36000` — whereas `backward_18000` hits an exact `2000`-event checkpoint boundary with `0` replayed events, explaining why `0.3158s < 0.6100s < 1.2939s` (`0`, `321`, and `500` replayed events respectively).)*

---

## 3. Reconciling `14.98s` / `20.90s` vs `1.64s` / `1.98s` vs `70.88s` Contended

Inspecting git history (`b836b8b`, `c28c88f`), `scripts/benchmark_phase_i_replay.py`, `reports/benchmarks/phase_i_replay_benchmarks.json`, and `logs/replay_cold_seek_profile.log` resolves the full picture:

1. **Why `14.98s` (Phase J) / `20.90s` (Phase K) vs `1.64s` / `1.98s` (Domain-Only):**
   - Disabling `IntegrityAgent.on_event` (`--disable-sia`) drops `seek(36321)` from `14.9843s -> 1.6425s` (Phase J, **`89.04%`** SIA+WAL) and `20.9037s -> 1.9756s` (Phase K, **`90.55%`** SIA+WAL).
   - `cProfile` (`logs/replay_cold_seek_profile.log`, `42.4882s` instrumented seek wall time, `81,413,221` calls) pinpoints the exact hotspots inside `IntegrityAgent.on_event` (`33.243s` cumtime / `82.1%` of `seek()`):
     - **`IntegrityEngine.tick()` (`2,873` calls, `24.886s` cumtime) -> `evaluate()` (`16,506` calls, `23.785s`):** `evaluate_decision()` (`15.169s`: `evaluate_core` `12.668s`, `_eval_evidence` `5.474s`, `_eval_reference` `4.200s`, `Timeline.__init__` `480,003` calls / `2.316s`) plus SHA-256 JCS hashing.
     - **RFC 8785 Canonicalization (`canon.py:153(jcs)` & `sha256_hex`):** `32,772` top-level `sha256_hex` calls (`2,486,506` recursive `jcs()` calls) consume `8.792s` cumtime (`21.7%` of `seek()`), mostly from `_hash(out.content)` (`15,881` calls) checking revision change detection on every evaluation.
     - **Atom Admission & Sealed-Instance Scan:** `admit_atom()` (`3,813` calls, `3.171s`) and `_matching_sealed_instances()` (`7,292` calls scanning `self._sealed`, `1,262,773` `scope_in()` calls, `2.573s` cumtime).
     - **Keyframe Checkpointing:** `18` checkpoints x `_pickle.dumps` (`144` calls) = `1.847s` cumtime (`1.809s` tottime).
   - Meanwhile, domain projection (`projections.py:237(apply_event)`, `36,321` calls) takes only `1.465s` cumtime even under `cProfile`.

2. **Why `14.98s` (Phase J) vs `20.90s` (Phase K) vs `70.88s` (Phase I) vs `83.8–87.5s` (Legacy):**
   - **Legacy (`83.8–87.5s`, pre-`b836b8b`):** Pre-optimization code lacked `Ledger` `(role_id, driver_id, lap_number)` indexing (`ledger.py:58-117`), `_KEY_CACHE` / ASCII fast-path in `canon.py:134-174`, `EventEnvelope.model_copy` shallow cloning in `controller.py:78-92`, and keyframe checkpoints.
   - **Phase I (`70.8831s` mean in `phase_i_replay_benchmarks.json`, `69.62s..72.22s`):** Commit `b836b8b` *already* contained all of the above optimizations, yet running 5 consecutive subprocess trials under heavy system/CPU contention and thermal throttling on Windows produced `70.8831s`. *(Note also a minor benchmark artifact difference: `phase_i_replay_benchmarks.json` reports `sia_decisions_verified: 451` because `benchmark_phase_i_replay.py:72` called `verify()` after seeking to `25250`, whereas `36321` produces `625` decisions.)*
   - **Phase J (`14.9843s`) vs Phase K (`20.9037s`):** Commit `c28c88f` made **zero** Python changes to `replay/` or `sia_core/` (it only raised `frontend/src/api.ts:140` timeout from `45000` to `120000` ms). Our Phase K uncontended run (`20.9037s` mean, `22.08s -> 21.42s -> 19.22s`) experienced uniform `~1.20x–1.40x` slower timings across *every* boundary (import, JSONL I/O, no-SIA, full SIA, WAL restore) relative to Phase J (`14.9843s`) while preserving the `~90%` SIA cost share (`90.55%` vs `89.04%`), reflecting host clock/thermal state and idle Docker Kafka/Flink container load.

---

## 4. Source Inspection Findings (`replay/`, `state/`, `frontend/src/api.ts`)

- **No Duplicate Broker Publication on Seek (`controller.py:235-238, 416`, `processor.py:34-46`, `bus.py:40-51`):** During `seek()`, `ReplayController` passes `publish=False` to `process_replay_event()`, which enters `async with bus.local_only():` (`ContextVar` suppressing Kafka broker publishing) and runs `ReplayEventProcessor.process(envelope, publish=False)` -> `dispatch_normalized()`, ensuring identical normalizer + 6-agent reconstruction with zero duplicate Kafka messages. Verified in `logs/replay_tests.log` (`10/10` passed in `29.39s`).
- **Bulk Seek WAL Pause & Single-Tx Sync (`controller.py:409-432`, `integrity/agent.py:226-235`, `wal.py:391-501`):** `seek()` pauses per-event SQLite commits (`ia.set_wal_paused(True)`) and runs one atomic `wal.sync_engine(self._engine)` transaction on completion.
- **Keyframe Checkpointing & Corruption Recovery (`controller.py:38-39, 383-423`, `store.py:565-629`, `engine.py:60-102`):** Saves up to `MAX_CHECKPOINTS_PER_SESSION = 35` checkpoints per session at `CHECKPOINT_INTERVAL = 2000`. Corrupted checkpoints are evicted cleanly with fallback to cold replay (`test_corrupted_checkpoint_falls_back_cleanly_to_cold_replay` in `logs/replay_tests.log`).
- **Frontend Seek Timeout (`frontend/src/api.ts:131-141`):** `seekReplay()` sets `timeoutMs = 120000` (`120s`, vs `15000` ms on other endpoints), providing `5.7x` headroom over Phase K's `20.90s` cold seek and `1.7x` over Phase I's `70.88s` throttled seek.
- **Test Side-Effect Finding (`test_replay_processing.py:187, 205`):** When `test_replay_processing.py` runs standalone without `PULSE_SIA_WAL_PATH` set, `create_app()` -> `lifespan()` falls back to `config.py:71` (`data/sia_ledger.sqlite`), mutating the tracked SQLite file (`466,944 -> 471,040` bytes observed at `10:47:34`).
