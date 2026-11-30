# Persistence and Reliability: Three Different Kinds of State

The word “durability” is overloaded in this repository. An owner needs to distinguish at least three state domains: the transient PULSE operational projection, SIA's decision/evidence/revision ledger, and Kafka-consumer processing coordinates. Treating any one of them as “the database” leads to incorrect recovery expectations. [A-PULSE-06, A-SIA-04, A-KAFKA-02]

## State map

| State domain | Main implementation | What it preserves | What recovery means | What it does not preserve |
|---|---|---|---|---|
| Operational projection | `pulse.state.store.StateStore` | Current session/driver/track/strategy/timeline/finding/assessment views, active/retired runs, agent registry, listeners | Rebuild from replay/source processing | An append-only source archive or general database of every dashboard state. |
| Integrity ledger | `sia_core.wal.SIAWALStore` | Contracts, atoms/facts/guards, instances, assessment revisions, quarantine per `session_id` | Reconstruct SIA engine/index and query history/as-of/chain | PULSE's whole operational projection or Kafka offsets. |
| Consumer idempotency | `IdempotentVerdictSink` in `pulse_verdicts.sqlite` | Processed `(topic, partition, offset)` coordinates and metadata | Skip already applied normalised records before commit | SIA contracts/verdict chains, source captures, or UI state. |
| Source/evaluation artifacts | captures, corpora, reports, CALIBRE archives | Input or research material on filesystem/bundle | Re-read/replay/verify according to their own manifests | A general online event log managed by StateStore. |

## PULSE's in-memory operational state

`StateStore` is designed for the application’s serving loop. Its record methods consume canonical events, specialist findings, and fused PULSE assessments; projections then power the router and typed listener stream. It also tracks retired runs, so the system can ignore late traffic from a prior replay/session after an operator switches context. [A-PULSE-06, A-PULSE-05]

This is a legitimate reliability decision for a replay-oriented application: an operational read model can be reconstructed from an available capture rather than taking every update as an immutable source fact. The trade-off is that a process restart cannot magically restore the dashboard’s entire state from `StateStore` alone. A maintenance runbook should therefore know its replay/capture inputs and selected session before treating a blank dashboard as data loss. [A-PULSE-05, A-PULSE-06]

## SIA SQLite WAL

When Agent 06 receives a `wal_path`, it creates `SIAWALStore`. On initialization the store opens SQLite with `PRAGMA journal_mode=WAL` and `PRAGMA synchronous=NORMAL`; it creates tables for session-scoped contracts, atoms, facts, guards, decision instances, assessment revisions, and quarantine entries. Write methods insert/update the records under their session partition. [A-SIA-04]

The reconstruction contract matters more than the table names. `load_engine()` creates a new `IntegrityEngine`, registers stored contracts, recreates decision instances, admits saved atoms/facts/guards in sequence order, rebuilds assessment histories/index/finality, restores quarantine data, and reconnects the ledger clock. Agent 06's `restore_from_wal()` adopts that engine when it finds state. The outcome is a recoverable evidence and verdict history, not merely a pile of JSON blobs. [A-SIA-04, A-PULSE-08]

### Revision chains and bitemporal queries

SIA assessment records carry canonical content hash, previous record hash, record hash, revision number, knowledge time, and reason. The `BitemporalIndex` can retrieve the head/history and choose the assessment as known at K. This allows a user to ask “what did the system know before a later correction?” rather than confusing the newest result with contemporaneous knowledge. [A-SIA-03]

Hash chaining detects tampering/broken continuity within stored records. It does not make the underlying provider data independently trustworthy, nor does it substitute for backup, external replication, key custody, or database operations policy—none is established in the repository. [A-SIA-04, E-OPEN-02]

## Kafka-coordinate SQLite

The Kafka branch has a different failure boundary. It reads batches with manual commits. For each valid normalised record, it checks `IdempotentVerdictSink.has_verdict(topic, partition, offset)`. After handler routing, it records that coordinate, adds the next offset to the pending commits, and commits the collected offsets. Retired/stale runs and tombstones are advanced without routing. Poison records are DLQ'd and their offsets also advance. [A-PULSE-01, A-KAFKA-02]

This store protects PULSE from reapplying the same consumer coordinate on a consumer retry/restart. It is not a ledger of all domain verdicts despite the class name; its identity unit is the broker coordinate. Keep its schema/lifecycle separate from SIA's domain decision revision chain.

## Transaction boundaries and limits

| Boundary | Atomicity evidence | Caveat |
|---|---|---|
| SIA individual persistence methods | SQLite `with self._conn` transactions around table writes | Repository documentation does not state cross-process locking/backup/replication strategy. |
| PULSE normalized-record processing | Route, coordinate insert, then collect/commit offset in consumer loop | A crash across service/broker/database boundaries must be reasoned about per failure window; do not assert global exactly-once. |
| Kafka-to-Kafka `TransactionalProcessor` | Separate implementation supports transactional work | Its existence is not evidence every PULSE path invokes it. |
| Replay seek | local-only reconstruction with WAL pause/sync | It deliberately rebuilds state, rather than being a transaction that rewrites source history. |

## Reliability walkthrough: process restart with SIA WAL

1. During a session, Agent 06 admits material and appends assessment revisions with a configured WAL.
2. The process stops. `StateStore`'s live projection is not independently preserved.
3. On a new agent instance, `restore_from_wal()` can recover integrity ledger/index state for the selected session, including last seen revision signatures.
4. A selected replay/capture can rebuild the PULSE projection and specialist state. If it recreates the same evidence, the SIA reconstruction/revision rules remain visible and auditable.
5. The operator should verify the chain and inspect session/run scope before assuming that recovered state belongs to the currently served replay. [A-PULSE-05, A-PULSE-08, A-SIA-03, A-SIA-04]

## Tests and evidence

SIA tests exercise durability/hardening, finality, properties, and formal invariants; PULSE replay tests exercise recovery/seek/isolation paths; Kafka integration tests and retained benchmark reports exercise infrastructure-qualified scenarios. These validate named cases, not an unbounded disaster-recovery guarantee. [B-SIA-01, B-REPLAY-01, B-KAFKA-01]

## Common misconceptions

- **“WAL means every state change is preserved.”** Only the store that receives it persists it; PULSE projections remain operational/in-memory. [A-PULSE-06, A-SIA-04]
- **“The consumer coordinate is the SIA verdict.”** One is a transport idempotency key; the other is a domain decision record. [A-KAFKA-02, A-SIA-03]
- **“A hash chain is a backup plan.”** It is an integrity linkage mechanism, not a retention/replication policy. [E-OPEN-02]
- **“Recovery is automatic for any session.”** It depends on configured paths, session partition, available source material, and selected run/session. [A-PULSE-05, A-PULSE-08]

**After this chapter, an owner should be able to say exactly what survives a restart, what must be replayed, and which database to inspect for which kind of incident.**
