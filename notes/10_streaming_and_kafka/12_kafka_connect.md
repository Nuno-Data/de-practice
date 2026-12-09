# Kafka Connect

## Summary

Kafka Connect moves data through configurable **source and sink connectors**. It manages workers, tasks, offsets and common operational concerns.

## Key Concepts

| Component | Purpose |
|---|---|
| Source connector | External system to Kafka |
| Sink connector | Kafka to external system |
| Worker | Runs connector tasks |
| Task | Unit of parallel work |
| Converter | Serializes keys and values |
| SMT | Small record transformation |
| Dead-letter topic | Stores eligible failed sink records |

- A connector has its own delivery guarantees
- Configuration, offsets and status need protected internal topics in distributed mode

## Deep Dive

**Why not write your own consumer?**

Moving data from Kafka to S3 looks like 50 lines. Then come offsets, retries, batching, file rolling, schema changes, dead letters, scaling, metrics, restart and upgrades. Connect is a framework that has solved these once. Write code for business logic, use Connect for standard movement.

**Structure**

Workers form a cluster. A connector is a configuration that creates tasks. Tasks do the work and are distributed over workers. If a worker dies, its tasks move. Configuration, source offsets and status live in compacted Kafka topics, so workers have no local state. For a sink, tasks are limited by partitions. For a JDBC source, by tables. For log-based CDC normally one task reads one log.

**Converters are the main source of confusion**

A converter translates between bytes and Connect's internal form. Key and value have separate ones. If the topic contains Avro with registry IDs and you configure the JSON converter, you get errors about invalid JSON or the magic byte. Match the converter to what is really in the topic, not to what you want in the target.

**Transformations**

Single message transforms rename fields, mask values, add metadata, route topics. They work on one record. If you need a join, aggregation or external lookup, use a stream processor. A chain of eight transforms is hard to test and belongs elsewhere.

**Delivery guarantees**

Source connectors are at least once in general, and exactly once only where the connector and cluster support it. Sinks depend on the target: an S3 sink with deterministic file names from offsets can overwrite the same file and have an exactly-once effect. A JDBC sink with upsert by key is idempotent. With insert mode it duplicates. Look for this in the documentation of each connector.

**Errors**

errors.tolerance none stops the task at the first bad record: safe and fragile. all continues. With a dead-letter topic and context headers you can see why. Tolerating all without a dead letter loses data silently. Note that the dead-letter feature is for sinks, and for conversion and transformation errors: an error from the target database may still fail the task.

**A failed task does not restart by itself**

The connector can be RUNNING while a task is FAILED. Nothing moves and the connector looks healthy. Monitor the state of tasks and lag, and restart automatically with limits. This is the most frequent operational surprise.

**File sizes in sinks**

A sink rolls files by count, time or size, per partition. 50 partitions with a file each minute give 72,000 files per day. Increase the interval, reduce partitions, or compact afterwards. A sink that writes directly to Iceberg or Delta can help with commits, and still needs maintenance.

**Schema changes**

A sink may add columns automatically. Convenient, and a producer can then change your warehouse. Decide: evolve automatically in raw, control in curated.

**JDBC source limits**

It polls with a query by incrementing ID or timestamp. It misses deletes and rows that commit late, and intermediate states. For serious replication use log-based CDC.

**Operations**

Separate clusters for critical and experimental connectors, as a bad plugin can take a worker down. Pin plugin versions. Keep secrets in a provider, not in configurations that anyone with API access can read. Version configurations in Git and deploy by pipeline. Limit memory, test with production volume.

**Managed options**

MSK Connect, Confluent Cloud and Google's managed Kafka offerings run workers for you. Firehose or Pub/Sub subscriptions to BigQuery may replace it completely for simple delivery.

**How many files?**

```python
def files_per_day(partitions, flush_minutes):
    return partitions * 24 * 60 // flush_minutes

print(files_per_day(50, 1), files_per_day(50, 15), files_per_day(12, 15))
```

**Output:** 72000 4800 1152

**Deterministic file names make a repeat harmless**

