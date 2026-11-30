---
title: Glossary
tags: [caliber, glossary]
status: current
related: ["[[00 Start Here]]"]
---

# Glossary (vault quick reference)

**TL;DR** — Short definitions with links to the note where each term matters. The full glossary with F1, streaming, SIA and CALIBRE sections is [15-glossary](../15-glossary.md).

| Term | One-line meaning | Where |
|---|---|---|
| EventEnvelope | Canonical event with source, run, session, time, subject, payload, quality | [[06 Streaming Kafka and Flink]] |
| Raw / normalised topic | Kafka streams before / after Flink or Python normalisation | [[06 Streaming Kafka and Flink]] |
| run_id | One execution of a replay/live session; retired on reset/seek | [[06 Streaming Kafka and Flink]] |
| Finding | One agent's conclusion | [[07 Agents and Fusion]] |
| Assessment (PULSE) | Fusion's versioned driver conclusion (v1, v2…) | [[07 Agents and Fusion]] |
| Clean air | Interval to car ahead ≥ 1.8 s | [[07 Agents and Fusion]] |
| Calibration status | Empirical vs prior model state | [[07 Agents and Fusion]] |
| Integrity state | DEGRADED < UNKNOWN < SUSPECT < HEALTHY | [[08 SIA Engine]] |
| Contract (DEC) | Rules for what evidence a decision needs | [[08 SIA Engine]] |
| Evidence atom / reference fact / guard | Observation / interpreting fact / stalled-feed statement | [[08 SIA Engine]] |
| Origin closure | All upstream sources of an origin; disjoint ⇒ independent | [[08 SIA Engine]] |
| Witness | Named reason code for a state | [[08 SIA Engine]] |
| Envelope | Range of states an open decision can still reach | [[08 SIA Engine]] |
| Finality / quarantine | Decision sealed when slots close; later evidence held outside ledger | [[08 SIA Engine]] |
| Knowledge time K / valid time | When we knew / when it was true | [[08 SIA Engine]] |
| Content hash / record hash | What was concluded / chain link | [[08 SIA Engine]] |
| Bundle / manifest digest | Self-verifying directory archive | [[09 CALIBRE Core]] |
| Data regime | SYNTHETIC, LAB, PUBLIC, PREVIEW (+ LICENSED, INSTITUTIONAL in CALIBRE) | [[11 Data and Lineage]] |
| Capture | Pre-built event file replayed as a session | [[11 Data and Lineage]] |
| Progress | 0–1 fraction of a lap used to place cars | [[12 Circuits]] |
| SSE | Server push stream `/api/stream` | [[10 Frontend]] |
| Phase H/I/J/K, DEF-xx | Late-November work stages; audit defect IDs | [[03 History Timeline]], [[16 Gaps and Open Questions]] |
