# Delivery Semantics

## Summary

Delivery semantics describe what can happen after failure. Guarantees apply only to a **defined boundary**, not automatically to every external system.

## Key Concepts

| Semantics | Possible result |
|---|---|
| At most once | Loss |
| At least once | Duplicates |
| Exactly once processing | One effect within the supported boundary |
| Effectively once | Duplicates do not change the final result |

- Committing progress before processing risks loss
- Processing before committing progress risks duplicates
- Kafka transactions can coordinate supported Kafka reads and writes

## Deep Dive

**It all comes from one uncertainty**

A sends, B processes, the confirmation is lost. A cannot know. If it does not send again, loss is possible. If it does, duplication is possible. No protocol removes this uncertainty. What we can do is make duplicates have no effect. That is the complete theory, and the rest is mechanism.

**Where the choice is made in a consumer**

Commit the position and then process: a crash between the two loses records. Process and then commit: a crash repeats records. The order of two lines decides the semantics. Automatic commits choose for you, by a timer, and can do either, depending on how your processing is written.

**Three ways to make a repeat harmless**

1. Idempotent operation: set the value, replace the partition, upsert by key
1. Deduplication: remember processed IDs, in the same transaction as the effect
1. Atomic position: store the offset together with the result in the same database

The third is elegant: on restart you read the offset from your own database. The result and the progress cannot disagree.

**What Kafka offers**

The idempotent producer gives each producer an ID and each record a sequence number, so a retry does not create a second copy in the partition. It covers one producer session and retries made by the client, not your application sending the same business event twice. Transactions write to several partitions and commit consumer offsets atomically. Consumers with read_committed do not see aborted records. Together, read, process and write within Kafka become exactly once.

**Where it ends**

A call to an external API, an email, a row in another database are outside. If your function runs twice, they happen twice. In a Kafka Streams or Flink job, only state and supported sinks are protected. When someone claims exactly once, ask: from where to where?

**Two-phase commit sinks**

Flink can prepare an external transaction at a checkpoint and commit when the checkpoint is complete. Results become visible only at checkpoints, so a 1-minute interval means up to a minute of delay. The external system must keep prepared transactions through a restart. Idempotent upserts are usually simpler.

**Deduplication needs a limit**

Remembering all IDs for ever is impossible. Keep them for a time longer than the longest possible repeat, for example 7 days if producers may retry for 3. At 1,000 events per second and 50 bytes, 7 days are 605 million IDs and 30 GB. A Bloom filter reduces this but can wrongly drop new events, so it is suitable only where a small loss is acceptable, or in front of an exact check.

**Duplicates from outside**

Even perfect infrastructure cannot see that a user clicked twice, or that a producer application restarted and sent its file again. Only a business key, such as an order number, can recognize it. So end-to-end correctness is always partly an application matter.

**Loss is harder to see than duplication**

Duplicates are visible as repeated keys. Lost events are invisible. Use sequence numbers for each producer and detect gaps, or reconcile counts with the source. At-most-once can be acceptable for metrics, never for money.

**Testing**

Stop the process after the effect and before the commit. Restart. Compare. Repeat after the commit and before the effect. Two tests that prove your semantics.

**Crash between effect and commit**

```python
import sqlite3

def consume(db, log, crash_after=None, atomic=False):
    start = db.execute("SELECT next FROM pos").fetchone()[0]
    for offset in range(start, len(log)):
        db.execute("UPDATE total SET v = v + ?", (log[offset],))
        if not atomic:
            db.commit()
        if offset == crash_after:
            db.rollback()
            return
        db.execute("UPDATE pos SET next = ?", (offset + 1,))
        db.commit()

for atomic in (False, True):
    db = sqlite3.connect(":memory:")
    db.executescript("CREATE TABLE total(v); CREATE TABLE pos(next); INSERT INTO total VALUES (0); INSERT INTO pos VALUES (0);")
    consume(db, [10, 20, 30], crash_after=1, atomic=atomic)
    consume(db, [10, 20, 30], atomic=atomic)
    print(atomic, db.execute("SELECT v FROM total").fetchone()[0])
    db.close()
```

