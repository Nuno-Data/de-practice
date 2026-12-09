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

## Deep Dive

**Two levels of skipping**

Partitioning is a hard division known to the catalog: the engine does not even consider other partitions. Clustering is an ordering inside, described by minimum and maximum values of each block, so the engine may skip blocks. Partitioning is predictable and can be estimated before running. Clustering is finer and degrades as new data arrives unsorted.

**Choose the partition column**

Almost always the date in most filters, because it also serves loading, retention and backfill. Check the size: 3 years daily is 1,095 partitions. With 2 TB that is 1.8 GB each, which is fine. With 5 GB it is 4.6 MB each, which is bad: use month or no partitioning, only clustering. A practical guide is at least about 1 GB per partition, and BigQuery tables have a limit of 10,000 partitions.

**Event date or load date?**

Users filter by event date, loading works by load date. Partition by event date and late data touches old partitions. Partition by load date and users' filters do not prune. Usually choose event date, and keep load time as a column for incremental work. For raw tables the load date is natural.

**Choose the clustering columns**

Columns in filters and joins, with many distinct values, such as customer or product. Order matters: sorting by (country, customer) helps filters on country, or country and customer, and little for customer alone. This is like a phone book: sorted by surname, then first name. BigQuery allows up to four columns. Snowflake recommends few, usually from fewer distinct values to more.

**When pruning silently fails**

A function around the column, such as casting a timestamp to text. A filter that comes from a join or subquery, which the engine may or may not resolve in advance. A different type that forces conversion. OR with an unrelated condition. A view that computes the date. The query is correct and reads everything. Always check partitions scanned in the plan, not only the time.

**Micro-partitions**

Snowflake makes blocks of 50 to 500 MB uncompressed automatically and stores statistics for each. Data loaded by date is naturally ordered by date, so no clustering key is needed for date filters. Check clustering depth before adding a key, because automatic clustering is a continuous cost. Candidates often add keys to tables of 10 GB, where it has no purpose.

**Redshift: sort and distribution are separate**

Sort decides which 1 MB blocks are skipped. Distribution decides on which slice a row lives: KEY to place join partners together, ALL to copy a small dimension, EVEN to spread, AUTO to let the system decide. A good distribution key has many values, even spread, and is in the largest join. A date is a bad one: today's load and today's queries go to one slice.

**A number to remember**

With a table of 1,095 days, a query on 7 days reads 0.64 percent. If it also filters one customer among 10,000 and clustering skips 95 percent of the blocks, it reads 0.03 percent. Good layout is worth more than any machine size.

**Cost of the layout**

Sorting on load, background clustering, rewriting. If 40 percent of rows change every day, clustering is destroyed as fast as it is built. Layout pays when you write once and read often.

**Changing it later**

Usually requires a rebuild: create the new table, copy by partition, compare counts and sums, switch the name, keep the old one for a week. Partition choice is an early decision that deserves ten minutes with real queries.

**How partition size decides**

```python
def advice(table_gb, days):
    size_mb = table_gb * 1000 / days
    unit = "day" if size_mb >= 1000 else "month" if size_mb * 30 >= 1000 else "cluster only"
    return round(size_mb, 1), unit

print(advice(2000, 1095), advice(150, 1095), advice(5, 1095))
```

**Output:** (1826.5, 'day') (137.0, 'month') (4.6, 'cluster only')

**Sorted and unsorted blocks**

```python
def blocks_read(values, size, wanted):
    blocks = [values[i:i + size] for i in range(0, len(values), size)]
    return sum(min(b) <= wanted <= max(b) for b in blocks), len(blocks)

data = [(i * 37) % 1000 for i in range(1000)]
print(blocks_read(data, 100, 450), blocks_read(sorted(data), 100, 450))
```

**Output:** (10, 10) (1, 10). The same data, sorted, reads one block of ten.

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

## Interview Answers in Depth

**How do you choose partitioning and clustering for a fact table?**

**Strong answer:** From query history I take common filters and joins. The partition is a date with suitable size per partition. Clustering uses the next most selective filters, in an order that fits. I compare scanned bytes and cost before and after on real queries, including the cost of maintenance.

**Follow-up: what if partitions are small?** Use a coarser unit or only clustering.

**A query on a partitioned table scans everything. Why?**

**Strong answer:** The filter is not on the partition column, it is wrapped in a function, its type differs, or its value is only known at run time. I look at the plan, rewrite it as a direct range with constants, and require a partition filter where the platform allows it.

**What is a good distribution key?**

**Strong answer:** High number of values, even row spread, used in the largest join, rarely null. I check skew after loading.

**Trap:** choosing the date.

## Links

- Partitioning and Sharding
- Query Plans and Optimization
