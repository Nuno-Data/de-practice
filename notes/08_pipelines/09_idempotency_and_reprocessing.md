# Idempotency and Reprocessing

## Summary

An idempotent operation has the **same final effect when repeated**. This makes retries and recovery safer, especially when a result is uncertain.

## Key Concepts

| Technique | Example |
|---|---|
| Stable key | Event ID or order ID |
| Upsert | Update the same row |
| Partition replacement | Rebuild one date |
| Deduplication ledger | Record completed event IDs |
| Atomic publication | Switch complete versions |

- Deterministic input and code also matter
- External emails, payments or API writes need their own idempotency strategy

## Deep Dive

**The definition that matters in practice**

An operation is idempotent if doing it again leaves the same final state. Setting the thermostat to 20 degrees is idempotent. Turning it up by 2 is not. Pipelines should set, not add. Almost every technique in this field is a way to turn add into set.

**Why you cannot avoid repetition**

A client sends a request and gets no answer. Did it happen? There is no way to know from the silence alone. The request may be lost, or the answer may be. So any reliable system must retry, and any system that retries must expect repetition. Exactly-once delivery over an unreliable network cannot be guaranteed. Exactly-once effect can be achieved by combining retries with idempotency.

**Four ways to turn add into set**

| Technique | Key question |
|---|---|
| Upsert by natural key | What identifies this fact? |
| Replace a partition | What unit do I own completely? |
| Record of processed IDs | Can I commit it with the effect? |
| Conditional write | What state do I expect before? |

**The deduplication ledger and its trap**

Insert the event ID into a table of processed events. If it already exists, skip. The trap is the gap between recording and effect. Record first, then crash: the effect is lost, and the retry skips it. Effect first, then crash: the effect happens twice. Only committing both in one transaction removes the gap. If the effect is in another system, you need that system's support, such as an idempotency key, or a design in which repeating is harmless.

**External effects**

An email, a payment or a shipment cannot be rolled back. Use an outbox: in one transaction, write the business change and a message to send. A separate process sends messages and marks them. If it crashes after sending but before marking, the message is sent again, so the receiver should deduplicate by message ID. You move the uncertainty to a place where it can be handled.

**Determinism**

Idempotency assumes that the same input gives the same output. Hidden inputs break it: the current time, random numbers, a reference table that has changed, an unordered LIMIT, a model that was retrained. Pass the run's logical date as a parameter, fix seeds, order fully, and record versions of reference data. Then a rerun for January uses January's rules, if that is what you want.

**Reprocessing has two meanings**

Repair: the code was wrong, and we want the correct result for the past. Reproduce: an auditor wants exactly what we reported. They need different things. Repair uses new code on old data. Reproduction needs old code, old data and old reference values. Decide which one you support, and keep versions accordingly.

**Deduplication windows**

Keeping every event ID for ever is expensive. Keep them for a window longer than the longest possible redelivery, and rely on another guard beyond it, such as a unique key in the target. State the window, because an event replayed from an archive may be older.

**Concurrency**

Two runs of the same job at the same time can both see that nothing is done. Use a unique constraint, a lock with expiry, or limit the orchestrator to one active run. And beware of a zombie: a job that was declared dead but still runs, and writes late. Fencing, such as a run number that the target checks, prevents an old run from overwriting a newer one.

**Test it, do not claim it**

Run the job twice with the same input and compare counts, totals and hashes. Kill it in the middle and run again. Run two copies at once. Deliver input in a different order. These four tests find most violations.

**Fencing an old run**

```python
target = {"value": None, "run": 0}

def write(run, value):
    if run < target["run"]:
        return "rejected"
    target.update(value=value, run=run)
    return "written"

print(write(2, "new"), write(1, "late result of old run"), target["value"])
```

**Output:** written rejected new

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Conditional write | DynamoDB conditions, S3 conditional writes | Firestore transactions, Cloud Storage preconditions |
| Message deduplication | SQS FIFO features plus consumer logic | Pub/Sub exactly-once features plus consumer logic |
| Warehouse upsert | Redshift MERGE | BigQuery MERGE |