**Output:** False 80, then True 60. Storing result and position together counts each event once.

**How large is the memory of IDs?**

```python
ids = 1000 * 86_400 * 7
print(ids, round(ids * 50 / 1e9, 1))
```

**Output:** 604800000 30.2

## AWS and GCP

| Service | Plan for |
|---|---|
| AWS Kinesis or MSK | Consumer retries and duplicate handling |
| AWS SQS | Duplicate handling, with FIFO features where suitable |
| GCP Pub/Sub | Subscription guarantees, redelivery and consumer idempotency |
| GCP Managed Service for Apache Kafka | Kafka client and transaction settings |

## Examples

**Python: compare commit order**

```python
def run(commit_first):
    committed, processed, crashed = 0, [], False
    while committed < 1:
        if commit_first:
            committed = 1
        else:
            processed.append("e1")
        if not crashed:
            crashed = True
            continue
        if not commit_first:
            committed = 1
    return processed

print(run(True), run(False))
```

**Output:** [] ['e1', 'e1']. The first loses an event, and the second repeats it.

**Python: make duplicates harmless**

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE payments (event_id TEXT PRIMARY KEY, amount INTEGER)")
for event in [("e1", 20), ("e1", 20), ("e2", 30)]:
    with db:
        db.execute("INSERT INTO payments VALUES (?, ?) ON CONFLICT DO NOTHING", event)
print(db.execute("SELECT SUM(amount) FROM payments").fetchone()[0])
db.close()
```

**Output:** 50

**Python: commit data and offset together**

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE results (total INTEGER)")
db.execute("CREATE TABLE progress (next_offset INTEGER)")
db.execute("INSERT INTO results VALUES (0)")
db.execute("INSERT INTO progress VALUES (0)")
db.commit()

def process(offset, amount, crash=False):
    with db:
        if offset < db.execute("SELECT next_offset FROM progress").fetchone()[0]:
            return
        db.execute("UPDATE results SET total = total + ?", (amount,))
        if crash:
            raise RuntimeError("crash")
        db.execute("UPDATE progress SET next_offset = ?", (offset + 1,))

try:
    process(0, 20, crash=True)
except RuntimeError:
    pass
process(0, 20)
process(0, 20)
print(db.execute("SELECT total FROM results").fetchone()[0])
db.close()
```

**Output:** 20

## Common Pitfalls

- Claiming exactly once for emails or external APIs
- Committing before durable processing
- Using a non-stable deduplication key
- Confusing producer idempotence with end-to-end deduplication

## Interview Questions

**1. At least once or at most once?**

At least once can repeat. At most once can lose.

**2. What does exactly once require?**

Coordinated progress, state and output within a supported boundary.

**3. Why use idempotent consumers?**

They make repeated delivery safe.

## Interview Answers in Depth

**Is exactly once possible?**

**Strong answer:** Exactly-once delivery over an unreliable network is not, but an exactly-once effect within a boundary is: replay plus atomic state and progress, or idempotent writes. Kafka transactions give it for read, process and write inside Kafka. External effects need idempotency keys or transactions.

**Trap:** enabling a setting and calling the whole pipeline exactly once.

**How do you write from Kafka to PostgreSQL without duplicates?**

**Strong answer:** In one database transaction I upsert the results by event key and store the partition offset. On restart I seek to the stored offset. Alternatively, upsert by a unique event ID with at-least-once reading. I test by crashing between steps.

**Follow-up: what if two consumers own the partition for a moment?** I store the offset with a condition, so an old owner's write is rejected, or rely on unique keys.

**Which semantics do you choose for page-view metrics and for payments?**

**Strong answer:** Metrics: at least once with approximate deduplication, or even at most once at very high volume. Payments: at least once with strict idempotency by payment ID, and reconciliation.

## Links

- Idempotency and Reprocessing
- ACID and Transactions
