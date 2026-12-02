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

## Links

- ACID and Transactions
- Delivery Semantics
