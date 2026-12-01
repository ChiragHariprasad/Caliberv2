# 15 — Glossary

Terms are grouped by domain. "→" points to the document with more detail.

## A. Formula 1 terms

| Term | Meaning |
|---|---|
| **Lap** | One complete circuit of the track. |
| **Stint** | The run of laps between two pit stops on one set of tyres. |
| **Tyre compound** | Rubber type: Soft (S), Medium (M), Hard (H) for dry; Intermediate (I) and Wet (W) for rain. Pirelli's internal names C0–C6 map to S/M/H in the code. |
| **Tyre degradation ("deg")** | Lap-time loss per lap as tyres wear, in seconds per lap. → [06](06-pulse-agents-and-fusion.md) |
| **Pit stop / pit lane / pit loss** | Entering the pit lane to change tyres; *pit loss* is the time lost versus staying on track (~20 s green flag, less under SC/VSC). |
| **Pit window** | The range of laps where stopping is strategically sensible. |
| **Undercut / overcut** | Pitting before / after a rival to gain position through fresher tyres / clear track. |
| **Safety Car (SC)** | Real car that slows the field after an incident. |
| **Virtual Safety Car (VSC)** | All cars must keep a reduced delta speed; no physical car. |
| **Red flag** | Session suspended; followed by a restart. |
| **Yellow flag** | Local caution. |
| **Chequered flag** | End of the session. |
| **Clean air / dirty air (traffic)** | Running without / within the aerodynamic wake of a car ahead (the code uses a 1.8 s interval threshold). |
| **Gap / interval** | Time behind the leader / behind the car directly ahead. |
| **Sector, mini-sector** | Thirds of a lap / smaller timing segments. |
| **DRS** | Drag Reduction System, an overtaking aid (zones not modelled in current geometry). |
| **Track evolution** | Field-wide pace change as the track gains rubber or weather changes. |
| **Fuel effect** | Cars get faster as fuel burns off (~0.03–0.1 s per lap). |
| **Stewards / race control** | Officials who manage the race and issue decisions and messages. |
| **FIA / FOM** | Fédération Internationale de l'Automobile (governing body) / Formula One Management (commercial rights holder; `F1_FOM_TIMING` is the code's name for the official timing feed at the root of public data). |
| **SignalR live timing** | The official website's real-time data feed at `livetiming.formula1.com`. → [05](05-streaming-pipeline.md) |
| **FastF1, OpenF1, Jolpica (Ergast)** | Community data tools/APIs for F1 timing and results. → [11](11-data-captures-and-circuits.md) |

## B. Streaming and software terms

| Term | Meaning |
|---|---|
| **Event / EventEnvelope** | One record of something that happened; PULSE's canonical event format. → [05](05-streaming-pipeline.md) |
| **Apache Kafka** | Distributed append-only log used as message bus. |
| **Topic / partition / offset** | Named stream / ordered sub-stream / position in a partition. |
| **Broker, KRaft** | Kafka server; KRaft is Kafka's built-in consensus mode replacing ZooKeeper. |
| **Replication factor (RF), in-sync replicas (ISR)** | Number of copies; copies that are up to date (`min.insync.replicas=2` means two must acknowledge). |
| **Consumer group** | Consumers sharing the partitions of a topic. |
| **Idempotent producer** | Producer that cannot create duplicates through retries. |
| **Exactly-once semantics (EOS)** | Each record affects results exactly once; Kafka supports it with transactions. Not used end-to-end by the runtime. |
| **At-least-once** | Records may be re-delivered; duplicates must be handled by the consumer. |
| **DLQ (dead-letter queue)** | Topic for records that could not be processed (`calibre.dlq`). |
| **Apache Flink, job, checkpoint, watermark** | Stream-processing engine; a running pipeline; periodic recovery snapshot; event-time progress marker. |
| **upsert-kafka** | Flink sink that writes keyed records where the latest value per key wins. |
| **Normaliser** | Component turning raw events into the five canonical streams (Flink or Python). |
| **FastAPI, Uvicorn** | Python web framework and server. |
| **SSE (Server-Sent Events)** | One-way HTTP push from server to browser. → [09](09-api-and-security.md) |
| **CORS** | Browser rule about which origins may call an API. |
| **React, Vite, TypeScript** | UI library, dev server/bundler, typed JavaScript. |
| **SQLite, WAL** | Embedded database; Write-Ahead Logging journal mode allowing concurrent readers. |
| **Pickle** | Python's object serialisation; used for in-memory replay checkpoints. |
| **Keyframe / checkpoint (replay)** | Saved full state at an event index to speed up seeks. |
| **run_id** | Identifier for one execution of a replay/simulation/live session; retired on reset/seek. |

## C. PULSE terms

