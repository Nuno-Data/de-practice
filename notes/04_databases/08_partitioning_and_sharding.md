# Partitioning and Sharding

## Summary

**Partitioning** divides data into smaller parts. **Sharding** distributes partitions across independent database nodes. Good keys reduce work and balance load.

## Key Concepts

| Strategy | Good for | Risk |
|---|---|---|
| Range | Dates and ordered access | Hot newest partition |
| List | Known categories | Uneven categories |
| Hash | Even distribution | Range scans span partitions |
| Composite | Combined needs | More complexity |

- **Partition pruning** skips irrelevant parts
- A **hot partition** receives too much work
- **Consistent hashing** limits key movement when nodes change
- Too many small partitions also create overhead

## Deep Dive

**Two words, two purposes**

Partitioning divides a table into parts inside one database. Sharding divides data over several databases, each of which can fail, grow and be queried alone. Partitioning helps management and pruning. Sharding adds capacity, and with it the loss of simple joins, transactions and unique constraints. Do the first long before the second.

**Why partitions help**

A query for one day reads one part of 365. Removing a year is dropping partitions in milliseconds, instead of deleting millions of rows. A load can replace one partition atomically. Maintenance works on smaller pieces. These are management benefits, and they are often more valuable than speed.

**Pruning has conditions**

The filter must refer to the partition column directly. A function around it, a type conversion, or a join to a list that is known only at run time may prevent pruning. Look at the plan: how many partitions were read? A table partitioned by order date but always filtered by load date gives nothing.

**Choosing the granularity**

10 TB over 10 years by day gives 3,650 partitions of about 2.7 GB: good. By hour gives 87,600 of 114 MB: borderline. By customer with 2 million customers gives 2 million of 5 MB: a disaster of small files and metadata. Aim for parts that are large enough to be efficient, commonly 1 GB or more in lakes and warehouses. For high-cardinality columns use clustering or bucketing.

**Range, list, hash**

Range suits time and retention, with hot recent parts. List suits regions or tenants. Hash spreads evenly and cannot prune ranges. They combine: range by month, then hash by customer.

**Choosing a shard key**

Four tests. Does it spread data evenly? Does it spread traffic evenly, also next year? Do most queries contain it? Do things that must change together share it? Tenant ID is frequently good, until one tenant is half of the business. A creation date is bad: all new writes hit the last shard. A random ID spreads well and makes customer queries ask all shards.

**What you lose with sharding**

| Before | After |
|---|---|
| One join | Colocated data, or application join |
| One transaction | Saga, outbox or distributed commit |
| Unique constraint | Only within a shard |
| One backup | Many, with a common point in time |
| ORDER BY LIMIT 10 | Ask all shards, merge |

A query to all shards is as slow as the slowest. With 100 shards, each slow 1 percent of the time, about 63 percent of such queries meet at least one slow shard.

**Moving data: resharding**

With hash modulo N, going from 4 to 5 shards moves about 80 percent of the keys. Consistent hashing moves about 20 percent. Another good method is many logical shards, for example 1,024, assigned to physical machines, and moving whole logical shards. Plan this before the first line of code, because changing the key of a live system can take months.

**Online migration**

1. Write to old and new
1. Copy history in the background, repeatable and recorded
1. Compare counts, sums and samples
1. Move reads gradually, with a way back
1. Stop writing to the old, keep it for a time

Double writing can fail on one side. Use change data capture or reconciliation to correct it.

**Hot shards**

Detect by traffic per shard, not only size. Treat by splitting, giving a large tenant its own shard, adding a suffix to a hot key, or caching. Auto-splitting helps for ranges but not for one single hot key.

**Spark and lakes**

Partition columns appear as folders. Avoid double partitioning by two columns of medium cardinality: 365 days by 200 countries makes 73,000 folders per year. Hidden partitioning in Iceberg and liquid clustering in Delta reduce the need for users to know the layout.

**How many keys move?**

