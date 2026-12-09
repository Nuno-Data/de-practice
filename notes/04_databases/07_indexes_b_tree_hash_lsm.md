# Indexes: B-Tree, Hash, LSM

## Summary

An index is an extra structure that helps find data without scanning everything. It improves selected reads but adds **storage and write cost**.

## Key Concepts

| Structure | Good for | Trade-off |
|---|---|---|
| B-tree | Equality, ranges, sorting | Maintained during writes |
| Hash | Equality | No range order |
| LSM tree | High write throughput | Read and compaction work |
| Inverted | Text or array search | Larger and costlier updates |
| Bitmap | Low-cardinality analytics | Often poor for concurrent updates |

- LSM is usually a storage-engine structure, not just a secondary index
- In composite B-tree indexes, the leading columns matter
- A **partial index** covers selected rows, and a **covering index** contains every needed column

## Deep Dive

**An index is a second, ordered copy**

Finding one row in 100 million without help means reading them all. An index keeps a chosen value in an order, with a pointer to the row. You pay storage and work on every write to make some reads fast. Each index is a bet that the reads are worth it.

**B-tree: wide and shallow**

Each page holds hundreds of keys, so the tree is very low. With about 500 entries per page, three levels reach 125 million rows and four reach 62 billion. Upper levels are normally in memory, so a lookup costs one or two disk reads. Because keys are sorted, and leaf pages are linked, it supports equality, ranges, ordering, minimum and maximum, and prefixes. That versatility is why it is the default.

**Hash**

A hash index finds equal values in about constant time. It cannot do ranges or ordering. In practice a B-tree is nearly as fast for equality, so hash indexes are a special choice.

**LSM: turn random writes into sequential ones**

New data goes to a log and a sorted table in memory. When full, it is written as a sorted, immutable file. Background compaction merges files and removes old versions and deletions. Writes are fast. Reads may check several files, so Bloom filters say quickly that a key is definitely not in a file. The costs are write amplification by compaction, temporary space, and delays if compaction falls behind. Deletes are markers, called tombstones, and many of them slow down reads.

| Aspect | B-tree | LSM |
|---|---|---|
| Write | In place, random pages | Append, later merge |
| Read of one key | Predictable | May check several files |
| Range read | Very good | Good, merges files |
| Space | Fragmentation | Old versions until compaction |
| Examples | PostgreSQL, MySQL InnoDB | Cassandra, RocksDB, Bigtable |

Both are excellent. The workload decides.

**Composite index order**

An index on (country, city, date) is like a phone book: useful for country, for country and city, and for all three. It is of little use for city alone. Put equality columns first, then the range column. After a range, following columns cannot narrow the search in the same way. An index on (status, created_at) serves status = 'open' ordered by created_at without sorting.

**Selectivity and why an index is ignored**

If a filter keeps 40 percent of rows, jumping to each is slower than a scan. An index pays when few rows match, or when it covers the query. Other reasons: a function on the column, a type conversion, a leading wildcard, old statistics or a small table. LOWER(email) = ... needs an index on that expression.

**Covering and partial indexes**

If the index contains all the needed columns, the table need not be read. A partial index on only the open orders, 1 percent of the rows, is small and fast. Unique indexes also enforce rules. Use these before adding a fifth general index.

**The cost on writes**

Each insert updates every index. With eight indexes, one row causes nine structures to change, plus log. For bulk loads, consider creating indexes afterward. Remove unused ones, after checking a full business cycle and replicas, because the quarterly report may be the only user.

**Random keys**

A random UUID as the clustered key inserts all over the tree, splitting pages and making the cache ineffective. Time-ordered identifiers, such as UUIDv7, insert near the end. The opposite problem also exists: many writers at the last page compete for it.

**Analytical engines**

Warehouses rarely use B-trees for scans. They use block minimum and maximum, clustering, partitions, Bloom filters and search indexes. If someone asks how to index a fact table in BigQuery, the answer is clustering and partitioning.

**Levels of a tree**

```python
import math

print([math.ceil(math.log(n, 500)) for n in (100_000_000, 60_000_000_000)])
```

**Output:** [3, 4]

