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

## Deep Dive

**An API is a conversation with limits**

With a database you can ask anything. With an API, you get the questions someone designed, at the speed they allow, in pages they define, and it can change. Good API ingestion is patient, polite and suspicious: it respects limits, expects failure, and does not assume that a response is complete because it arrived.

**Pagination, and how it loses data**

With offset pagination, if a new record is inserted at the beginning while you read page 3, everything shifts: you see one record twice and, if one is deleted, you skip another. Cursor pagination points to a position and is safer. If only offset exists, sort by a stable immutable key, read with overlap, and deduplicate. Never assume that a page shorter than the limit is the last one unless the documentation says so.

**Incremental reading**

A filter such as updated_since is ideal if it is reliable. Check whether it is inclusive, its precision and time zone, whether child objects change the parent's timestamp, and whether deletions appear. A surprising number of APIs never report deletes. Then you need a separate endpoint, webhooks, or a periodic complete list of IDs to compare.

**Rate limits: plan the arithmetic**

500,000 customers with one detail call each, at 10 requests per second, takes nearly 14 hours. Knowing this before writing code changes the design: use bulk endpoints, ask only for changed records, request a higher limit, or accept a slower refresh. Limits can be per second, per day, per token or per endpoint, and shared with other teams.

Control concurrency globally. Twenty parallel workers that each respect 10 per second make 200 per second. A central limiter or a fixed small pool is needed.

**Retries with judgment**

Retry timeouts, 429 and most 5xx errors, with exponential backoff and jitter, up to a limit, and obey Retry-After. Do not retry 400 or 404 blindly. A 401 means refresh the token once. A timeout is ambiguous: for reads, retry. For writes, the action may have happened, so use an idempotency key or check first.

**Save raw, then parse**

Store each response with its request parameters, time and run ID. If the parser fails on record 48,000, you do not want to repeat 13 hours of calls. Raw storage also lets you add a field later. Remove secrets from stored headers and URLs, and respect personal data rules.

**Checkpoint by page, commit with data**

After each page or batch, write the data and the cursor together. If that is not possible, write the data first. On restart, the last page may be read again, so upsert by ID. A cursor may expire: know its lifetime, and have a way to continue by time.

**Schema surprises**

JSON fields can appear, disappear, be null, or change from an object to a list when there are two. Validate at the boundary with a model, keep unknown fields in the raw data, and alert when the rate of unknown or missing fields changes. Numbers may arrive as text. Identifiers beyond 53 bits lose precision in some JSON tools, so keep them as strings.

**Authentication**

Tokens belong in a secret manager, with minimal scopes and rotation. Refresh before expiry, and serialize refreshes when several workers share one token, or they will invalidate each other. Never log the authorization header.

**Webhooks**

They push changes to you quickly, but can be lost, duplicated or reordered, and can be forged if not verified. Verify the signature, store immediately, answer fast, process later, and reconcile with a periodic pull.

**How long will it take?**

```python
def hours(records, per_page, requests_per_second):
    return round(-(-records // per_page) / requests_per_second / 3600, 2)

print(hours(500_000, 1, 10), hours(500_000, 100, 10))
```

**Output:** 13.89 hours with one call per record, and 0.14 hours with pages of 100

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

## Interview Answers in Depth

**Design ingestion from a rate-limited API with 2 million records.**

**Strong answer:** I calculate first: at 100 per page that is 20,000 requests, so at 5 per second about 67 minutes. I do one full load with checkpoints per page, then incremental with updated_since and an overlap. One global limiter, retries with backoff, raw responses stored, upsert by ID, cursor saved with the data. For deletes I compare IDs weekly if the API does not report them. I monitor freshness, request errors and record counts.

**Follow-up: the limit is shared with another team.** I agree a budget, use a separate token if possible, and schedule off peak.

**Trap:** starting with asynchronous parallel calls before checking the limit.

**The API returned 200 but data is missing. How would you notice?**

**Strong answer:** I compare with totals the API reports, with the previous day's volume, and with a sample from the user interface. I check that pagination reached the end, that no page was skipped, and that parsing did not drop records. I balance records received, loaded and rejected.

**How do you handle a POST that times out?**

**Strong answer:** The outcome is unknown. I use an idempotency key if supported and repeat safely, or query whether the object exists before retrying. I record the attempt before sending it, so that a crash does not hide it.

## Links

- Working with APIs
- Idempotency and Reprocessing