```python
from zlib import crc32

keys = [crc32(f"k{i}".encode()) for i in range(100_000)]
moved = sum(k % 4 != k % 5 for k in keys) / len(keys)
print(round(moved, 2), round(1 - 0.99 ** 100, 2))
```

**Output:** 0.8 0.63. Four of five keys move, and 63 percent of requests to all 100 shards meet a slow one.

## AWS and GCP

| Service | Physical layout |
|---|---|
| AWS Redshift | Distribution and sort keys |
| AWS DynamoDB | Partition key |
| AWS Athena | Partitioned files |
| GCP BigQuery | Partitioning and clustering |
| GCP Bigtable | Ordered row keys split into tablets |
| GCP Spanner | Key ranges split across servers |

## Examples

**Python: detect skew**

```python
from collections import Counter

keys = ["big"] * 8 + ["small-1", "small-2"]
counts = Counter(keys)
print(counts.most_common(1), max(counts.values()) / len(keys))
```

**Output:** [('big', 8)] 0.8

**Python: spread a hot key with a stable salt**

```python
import zlib

def salted_key(key, event_id, buckets=4):
    return f"{key}#{zlib.crc32(event_id.encode()) % buckets}"

keys = {salted_key("big", f"event-{i}") for i in range(100)}
print(len(keys))
```

**Output:** 4. Reads must combine the buckets.

**Python: modulo sharding moves many keys**

```python
moved = sum(key % 4 != key % 5 for key in range(1000))
print(moved)
```

**Output:** 800

**PostgreSQL: range partitions**

```text
CREATE TABLE events (
    event_id bigint,
    event_date date NOT NULL
) PARTITION BY RANGE (event_date);

CREATE TABLE events_2026_01 PARTITION OF events
FOR VALUES FROM ('2026-01-01') TO ('2026-02-01');
```

**BigQuery: partition and cluster**

```text
CREATE TABLE analytics.events (
    event_id INT64,
    event_date DATE,
    customer_id INT64
)
PARTITION BY event_date
CLUSTER BY customer_id;
```

**Redshift: distribute and sort**

```text
CREATE TABLE events (
    event_id BIGINT,
    event_date DATE,
    customer_id BIGINT
)
DISTKEY (customer_id)
SORTKEY (event_date);
```

## Common Pitfalls

- Partitioning on a near-unique column without a suitable platform strategy
- Filtering with an expression that prevents pruning
- Choosing only by cardinality and ignoring skew
- Sharding before simpler scaling options are exhausted

## Interview Questions

**1. Partitioning or sharding?**

Partitioning divides data. Sharding places partitions on independent nodes.

**2. What makes a good shard key?**

Even load, common query use, stable values and manageable cross-shard work.

**3. How do you handle a hot key?**

Split or salt it, cache reads, isolate it, or redesign the access pattern.

## Interview Answers in Depth

**Partitioning versus sharding?**

**Strong answer:** Partitioning splits a table inside one system for pruning, retention and maintenance. Sharding distributes over independent systems for capacity. Sharding costs joins, transactions, global uniqueness and operations, so I first scale up, optimize, archive and use replicas.

**How do you choose a partition column for a 10 TB event table?**

**Strong answer:** From queries, retention and load pattern. Usually event date by day, since queries filter by time and retention drops old days, about 3 to 10 GB each. Then cluster by customer or event type. I check late data, the pruning in real plans and the number of files.

**Follow-up: event date or load date?** Event date for analysis, with a load date column for audit and incremental reads. Late events write to old partitions, so pipelines must handle that.

**Trap:** partitioning by a high-cardinality ID.

**One shard has ten times the traffic of the others. What do you do?**

**Strong answer:** I check if it is one key, one tenant or a range. For many keys I split or move logical shards. For one tenant, isolate it. For one key, cache, add a suffix or redesign. Then I add per-shard alerts and reconsider the key.

## Links

- Shuffles and Data Skew
- Partitioning and Clustering