| Term | Meaning |
|---|---|
| **PULSE** | The streaming race-intelligence application. |
| **Agent 01–06** | Event Control, Track State, Vehicle Response, Tyre Strategy, Consequence Fusion, Integrity. → [06](06-pulse-agents-and-fusion.md) |
| **Finding** | One agent's typed conclusion. |
| **Assessment (PULSE)** | The fusion agent's versioned driver-level conclusion (v1 provisional, v2 superseding). |
| **Interpretation** | OBSERVED, DERIVED, INFERRED, PREDICTED. |
| **FindingStatus** | OBSERVED, PROVISIONAL, CONFIRMED, REJECTED, SUPERSEDED, UNRESOLVED, WITHDRAWN. |
| **CleanAirStatus** | CLEAN_AIR_CONFIRMED, TRAFFIC_AFFECTED, CLEAN_AIR_UNKNOWN. |
| **Calibration status** | Whether a model is fitted from this race's data (e.g. `STINT_ROLLING_CALIBRATED`, `DRIVER_STINT_CALIBRATED`, `EMPIRICAL_PIT_CALIBRATED`) or a prior (`PRIOR_UNMEASURED`). |
| **Data regime** | SYNTHETIC, LAB, PUBLIC, PREVIEW (PULSE registry); CALIBRE adds LICENSED and INSTITUTIONAL. |
| **Capture** | Pre-built event file replayed as a session. → [11](11-data-captures-and-circuits.md) |
| **Session registry** | The 13 selectable sessions. |
| **Transport mode** | KAFKA, MEMORY, SIMULATOR. |
| **StateStore / RaceStateProjector** | In-memory state and display projection feeding the API and SSE. |

## D. SIA terms

| Term | Meaning |
|---|---|
| **SIA** | Scoped Integrity Algebra; package `sia_core_v3`. → [07](07-sia-integrity-engine.md) |
| **Integrity state** | DEGRADED < UNKNOWN < SUSPECT < HEALTHY. |
| **Decision Evidence Contract (DEC)** | Rules for what evidence a decision needs. |
| **Role** | A named evidence or reference slot in a contract. |
| **Evidence atom** | One content-addressed observation. |
| **Reference fact** | Contextual fact (e.g. `session_t0`, `lap_start`) used to interpret evidence. |
| **Guard fact** | Statement that a source stalled or resumed. |
| **Decision instance** | One concrete decision, identified by contract and scope. |
| **Scope / scope class** | Which session/driver/lap/sector a decision or item concerns; classes SESSION, DRIVER_SESSION, DRIVER_LAP, SECTOR, ZONE. |
| **Typed time / time class** | Timestamp with a class (ABSOLUTE_UTC, SESSION_ELAPSED, LAP_RELATIVE, …). |
| **Origin, lineage, closure** | A data source; its upstream dependencies; the full set of its dependencies. |
| **Corroboration depth** | Number of additional independent agreeing sources (0 = single source). |
| **Witness** | A named reason code explaining a state (e.g. `UNRESOLVED_CONFLICT`). |
| **Diagnosis budget / resilience requirement** | Max faulty origins to blame; number of origin losses a decision must survive. |
| **Envelope** | Lowest and highest state a still-open decision could reach. |
| **Maturity / finality** | OPEN, STATE_RESOLVED, TUPLE_RESOLVED / FINAL when all slots closed. |
| **Slot, deadline, lateness, cutoff** | Expected evidence window; when absence becomes DEGRADED; extra time late evidence is accepted; deadline + lateness. |
| **Knowledge time (K) / valid time** | When the system knew something / when it was true. |
| **Bitemporal** | Indexed by both times; `as_of(K)` queries. |
| **Content hash / record hash** | Hash of what was concluded / hash linking a revision to its predecessor. |
| **JCS (RFC 8785)** | Canonical JSON serialisation used before hashing. |
| **Quarantine (post-finality)** | Holding late evidence for a sealed decision outside the ledger. |
| **Void** | Legitimately closing a decision whose evidence cannot exist. |
| **WAL store** | SQLite persistence for SIA (`sia_ledger.sqlite`). |

## E. CALIBRE terms

| Term | Meaning |
|---|---|
| **CALIBRE** | Umbrella research name; `calibre_core` archive library. → [08](08-calibre-core-durability-and-verification.md) |
| **Archive bundle, manifest digest** | Directory of files with a hashed manifest. |
| **Standalone verifier** | Stdlib-only script copied into each bundle. |
| **Domain pack, source pack** | Versioned vocabulary; source lineage with allowed claims per regime. |
| **Admission log (LOG v1.0)** | Hash-chained log replayable into SIA. |
| **A1–A5, AR-1…AR-10** | Reference agent archetypes and their rules. |
| **C01–C13** | Reference contract library. |
| **Threshold witness** | ABOVE / BELOW / INDETERMINATE classification against a limit with uncertainty. |

## F. Project process terms

| Term | Meaning |
|---|---|
| **Phase H, I, J, K** | Labels of development/validation stages in late November 2026: H reconstruction and verification, I scientific and performance fixes, J release candidate, K independent audit. → [02](02-history-and-evolution.md) |
| **DEF-01…DEF-10** | Defects listed by the Phase K audit. → [17](17-limitations-gaps-and-open-questions.md) |
| **ADR / PULSE-ADR** | Architecture Decision Records in the original and later decision logs. → [04](04-decision-log.md) |
| **LORO** | Leave-one-race-out evaluation. |
| **MAE, RMSE, PI95** | Mean absolute error, root-mean-square error, 95 % prediction-interval coverage. → [12](12-testing-validation-benchmarks.md) |