## Examples

**Python: process an event once**

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE processed (event_id TEXT PRIMARY KEY)")
db.execute("CREATE TABLE balance (amount INTEGER)")
db.execute("INSERT INTO balance VALUES (0)")

def handle(event_id, amount):
    with db:
        cursor = db.execute("INSERT INTO processed VALUES (?) ON CONFLICT DO NOTHING", (event_id,))
        if cursor.rowcount:
            db.execute("UPDATE balance SET amount = amount + ?", (amount,))

handle("e1", 20)
handle("e1", 20)
print(db.execute("SELECT amount FROM balance").fetchone()[0])
db.close()
```

**Output:** 20

**SQL: replace a date safely**

```sql
CREATE TABLE daily_totals (day TEXT PRIMARY KEY, total REAL);
INSERT INTO daily_totals VALUES ('2026-01-01', 20)
ON CONFLICT (day) DO UPDATE SET total = excluded.total;
INSERT INTO daily_totals VALUES ('2026-01-01', 20)
ON CONFLICT (day) DO UPDATE SET total = excluded.total;
SELECT * FROM daily_totals;
```

**Result:** one row with 20

**Python: make a run key**

```python
import hashlib, json

def run_key(pipeline, start, end, version):
    text = json.dumps([pipeline, start, end, version], separators=(",", ":"))
    return hashlib.sha256(text.encode()).hexdigest()[:12]

print(run_key("orders", "2026-01-01", "2026-01-02", "v1") == run_key("orders", "2026-01-01", "2026-01-02", "v1"))
print(run_key("orders", "2026-01-01", "2026-01-02", "v1") == run_key("orders", "2026-01-01", "2026-01-02", "v2"))
```

**Output:** True, then False

**Python: publish a complete version**

```python
import json, os, tempfile
from pathlib import Path

with tempfile.TemporaryDirectory() as folder:
    root = Path(folder)
    (root / "version-2").mkdir()
    (root / "version-2" / "data.json").write_text("[1,2]", encoding="utf-8")
    temporary = root / "current.tmp"
    temporary.write_text(json.dumps({"version": "version-2"}), encoding="utf-8")
    os.replace(temporary, root / "current.json")
    print(json.loads((root / "current.json").read_text(encoding="utf-8"))["version"])
```

**Output:** version-2

## Common Pitfalls

- Appending again on every retry
- Marking an event processed before its effect commits
- Using the current time inside a replayed calculation
- Assuming exactly-once delivery covers every side effect

## Interview Questions

**1. What is idempotency?**

Repeating an operation leaves the same final result.

**2. How do you make an append safe?**

Use stable unique keys or replace a defined batch.

**3. Why is an uncertain timeout difficult?**

The operation may have succeeded even though the response was lost.

## Interview Answers in Depth

**What is idempotency and how do you achieve it?**

**Strong answer:** Repeating the operation leaves the same final state. I achieve it by writing state rather than increments: upsert by key, replace a partition, or record the event ID in the same transaction as its effect. I make inputs deterministic, prevent concurrent runs, and test by running twice and by killing it midway.

**Follow-up: what about sending emails?** Outbox plus a message ID that the sender or receiver uses to deduplicate.

**Trap:** checking whether it exists before inserting, without a constraint. Two runs can pass the check together.

**Is exactly-once possible?**

**Strong answer:** Exactly-once delivery is not possible in general over an unreliable network. Exactly-once effect is possible within a boundary, by combining at-least-once delivery with idempotent or transactional processing. I always state the boundary.

**You found a bug in a calculation used for six months. What do you do?**

**Strong answer:** I measure the impact and who used it, agree whether to restate history, fix and test, rebuild into a shadow table from raw data, compare and explain the differences, publish atomically, notify users, and keep the old version for audit. Then I add the test that would have found it.

## Links

- ACID and Transactions
- Delivery Semantics