**The order of columns decides**

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE t(country, city, day, total)")
db.execute("CREATE INDEX ix ON t(country, city, day)")
for where in ["country = 'PT' AND city = 'Porto'", "city = 'Porto'"]:
    plan = db.execute(f"EXPLAIN QUERY PLAN SELECT total FROM t WHERE {where}").fetchone()[3]
    print(plan.split(" ")[0])
db.close()
```

**Output:** SEARCH, then SCAN. The index does not help for the city alone.

## AWS and GCP

| Service | Access structure |
|---|---|
| AWS RDS and Aurora | Engine indexes such as B-tree |
| AWS DynamoDB | Primary key, local and global secondary indexes |
| AWS Redshift | Sort keys and block statistics, not traditional B-tree indexes |
| GCP Cloud SQL and AlloyDB | Engine indexes such as B-tree |
| GCP BigQuery | Partitioning, clustering and specialized search or vector indexes |
| GCP Bigtable | Ordered row key |

## Examples

**Composite index and leading column (SQLite)**

```sql
CREATE TABLE orders (id INTEGER PRIMARY KEY, customer_id INTEGER, status TEXT, total REAL);
CREATE INDEX ix_customer_status ON orders (customer_id, status);
EXPLAIN QUERY PLAN SELECT total FROM orders WHERE customer_id = 7 AND status = 'paid';
EXPLAIN QUERY PLAN SELECT total FROM orders WHERE status = 'paid';
```

**Result:** the first query searches the index, while the second scans the table.

**Partial index**

```sql
CREATE INDEX ix_open_orders ON orders (customer_id) WHERE status = 'open';
EXPLAIN QUERY PLAN SELECT id FROM orders WHERE customer_id = 7 AND status = 'open';
```

**Result:** SQLite can choose an index. The partial index contains only open orders, although the optimizer may prefer another one.

**Unique index**

```sql
CREATE TABLE users (id INTEGER, email TEXT);
CREATE UNIQUE INDEX ux_users_email ON users (email);
INSERT INTO users VALUES (1, 'ana@example.com');
INSERT INTO users VALUES (2, 'ana@example.com') ON CONFLICT DO NOTHING;
SELECT COUNT(*) FROM users;
```

**Result:** 1

**Python: B-tree idea with binary search**

```python
from bisect import bisect_left, bisect_right

keys = [10, 20, 30, 40, 50]
print(keys[bisect_left(keys, 20):bisect_right(keys, 40)])
```

**Output:** [20, 30, 40]

**Python: LSM idea with memory and sorted runs**

```python
memory = {"b": 9}
runs = [{"a": 1, "b": 2}, {"a": 0, "c": 3}]
def get(key):
    for level in [memory, *runs]:
        if key in level:
            return level[key]
print(get("b"), get("a"), get("c"))
```

**Output:** 9 1 3. Newer data is checked first.

## Common Pitfalls

- Indexing every column
- Choosing column order without studying queries
- Keeping unused or duplicate indexes
- Expecting an index to help when most rows match

## Interview Questions

**1. B-tree or hash?**

B-tree supports equality, ranges and order. Hash focuses on equality.

**2. Why do LSM trees suit writes?**

They buffer writes and later merge sorted files.

**3. How do you choose composite column order?**

Consider equality filters, ranges, sorting and workload, then inspect plans.

## Interview Answers in Depth

**How does a B-tree index work, and what does it cost?**

**Strong answer:** It is a balanced tree of sorted pages with high fan-out, so a few levels cover millions of rows. It supports equality, range and order. It costs storage, work on every write, log volume and maintenance. It is useful when selective or covering.

**Follow-up: why would the database not use it?** Low selectivity, function or type mismatch, wrong column order, stale statistics, small table.

**Which index would you create for this query: open orders of a customer, newest first, 20 rows?**

**Strong answer:** (customer_id, status, created_at DESC), equality first and then the order, so it reads 20 entries and stops. I may make it partial for open status and add included columns. I check the plan and write cost.

**Trap:** three separate single-column indexes.

**B-tree or LSM for heavy writes?**

**Strong answer:** LSM usually sustains more writes as it appends and merges later. I consider read patterns, compaction load, tombstones and latency peaks. For mixed transactional work with ranges and constraints, B-tree systems are predictable.

## Links

- Query Plans and Optimization
- Storage Layout Optimization
