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

## Links

- Shuffles and Data Skew
- Partitioning and Clustering
