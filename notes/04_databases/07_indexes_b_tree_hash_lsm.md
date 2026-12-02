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

## Links

- Query Plans and Optimization
- Storage Layout Optimization
