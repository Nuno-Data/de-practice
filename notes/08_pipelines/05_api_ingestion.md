# API Ingestion

## Summary

API ingestion turns remote, limited and changing responses into durable data. Save **responses and progress safely**, then transform separately.

## Key Concepts

| Concern | Design |
|---|---|
| Pagination | Follow a cursor or stable key |
| Rate limit | Control requests and respect guidance |
| Failure | Timeout and limited retry |
| Progress | Checkpoint after durable loading |
| Replay | Keep raw responses where allowed |
| Schema | Validate and quarantine unexpected data |

- Overlap time windows to catch late changes, then deduplicate
- A deleted record may need a separate endpoint or tombstone

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Schedule | EventBridge Scheduler | Cloud Scheduler |
| Run | Lambda, ECS | Cloud Run |
| Buffer | SQS | Pub/Sub, Cloud Tasks |
| Raw storage | S3 | Cloud Storage |
| Secrets | Secrets Manager | Secret Manager |

## Examples

**Python: resume pages safely**

```python
import sqlite3

pages = {"": ([(1, "Porto"), (2, "Lisbon")], "p2"), "p2": ([(2, "Faro"), (3, "Braga")], None)}
db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE customers (id INTEGER PRIMARY KEY, city TEXT)")
db.execute("CREATE TABLE state (name TEXT PRIMARY KEY, cursor TEXT)")

cursor = ""
while cursor is not None:
    rows, next_cursor = pages[cursor]
    with db:
        db.executemany(
            "INSERT INTO customers VALUES (?, ?) ON CONFLICT (id) DO UPDATE SET city = excluded.city", rows
        )
        db.execute(
            "INSERT INTO state VALUES ('customers', ?) ON CONFLICT (name) DO UPDATE SET cursor = excluded.cursor",
            (next_cursor,),
        )
    cursor = next_cursor

print(db.execute("SELECT id, city FROM customers ORDER BY id").fetchall())
db.close()
```

**Output:** [(1, 'Porto'), (2, 'Faro'), (3, 'Braga')]. Data and cursor are committed together.

**Python: a simple rate limiter**

```python
class Limiter:
    def __init__(self, interval):
        self.interval, self.next_time = interval, 0.0

    def wait(self, now):
        delay = max(0.0, self.next_time - now)
        self.next_time = now + delay + self.interval
        return delay

limiter = Limiter(0.5)
print([limiter.wait(now) for now in [0.0, 0.1, 0.2]])
```

**Output:** [0.0, 0.4, 0.8]

**Python: choose a retry delay**

```python
def retry_delay(status, attempt, retry_after=None):
    if status == 429 and retry_after is not None:
        return retry_after
    if status == 429 or 500 <= status < 600:
        return min(60, 2 ** attempt)
    return None

print(retry_delay(429, 1, 7), retry_delay(503, 3), retry_delay(400, 1))
```

**Output:** 7 8 None. Add random jitter in real use.

**Python: overlap and deduplicate**

```python
received = [{"id": 1, "version": 1}, {"id": 1, "version": 2}, {"id": 2, "version": 1}]
latest = {}
for row in received:
    if row["id"] not in latest or row["version"] > latest[row["id"]]["version"]:
        latest[row["id"]] = row
print(sorted((row["id"], row["version"]) for row in latest.values()))
```

**Output:** [(1, 2), (2, 1)]

## Common Pitfalls

- Advancing a cursor before loading its page
- Retrying invalid requests
- Assuming every response contains all records
- Storing tokens in code or logs

## Interview Questions

**1. How do you make API ingestion restartable?**

Commit data and progress together, and make writes idempotent.

**2. How do you handle late API updates?**

Use an overlapping window, stable IDs and version-based upserts.

**3. Why keep raw responses?**

For replay, audit and new transformations, when privacy rules allow it.

## Links

- Working with APIs
- Idempotency and Reprocessing
