# Sensors and Event-Driven Triggers

## Summary

Sensors wait for a condition. Events and assets can start work when data changes. Prefer an approach that **does not hold workers while idle**.

## Key Concepts

| Approach | Behavior |
|---|---|
| Poke sensor | Holds a worker while checking |
| Reschedule sensor | Releases a worker between checks |
| Deferrable sensor | Uses the triggerer while waiting |
| Asset schedule | Runs after asset updates |
| External event | Starts through an event or API |

- Set timeouts and check intervals
- Events can be duplicated, late or lost, so reconcile
- Airflow 3 uses assets in place of the earlier dataset terminology

## Deep Dive

**Two ways to know that something happened**

Ask repeatedly, or be told. Polling is simple, independent of the producer, and self-correcting: if one check fails, the next finds it. Events are fast and efficient, and can be lost, repeated or arrive early. Strong designs use events for speed and a periodic check for safety.

**What exactly are you waiting for?**

"The file exists" is usually the wrong condition. It may be half-written, yesterday's, or one of ten. Better: a manifest or success marker written last, with expected count and checksum, for this interval. Waiting for a table? Check that the partition is complete and quality passed, not only that it exists.

**The cost of poke mode**

A sensor in poke mode occupies a worker slot all the time. With 32 slots and 32 sensors waiting, nothing else can run, including the task that would produce what they wait for. That is a sensor deadlock, a famous failure. Use reschedule or deferrable mode, and a separate pool for sensors.

**Timeout as a business decision**

How long is it useful to wait? If the report must be ready at 8:00 and needs an hour, waiting beyond 7:00 has no sense. Then decide: fail and alert, skip, or continue with the previous data and a visible label. The default timeout of seven days is never right. soft_fail turns a timeout into a skip, which may hide a problem, so use it knowingly.

**Check interval**

Every 10 seconds over six hours is 2,160 checks. For a file that arrives once a day, every 5 minutes is enough: 72. Consider the load on the API and the cost of list operations. Exponential intervals help.

**External task dependencies**

A sensor on another DAG's task must match its date. If that one runs hourly and yours daily, or is triggered manually with another logical date, it waits for ever. Data-aware scheduling avoids matching dates by depending on updates of a named asset.

**Assets**

A task declares that it updates an asset, and another DAG is scheduled on it. The producer need not know consumers. Remember: the event says that the task succeeded, not that the data is good, so emit it after checks. With several assets, the meaning is that each was updated at least once since the last run, not that all belong to the same day. If you need the same partition, check it, or use a partition-aware feature of your version.

**Events from outside**

Object storage notifications, queues and webhooks can start runs. Validate and authenticate the caller, put the event in a durable queue first, deduplicate by event ID or object version, and limit how many runs can start. 10,000 files should not start 10,000 DAG runs: collect them in batches.

**Idempotent start**

Give the run a deterministic ID made from the event, for example file name and version. Then a repeated event cannot create a second run.

**Reconciliation**

Once or more per day compare what should have been processed with what was. List the files, look at the ledger, and process the difference. This turns lost events from an incident into a delay.

| Need | Good choice |
|---|---|
| Wait for an external file | Deferrable sensor, marker file |
| After another team's data | Asset or published signal |
| React within seconds | Queue and service, not a DAG |
| Many small files | Queue, then micro-batch |

Orchestrators are not low-latency event processors. If the reaction must happen in seconds, use a function or a stream processor.

**Duplicate events, incomplete files and a lost event**

```python
ledger, runs = set(), []

def on_event(name, version, complete):
    run_id = f"{name}@{version}"
    if not complete or run_id in ledger:
        return "ignored"
    ledger.add(run_id)
    runs.append(run_id)
    return "started"

events = [("a.csv", 1, True), ("a.csv", 1, True), ("b.csv", 1, False)]
print([on_event(*e) for e in events])
storage = {"a.csv@1": True, "b.csv@1": True, "c.csv@1": True}
for key in sorted(k for k, done in storage.items() if done and k not in ledger):
    on_event(*key.split("@"), True)
print(runs)
```

