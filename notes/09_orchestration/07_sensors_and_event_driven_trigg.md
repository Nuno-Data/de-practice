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

## Links

- File and Object Storage Ingestion
- Streaming Fundamentals
