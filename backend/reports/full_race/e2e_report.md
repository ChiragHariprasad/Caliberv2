# PULSE Five-Agent End-to-End Pipeline Verification Report

- **Status**: **PASSED**
- **Session ID**: `e2e-session-93de46`
- **Run ID**: `run-fded98c8`
- **Execution Mode**: `REPLAY`
- **Timestamp**: `2026-11-28T12:02:30.076036+00:00`
- **Total Latency**: `7825.5 ms`
- **Transport Verified**: `KAFKA (localhost:19092,localhost:19093,localhost:19094)`
- **Flink Engine Verified**: `RUNNING (pulse-canonical-normalizer-v3, 5 normalized domains from 9 raw topics)`

## Stage Reconciliation Summary

| Stage Name | Status | In | Out | Drop | Latency (ms) |
|---|---|---|---|---|---|
| `1.PREFLIGHT` | **PASSED** | 0 | 1 | 0 | 2769.01 |
| `2.RAW_SCENARIO_INGEST_KAFKA` | **PASSED** | 9 | 9 | 0 | 337.62 |
| `3.FLINK_STREAM_NORMALIZATION` | **PASSED** | 9 | 9 | 0 | 1553.75 |
| `4.AGENT_1_EVENT_CONTROL` | **PASSED** | 4 | 6 | 0 | 378.68 |
| `5.AGENT_2_TRACK_STATE` | **PASSED** | 2 | 2 | 0 | 65.82 |
| `6.AGENT_3_VEHICLE_RESPONSE` | **PASSED** | 1 | 1 | 0 | 74.22 |
| `7.AGENT_4_TYRE_STRATEGY` | **PASSED** | 2 | 1 | 0 | 75.94 |
| `8.AGENT_5_CONSEQUENCE_FUSION` | **PASSED** | 10 | 4 | 0 | 193.29 |
| `9.FAULT_INJECTION_AND_DATA_QUALITY` | **PASSED** | 2 | 2 | 0 | 74.14 |
| `11.STATE_STORE_LINEAGE_AND_API` | **PASSED** | 14 | 14 | 0 | 2086.91 |

## Specialist Agent Findings Lineage

- **[AGENT_5]** REVISION_CHAIN_CONFIRMED: `` outputs