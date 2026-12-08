# SIA fault-injection benchmark (simulated race, known ground truth)

20 drivers x 12 laps, fault rate 0.1, seed 7.

| Fault | Faulty units | Precision | Recall | False-hold rate | Event p50 / p95 ms | Peak MB |
|---|---|---|---|---|---|---|
| NONE | 0 | n/a | n/a | 0.0 | 42.389 / 77.871 | 9.77 |
| STALE_FEED | session | n/a | 0.0 | 0.0 | 12.937 / 20.794 | 9.76 |
| DUPLICATED_ORIGIN | 22 | 1.0 | 1.0 | 0.0 | 12.819 / 20.507 | 10.21 |
| UNIT_ERROR | 22 | 1.0 | 1.0 | 0.0 | 12.874 / 20.348 | 9.81 |
| LATE_AFTER_FINAL | 22 | 1.0 | 1.0 | 0.0 | 11.969 / 20.191 | 10.27 |
| DROPPED_EVENTS | 22 | 1.0 | 1.0 | 0.0 | 12.308 / 20.364 | 10.07 |

STALE_FEED: detected=False, first non-HEALTHY revision None s of event time after the feed stopped (hard freshness limit 120 s), recovered to HEALTHY when it resumed: True.
Latency is per event through IntegrityAgent.on_event (admission + engine tick), measured without tracemalloc.
