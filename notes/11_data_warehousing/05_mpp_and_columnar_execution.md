# MPP and Columnar Execution

## Summary

Massively parallel processing splits work across nodes. Columnar execution reads only needed columns and processes compressed batches. **Data movement and skew** often decide performance.

## Key Concepts

| Feature | Benefit |
|---|---|
| Columnar storage | Less data read |
| Compression | Less I/O |
| Zone maps | Skip blocks |
| Vectorized execution | Process batches |
| MPP | Parallel work |
| Exchange | Redistribute rows between nodes |

- Local aggregation can reduce data before movement
- A skewed node can hold back the whole query

## AWS and GCP

| Feature | AWS Redshift | GCP BigQuery |
|---|---|---|
| Parallel execution | Nodes and slices | Distributed slots |
| Layout | Sort and distribution | Partitioning and clustering |
| Storage | Columnar | Columnar |
| Plan | EXPLAIN and system views | Execution details and jobs views |

## Examples

**Python: local then global aggregation**

```python
nodes = [[("Porto", 10), ("Porto", 20)], [("Porto", 5), ("Lisbon", 7)]]
local = []
for rows in nodes:
    totals = {}
    for city, amount in rows:
        totals[city] = totals.get(city, 0) + amount
    local.append(totals)
final = {}
for totals in local:
    for city, amount in totals.items():
        final[city] = final.get(city, 0) + amount
print(sum(len(rows) for rows in nodes), sum(len(x) for x in local), final)
```

**Output:** 4 rows become 3 moved totals, then Porto 35 and Lisbon 7.

**Python: skew decides elapsed time**

```python
rows_per_node, rows_per_second = [100, 100, 700], 100
print(max(rows_per_node) / rows_per_second, sum(rows_per_node) / len(rows_per_node) / rows_per_second)
```

**Output:** 7.0 seconds with skew, compared with 3.0 if balanced

**SQL: see the columns a scan uses**

```sql
CREATE TABLE wide_sales AS
SELECT range AS id, range % 10 AS city_id, range * 2 AS amount, 'long text' AS notes FROM range(1000);
EXPLAIN SELECT city_id, SUM(amount) FROM wide_sales GROUP BY city_id;
SELECT COUNT(*) AS cities, SUM(total) AS total FROM (
    SELECT city_id, SUM(amount) AS total FROM wide_sales GROUP BY city_id
) AS x;
```

**Result:** the plan's scan needs city_id and amount. The totals are 10 cities and 999000.

## Common Pitfalls

- Selecting every column
- Joining on a badly skewed key
- Moving detail before filtering or aggregating
- Judging a query only by total compute size

## Interview Questions

**1. Why is a columnar warehouse fast?**

It reads fewer columns, skips data, compresses well and works in batches.

**2. What is an exchange?**

Movement of rows between workers for joins, grouping or ordering.

**3. How does skew affect MPP?**

The busiest worker can determine total time.

## Links

- Row vs Columnar Storage
- Shuffles and Data Skew
