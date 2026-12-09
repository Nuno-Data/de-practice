# Bigtable and Firestore

## Summary

Bigtable serves high-volume data by **row key**. Firestore serves application documents. Both require access-pattern design.

## Key Concepts

| Feature | Bigtable | Firestore |
|---|---|---|
| Model | Wide column | Document |
| Main lookup | Row key or key range | Document path and indexed query |
| Strong fit | Time series and high throughput | Application data |
| Design risk | Hot row ranges | Hot documents and unsuitable queries |

- Bigtable rows are ordered by key
- Firestore indexes and transactions affect cost and behavior

## Deep Dive

**Bigtable in one idea**

A huge sorted map: row key to columns. Only two fast operations: read one key, read a range of keys. No joins, no secondary indexes in the classic sense, transactions on one row. So the row key is the design. If you cannot express a query as key or prefix, it is a scan, or another table with another key.

**Designing a key**

List queries first. "Latest 100 readings of a device": key device#reversed_timestamp, since newest sorts first and one prefix scan answers. "All devices at 10:00": not possible with that key without scanning. Make a second table with minute#device, and beware the hot range because all writes of the present minute are together. Salt with a small number of prefixes and read all of them in parallel. Trade: writes are spread, reads are multiplied by the number of salts.

**Hot spots**

Tablets are ranges of keys, moved between nodes. Sequential timestamps at the beginning of a key make a single tablet take all writes. A domain name is reversed (com.example.www) to group. The Key Visualizer shows heat by key and time: a diagonal line means sequential writes.

**Numbers**

An SSD node offers on the order of 10 to 17 thousand simple point reads or writes per second, at few milliseconds, so sizing is peak divided by this plus margin for failover. Replication between clusters is eventually consistent, and app profiles decide routing: single cluster for read-your-writes, multi-cluster for availability. Conflict rule is last write wins by timestamp.

**Garbage collection**

Per column family: maximum age or versions. Deletion occurs later at compaction, so reading should also filter. Cells of 100 MB or rows over 256 MB are limits to avoid.

**Bigtable or BigQuery?**

Bigtable: millions of small reads in milliseconds, serving features or time series. BigQuery: few large analytical queries. BigQuery can read Bigtable as external, and reverse ETL writes aggregates to Bigtable for serving. Frequently asked.

**Firestore in one idea**

Documents in collections, with automatic single-field indexes, composite indexes declared, real-time listeners and offline clients. Cost per document read. A screen listing 500 documents to show a count costs 500 reads: keep counters or use aggregation queries.

**Firestore limits**

Documents up to 1 MiB. Sustained writes on a single document are limited, about one per second as a guide: a global counter needs shards. Sequential indexed fields create hot spots at high write rates. Ramp up traffic gradually (500 operations per second and grow 50 percent every five minutes is the common rule).

**Extracting Firestore for analytics**

Managed export to Cloud Storage and load, or a stream of changes to BigQuery through an extension or triggers. Schema varies by document, so keep JSON in bronze and type in silver. Deletes must be captured.

**Choosing**

Relational and moderate: SQL. Mobile with sync: Firestore. Very high throughput by key: Bigtable. Analytics: BigQuery. If you need three access patterns, think in three tables.

**Newest first with a reversed time key**

```python
MAX = 10**10
rows = sorted(f"dev{d}#{MAX - t:010d}" for d in (1, 2) for t in (100, 200, 300))
prefix = [r for r in rows if r.startswith("dev1#")]
print([MAX - int(r.split("#")[1]) for r in prefix[:2]])
```

**Output:** [300, 200]. The first two rows of the prefix are the newest readings.

**A sharded counter**

```python
import random

random.seed(4)
shards = [0] * 10
for _ in range(1000):
    shards[random.randrange(10)] += 1
print(sum(shards), max(shards) < 150)
```

**Output:** 1000 True. Each shard receives about a tenth of the writes, and a read sums ten documents.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Wide column | Keyspaces, DynamoDB designs | Bigtable |
| Document | DocumentDB, DynamoDB | Firestore |

## Examples

**Python: design a Bigtable-style time key**

```python
def row_key(device, timestamp):
    return f"{device}#{9_999_999_999 - timestamp:010d}"

keys = sorted([row_key("d1", 100), row_key("d1", 200), row_key("d2", 150)])
print(keys[0] == row_key("d1", 200))
```

**Output:** True. The newest event for d1 sorts first.

**Python: prefix scan**

```python
rows = {"d1#001": 20, "d1#002": 21, "d2#001": 30}
print([value for key, value in sorted(rows.items()) if key.startswith("d1#")])
```

**Output:** [20, 21]

**Python: document update with a version (simulation)**

```python
document = {"stock": 10, "version": 1}

def update(expected, stock):
    if document["version"] != expected:
        return False
    document.update(stock=stock, version=expected + 1)
    return True

print(update(1, 9), update(1, 8), document)
```

**Output:** True False {'stock': 9, 'version': 2}

**Firestore client**

```text
from google.cloud import firestore

database = firestore.Client()
database.collection("orders").document("10").set({"status": "paid"}, merge=True)
```

## Common Pitfalls

- Starting Bigtable keys with a simple current timestamp
- Designing Firestore as relational tables
- Adding queries without checking indexes

## Interview Questions

**1. Bigtable or Firestore?**

Bigtable suits large key-based throughput. Firestore suits application documents and supported queries.

**2. What makes a good Bigtable key?**

It supports reads and distributes writes.

**3. What is a hot document?**

One receiving too much concurrent work.

## Interview Answers in Depth

**Design storage for sensor data: 200,000 writes per second, read latest values per device.**

**Strong answer:** Bigtable with device and reversed time as key, grouped readings per row if they are dense, age-based garbage collection, about 20 or more nodes with margin, checked in a load test, replication as required. BigQuery for history analysis by export or streaming in parallel.

**Follow-up: a query by time over all devices?** Use BigQuery, or a second salted table.

**Trap:** timestamp first in the key.

**Bigtable or BigQuery?**

**Strong answer:** Key lookups in milliseconds at high rates against scans and aggregation. They complement each other.

**Firestore costs too much. What do you check?**

**Strong answer:** Reads per screen, listeners that reread, counts by reading documents, missing caching, unused indexes on write-heavy fields. I model data for the screen and use aggregates.

## Links

- NoSQL Types: Key-Value, Document, Column-Family, Graph
- Partitioning and Sharding