```python
storage = {}

def flush(topic, partition, start, rows):
    storage[f"{topic}/{partition}/{start:010d}.json"] = rows

flush("orders", 0, 100, ["a", "b"])
flush("orders", 0, 100, ["a", "b"])
flush("orders", 0, 102, ["c"])
print(len(storage), sum(len(r) for r in storage.values()))
```

**Output:** 2 3. The repeated flush after a crash replaced the same file.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Managed Connect | MSK Connect | Kafka Connect in Managed Service for Apache Kafka |
| Database CDC | Debezium on MSK Connect | Debezium in a supported environment |
| Warehouse sink | Redshift or S3 connector | BigQuery connector |

## Examples

**Python: source connector idea**

```python
rows = [{"id": 1, "city": "Porto"}, {"id": 2, "city": "Lisbon"}]
position, topic = 0, []
for row in rows:
    if row["id"] > position:
        topic.append((str(row["id"]), row))
        position = row["id"]
print(len(topic), position)
```

**Output:** 2 2. Production must store progress durably and handle changes.

**Python: sink retry and upsert**

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE customers (id INTEGER PRIMARY KEY, city TEXT)")
for batch in [[(1, "Porto"), (2, "Lisbon")], [(1, "Porto"), (2, "Lisbon")]]:
    with db:
        db.executemany("INSERT INTO customers VALUES (?, ?) ON CONFLICT (id) DO UPDATE SET city = excluded.city", batch)
print(db.execute("SELECT COUNT(*) FROM customers").fetchone()[0])
db.close()
```

**Output:** 2

**Python: a small record transformation**

```python
record = {"id": 1, "email": "ana@example.com", "city": "Porto"}
clean = {key: value for key, value in record.items() if key != "email"}
print({**clean, "source": "crm"})
```

**Output:** {'id': 1, 'city': 'Porto', 'source': 'crm'}

**Python: route bad records**

```python
good, dead = [], []
for record in [{"id": 1}, {"name": "missing id"}]:
    (good if isinstance(record.get("id"), int) else dead).append(record)
print(len(good), len(dead))
```

**Output:** 1 1

**Debezium PostgreSQL configuration (shortened)**

```text
{
  "name": "orders-source",
  "config": {
    "connector.class": "io.debezium.connector.postgresql.PostgresConnector",
    "database.hostname": "database",
    "database.user": "${secrets:orders/user}",
    "database.password": "${secrets:orders/password}",
    "database.dbname": "shop",
    "topic.prefix": "shop",
    "table.include.list": "public.orders",
    "plugin.name": "pgoutput"
  }
}
```

The secret syntax depends on the configured provider. Do not put credentials in the file.

## Common Pitfalls

- Storing passwords in connector configuration
- Adding tasks beyond useful source or sink parallelism
- Ignoring failed tasks
- Performing complex business logic in SMTs

## Interview Questions

**1. Source or sink connector?**

A source writes into Kafka. A sink writes from Kafka.

**2. What is an SMT?**

A lightweight transformation applied to records by Connect.

**3. How do you make a sink reliable?**

Use idempotent writes, suitable commits, retries, quarantine and reconciliation.

## Interview Answers in Depth

**When do you use Kafka Connect and when your own consumer?**

**Strong answer:** Connect for standard movement with a mature connector and little transformation. My own consumer or a stream processor for business logic, unusual targets or special consistency. I check the guarantee, error handling, throughput and license of the connector.

**A sink connector shows RUNNING, but data does not arrive. What do you check?**

**Strong answer:** Task status, the trace of the failed task, lag, converter settings, dead-letter topic, target permissions, flush conditions and whether records are filtered. Then I restart the task after fixing the cause, and add monitoring for tasks.

**Trap:** looking only at connector status.

**How do you load from Kafka to S3 with exactly-once effect?**

**Strong answer:** Deterministic partitioning and file names from topic, partition and start offset, offsets committed after upload, so a repeat overwrites. Time-based partitioning must use the record time, not the wall clock, to remain deterministic.

**Follow-up: what about late records?** They go to the folder of their event time in a new file.

## Links

- CDC Pipelines
- Change Data Capture