**Output:** ['started', 'ignored', 'ignored'], then ['a.csv@1', 'b.csv@1', 'c.csv@1']. The periodic check found b, completed later, and c, whose event was lost.

## AWS and GCP

| Event | AWS | GCP |
|---|---|---|
| Object created | S3 Event Notifications, EventBridge | Cloud Storage notifications, Eventarc |
| Queue message | SQS | Pub/Sub |
| Managed Airflow API | MWAA | Managed Service for Apache Airflow |

## Examples

**Python: poll with a timeout**

```python
def wait_for(check, times, timeout):
    for elapsed in times:
        if elapsed > timeout:
            return "timeout"
        if check(elapsed):
            return "ready"
    return "timeout"

print(wait_for(lambda t: t >= 20, [0, 10, 20, 30], timeout=25))
print(wait_for(lambda t: t >= 40, [0, 10, 20, 30], timeout=25))
```

**Output:** ready, then timeout

**Python: ignore a duplicate event**

```python
seen, started = set(), []
for event in [{"id": "e1"}, {"id": "e1"}, {"id": "e2"}]:
    if event["id"] not in seen:
        seen.add(event["id"])
        started.append(event["id"])
print(started)
```

**Output:** ['e1', 'e2']. Use durable state in production.

**SQL: wait for every required dataset**

```sql
CREATE TABLE required_data (dataset TEXT PRIMARY KEY);
CREATE TABLE ready_data (dataset TEXT PRIMARY KEY);
INSERT INTO required_data VALUES ('orders'), ('customers');
INSERT INTO ready_data VALUES ('orders');
SELECT r.dataset FROM required_data AS r LEFT JOIN ready_data AS d ON d.dataset = r.dataset WHERE d.dataset IS NULL;
```

**Result:** customers is missing.

**Airflow asset schedule**

```text
from airflow.sdk import Asset, dag, task
from pendulum import datetime

orders = Asset("s3://my-bucket/clean/orders")

@dag(start_date=datetime(2026, 1, 1, tz="UTC"), schedule="@daily", catchup=False)
def produce_orders():
    @task(outlets=[orders])
    def write_orders():
        print("write data")

    write_orders()

@dag(start_date=datetime(2026, 1, 1, tz="UTC"), schedule=[orders], catchup=False)
def consume_orders():
    @task
    def read_orders():
        print("read data")

    read_orders()

produce_orders()
consume_orders()
```

An asset update records orchestration state. It does not inspect the file by itself.

**Reschedule sensor**

```text
from airflow.sdk import PokeReturnValue, task

def manifest_exists():
    return False

@task.sensor(poke_interval=60, timeout=3600, mode="reschedule")
def wait_for_manifest():
    return PokeReturnValue(is_done=manifest_exists())
```

## Common Pitfalls

- Waiting forever
- Holding many workers in poke mode
- Triggering before a file is complete
- Assuming one event means exactly one run

## Interview Questions

**1. Poke, reschedule or deferrable?**

Poke holds a worker, reschedule releases it between checks, and deferrable waits through the triggerer.

**2. How do you make event triggers reliable?**

Use stable IDs, idempotency, timeouts and reconciliation.

**3. Does an asset event prove data quality?**

No. Add explicit checks.

## Interview Answers in Depth

**Poke, reschedule or deferrable?**

**Strong answer:** Poke keeps a worker, only for very short waits. Reschedule frees it between checks. Deferrable waits in the triggerer and scales best. I set an interval, a timeout from the business deadline, and what to do when it expires.

**Follow-up: what is a sensor deadlock?** Sensors occupy all slots, and the tasks they wait for cannot start.

**How do you start a pipeline when a file arrives?**

**Strong answer:** Storage notification to a queue, deduplicate by name and version, verify completeness and checksum, start a run with a deterministic ID, and reconcile with a listing. I limit concurrency and batch many files.

**Trap:** assuming exactly one event per file.

**Two upstream datasets must be ready for the same day. How do you ensure it?**

**Strong answer:** I check the partition or the completeness signal for that day in both, not only that both were updated. I publish an explicit readiness record with the date after quality checks, and wait for both records.

## Links

- File and Object Storage Ingestion
- Streaming Fundamentals
