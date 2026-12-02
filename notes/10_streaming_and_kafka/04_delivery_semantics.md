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

## Links

- Idempotency and Reprocessing
- ACID and Transactions
