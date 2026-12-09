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

## Deep Dive

**Follow one query**

Take SELECT city, SUM(amount) FROM sales JOIN stores USING (store_id) WHERE day >= '2026-01-01' GROUP BY city. The coordinator parses it, chooses a plan and splits it into fragments. Each worker finds its blocks, skips those whose minimum and maximum date cannot match, and reads only three columns. It filters, joins with stores, sums per city locally, sends small partial sums to the worker responsible for each city, and the coordinator returns the result. Being able to tell this story is better than any definition.

**Four reductions before CPU matters**

Column pruning: 3 of 30 columns. Block skipping: one month of 24. Compression: perhaps 5 times. Predicate pushdown: rows removed before the join. Multiply the first three: 1 TB becomes 1 TB x 0.1 x 0.042 x 0.2, less than 1 GB. Columnar speed is mostly about what is not read. The example calculates it.

**Compression knows types**

Dictionary replaces repeated strings with small numbers. Run length stores "Porto, 5000 times". Delta stores differences of sorted numbers. Bit packing uses only needed bits. Sorting improves all, since equal values sit together. That is why a sort key often reduces storage as well as scan time.

**Vectorized execution**

A row engine calls functions per value. A vectorized engine handles perhaps 1,000 to 2,000 values of one column in a tight loop that fits the CPU cache and uses SIMD instructions. Some engines compile the query to machine code instead. Both avoid interpretation overhead per row.

**Three kinds of join movement**

Co-located: both tables are already distributed by the join key, so nothing moves. Broadcast: the small table is copied to every worker. Redistribute: one or both tables are sent by hash of the key. Costs for a 1 TB fact, a 100 MB dimension and 20 workers: broadcast moves 2 GB, redistribution of both moves about 1 TB. The optimizer chooses using statistics. If it believes that the dimension has 100 rows when it has 100 million, it broadcasts and the query fails or crawls.

**Skew, the silent multiplier**

One worker with 7 times the average makes the query 7 times slower at the same cost. Typical causes: NULL keys, an unknown customer 0, one giant client, a date with everything. Find it in the per-worker time of the plan. Treat it by filtering nulls before the join, handling giants separately, salting, or choosing another distribution column.

**Distinct counts are expensive**

Sums of sums are fine. Distinct counts cannot be added, so all values must move to one place per group. Approximate counts with HyperLogLog sketches use a few kilobytes and around 1 to 2 percent error, and sketches can be merged across days. For unique visitors on a dashboard that is usually correct engineering. For billing it is not.

**Memory and spill**

Hash joins and aggregations keep tables in memory. When they do not fit, data goes to disk. Local spill is slower, remote spill much slower. Solutions in order: filter and select earlier, aggregate before joining, fix the join order, then more memory.

**What this engine is bad at**

Reading one row by key, updating one row, thousands of small writes per second. Each update rewrites a whole block or leaves a delete mark to clean later. This is design, not a defect. Put such work in an OLTP store.

**Reading a plan**

Find the step with the most time, the largest difference between estimated and actual rows, bytes moved, spill, partitions scanned of total, and the slowest worker against the average. Change one thing, run again with result caches off, compare.

**How reductions multiply**

```python
tb = 1.0
after = tb * (3 / 30) * (1 / 24) * (1 / 5)
print(round(after * 1000, 2), "GB", round(tb / after), "times less")
```

**Output:** 0.83 GB 1200 times less

**Broadcast or redistribute**

```python
def moved_gb(fact_gb, dim_gb, workers):
    return {"broadcast": dim_gb * workers, "redistribute": fact_gb + dim_gb}

for dim in (0.1, 80):
    m = moved_gb(1000, dim, 20)
    print(m, min(m, key=m.get))
```

**Output:** the small dimension broadcasts 2.0 GB against 1000.1. The 80 GB one would broadcast 1600 GB, so redistribution of 1080 GB wins.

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

## Interview Answers in Depth

**Why are analytical databases fast?**

**Strong answer:** They read less: only needed columns, only blocks that can match, compressed. They process batches of values and work in parallel. They aggregate locally before moving data. Most gain comes from not reading and not moving.

**Trap:** saying only "they are distributed".

**A join is slow. How do you investigate?**

**Strong answer:** In the plan I look at movement type, estimated against actual rows, skew per worker and spill. Then I filter earlier, refresh statistics, remove duplicate keys, change the distribution or treat skewed values. I verify that the join does not multiply rows, because that is often the true cause.

**Why can you not add daily distinct users to get monthly users?**

**Strong answer:** A person active on 20 days is counted 20 times. I need the distinct set over the month, or mergeable sketches per day. Averages and percentiles have the same problem.

## Links

- Row vs Columnar Storage
- Shuffles and Data Skew
