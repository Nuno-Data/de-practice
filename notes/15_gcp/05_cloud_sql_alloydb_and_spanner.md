# Cloud SQL, AlloyDB and Spanner

## Summary

Choose Cloud SQL for common managed relational workloads, AlloyDB for demanding PostgreSQL-compatible workloads, and Spanner when **scale and distributed transactional needs** justify its model.

## Key Concepts

| Service | Starting fit |
|---|---|
| Cloud SQL | MySQL, PostgreSQL or SQL Server |
| AlloyDB | Higher-performance PostgreSQL-compatible use |
| Spanner | Distributed relational scale and consistency |

- Connection limits still matter in managed databases
- Spanner key design can create or avoid hot spots
- Test migration compatibility rather than relying on a label

## Deep Dive

**Ask which limit you would reach**

Cloud SQL is one primary machine with a standby and read replicas. Writes are limited by one machine. AlloyDB separates compute and storage, is compatible with PostgreSQL, adds a columnar engine and scales reads, still one primary for writes. Spanner spreads data and writes over many nodes with strong consistency. Most applications never reach the limit of the first. The wrong answer is choosing Spanner because it scales.

**High availability is not disaster recovery**

Cloud SQL HA keeps a standby in another zone with synchronous storage replication and fails over, typically within a minute or so, and connections break. A regional failure needs a cross-region replica and a promotion that you practised. A DROP TABLE is replicated to the standby and replicas at once. Only point-in-time recovery helps. These three failures with three remedies make a complete answer.

**Read replicas**

Asynchronous, so a user may not see their own write. Good for reports and extraction. Monitor lag. A long analytic query on a replica can be cancelled or delay replay, according to settings.

**Connections**

PostgreSQL has a process per connection. 200 Cloud Run instances with 10 connections each open 2,000, and the database dies. Use a pooler, limit instances, small pools. Formula: connections = instances x pool size, plus migrations and administrators, below 80 percent of the maximum.

**CDC for analytics**

Datastream reads the log (logical replication, binary log) into BigQuery or Cloud Storage. For PostgreSQL a replication slot retains the log while the consumer is stopped: the disk fills and the production database stops. Alert on slot lag and set a limit. Very good detail for interviews. Federated queries from BigQuery to Cloud SQL are convenient for small lookups and load production for large ones.

**Spanner keys**

Data is split by primary key ranges. An increasing key sends all inserts to the last split. Use UUID v4, bit-reversed sequences or a hash prefix. Interleaved tables keep children next to parents and make joins local. Secondary indexes are distributed tables too and may have the same hot spot: an index on created_at is a trap.

**TrueTime in two sentences**

Spanner uses clocks with a known uncertainty interval. A transaction waits until this uncertainty passes before it becomes visible, so timestamps follow real order, giving external consistency globally. Each write needs a majority of replicas, hence latency depends on replica distance.

**Cost view**

Cloud SQL: machine, storage, HA doubles. Spanner: processing units, small start possible, storage, with a minimum. 100 GB of ordinary data is cheaper in Cloud SQL. Compare with three years of growth and operations (sharding by hand has a cost in people).

**Maintenance**

Maintenance windows, extensions, version upgrades with downtime or low downtime options. Set the window, test on a clone.

**Connection budget**

```python
def safe(instances, pool, reserved, maximum):
    used = instances * pool + reserved
    return used, used <= 0.8 * maximum, int((0.8 * maximum - reserved) // instances)

print(safe(200, 10, 20, 500), safe(40, 5, 20, 500))
```

**Output:** (2020, False, 1) (220, True, 9). Used connections, whether safe, and the pool size that would fit.

**Where do inserts go?**

```python
import hashlib
from collections import Counter

def split(key_hash, parts=4):
    return key_hash % parts

increasing = Counter(min(i // 2500, 3) for i in range(9000, 10000))
hashed = Counter(split(int(hashlib.md5(str(i).encode()).hexdigest(), 16)) for i in range(9000, 10000))
print(dict(increasing), max(hashed.values()) < 300)
```

**Output:** {3: 1000} True. Increasing keys all reach the last range. Hashed keys are spread over all four.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Managed relational | RDS | Cloud SQL |
| High-performance PostgreSQL | Aurora PostgreSQL | AlloyDB |
| Distributed SQL | Aurora DSQL | Spanner |

## Examples

**SQL: transaction rule in DuckDB**

```sql
CREATE TABLE inventory (product_id INTEGER, stock INTEGER CHECK (stock >= 0));
INSERT INTO inventory VALUES (1, 10);
BEGIN;
UPDATE inventory SET stock = stock - 3 WHERE product_id = 1 AND stock >= 3;
COMMIT;
SELECT stock FROM inventory;
```

**Result:** 7

**Python: size a connection pool**

```python
database_limit, reserved, instances = 200, 40, 8
print((database_limit - reserved) // instances)
```

**Output:** 20 connections per application instance

**Python: avoid an increasing hot key**

```python
import zlib

keys = [f"order-{number}" for number in range(1000)]
buckets = {zlib.crc32(key.encode()) % 8 for key in keys}
print(len(buckets))
```

**Output:** 8

**Python: choose a starting database**

```python
def choose(postgres, distributed):
    return "Spanner" if distributed else "AlloyDB or Cloud SQL" if postgres else "Cloud SQL"

print(choose(True, False), "|", choose(True, True))
```

**Output:** AlloyDB or Cloud SQL | Spanner, as a starting discussion

## Common Pitfalls

- Choosing Spanner before its access needs are known
- Opening a connection per request
- Assuming compatibility means identical behavior

## Interview Questions

**1. Cloud SQL or AlloyDB?**

Cloud SQL covers common managed engines. AlloyDB targets stronger PostgreSQL performance and features.

**2. When use Spanner?**

When distributed scale, availability and transactions justify it.

**3. How do you protect a database from many workers?**

Use pools, limits, short transactions and queues.

## Interview Answers in Depth

**Cloud SQL, AlloyDB or Spanner?**

**Strong answer:** Cloud SQL by default. AlloyDB for demanding PostgreSQL workloads with many reads or mixed analytics. Spanner when write scale, global distribution or availability goes beyond one primary and the team accepts its design rules. I estimate transactions, size, growth, regions and cost.

**Trap:** recommending the most scalable without numbers.

**How do you feed BigQuery from a production PostgreSQL?**

**Strong answer:** Datastream or Debezium from the log, initial snapshot, merge by key and sequence, schema handling, reconciliation, alerts on lag and replication slot. Replica or federation only for small needs.

**Follow-up: what can break production?** A slot that nobody reads, or heavy snapshots.

**Somebody deleted a table. HA is enabled. What now?**

**Strong answer:** HA does not help. I restore to a point in time on a new instance, take the table, check rows since then, and copy it back.

## Links

- Choosing a Database
- Isolation Levels and Locking
