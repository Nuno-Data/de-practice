# Partitioning and Clustering

## Summary

Partitioning divides a table into manageable parts. Clustering or sorting keeps similar values near each other. Both help only when they **match common filters and joins**.

## Key Concepts

| Technique | Helps |
|---|---|
| Date partition | Time filtering and lifecycle |
| Clustering | Skip blocks with similar values |
| Sort key | Range filtering and ordering |
| Distribution key | Join locality and balance |

- Too many tiny partitions create overhead
- Filter the physical partition column where possible
- Recheck layout as workloads change

## AWS and GCP

| Platform | Main choices |
|---|---|
| AWS Redshift | Sort key and distribution style |
| GCP BigQuery | Partitioning and clustering |
| Snowflake | Automatic micro-partitions, optional clustering key |

## Examples

**Python: prune partitions**

```python
partitions = {f"2026-01-{day:02d}": day * 100 for day in range(1, 32)}
selected = {day: size for day, size in partitions.items() if "2026-01-10" <= day < "2026-01-13"}
print(len(selected), sum(selected.values()), sum(partitions.values()))
```

**Output:** 3 partitions and 3300 units are read, compared with 49600 in total.

**Python: skip clustered blocks**

```python
blocks = [(1, 100), (101, 200), (201, 300), (301, 400)]
wanted = (150, 220)
print([block for block in blocks if block[1] >= wanted[0] and block[0] <= wanted[1]])
```

**Output:** [(101, 200), (201, 300)]

**SQL: check candidate partition sizes**

```sql
CREATE TABLE events AS
SELECT range AS id, DATE '2026-01-01' + CAST(range % 4 AS INTEGER) AS day FROM range(100);
SELECT day, COUNT(*) AS row_count FROM events GROUP BY day ORDER BY day;
```

**Result:** four dates with 25 rows each

**BigQuery: partition and cluster**

```text
CREATE TABLE analytics.orders (
    order_id INT64,
    order_date DATE,
    customer_id INT64
)
PARTITION BY order_date
CLUSTER BY customer_id
OPTIONS (require_partition_filter = TRUE);
```

**Redshift: sort and distribute**

```text
CREATE TABLE analytics.orders (
    order_id BIGINT,
    order_date DATE,
    customer_id BIGINT
)
DISTKEY (customer_id)
SORTKEY (order_date);
```

## Common Pitfalls

- Partitioning by a near-unique value
- Clustering columns nobody filters
- Wrapping partition columns in expressions that prevent pruning
- Ignoring distribution skew

## Interview Questions

**1. Partitioning or clustering?**

Partitioning divides data into defined parts. Clustering organizes values within storage.

**2. How do you choose a partition key?**

Use common filters, lifecycle and sensible partition sizes.

**3. How do you prove a layout helps?**

Compare data scanned, plans, time, cost and maintenance on real queries.

## Links

- Partitioning and Sharding
- Query Plans and Optimization
