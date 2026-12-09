# Synapse Analytics

## Summary

Azure Synapse Analytics combines **dedicated SQL pools, serverless SQL, Spark and pipelines**. Microsoft puts new development in Fabric, but many companies still run Synapse.

## Key Concepts

| Component | Purpose |
|---|---|
| Dedicated SQL pool | MPP warehouse, paid while running (DWU) |
| Serverless SQL pool | SQL over lake files, paid per data processed |
| Spark pool | Managed Spark |
| Pipelines | Same engine family as Data Factory |
| Distribution | Hash, round robin or replicate over 60 distributions |
| Columnstore | Default storage, segments of rows |

- A Microsoft post said there are no current plans to retire Synapse and that most innovation goes to Fabric. Check again before a decision
- Power BI and Fabric can read data produced by Synapse from the lake

## Deep Dive

**How a dedicated pool works**

A control node receives the query, makes a distributed plan and sends steps to compute nodes. Data is always in 60 distributions. At small size one node serves all 60, at the largest size 60 nodes serve one each. Scaling only moves the responsibility for distributions, and the pool is offline for a moment. Storage is separate, so you can pause compute and keep the data.

**Data movement is the cost**

If two tables are distributed by the join key, each distribution joins its own rows. If not, rows are shuffled or a table is broadcast. In the plan you see SHUFFLE_MOVE or BROADCAST_MOVE. The answer to a slow join is nearly always: which movement, how many rows, is the distribution wrong, are statistics old.

**Distribution choice**

Hash: big facts on a column that is used in joins, with many values, no dominant value and few nulls. All nulls go to one distribution. Replicate: dimensions below about 2 GB. The copy is rebuilt after changes, so do not replicate tables that change constantly. Round robin: staging, quick load. A date is a bad hash key, because a query of one day uses one distribution.

**Columnstore and 60 times partitions**

Rows are compressed in groups of up to 1,048,576. Best quality needs about a million rows for each distribution and partition. A table with 100 partitions thus needs 6 billion rows to be ideal. Over-partitioning is the classic mistake. Rebuild after loads, and load with a bigger resource class so compression gets memory.

**Loading**

COPY INTO from Parquet into a round robin heap, then CTAS to the final table, then rename or switch partition. Files: many of similar size. CTAS is minimally logged and parallel, unlike large UPDATE and DELETE. Transactions that update hundreds of millions of rows are slow to roll back.

**Workload management**

Workload groups give a share of memory and concurrency, classifiers route by login or label, importance orders the queue. Without them one analyst query may occupy the pool. Result set cache and materialized views help repeated queries.

**Serverless SQL pool**

No storage of its own. Reads Parquet, Delta and CSV in the lake with OPENROWSET or external tables. You pay per TB processed. Use Parquet, partition folders with filepath() filters, explicit types with small varchar, and statistics. Set a cost limit by day. Good for logical warehouse views and exploration. Not for a dashboard with hundreds of users.

**Delta versions**

Check which Delta features a reader supports. A table with newer features written by Databricks may be unreadable for another engine. This is true for every engine combination, and is worth saying in an interview.

**Migration to Fabric**

Microsoft offers a migration assistant for dedicated pools. Fabric Warehouse has no user-chosen distribution, stores Delta in OneLake, and lacks some T-SQL features and types: for example money becomes decimal, and nvarchar becomes varchar. Plan: inventory, translate schema and code, copy data by Parquet, run in parallel, compare counts and sums, move reports, stop the old pool. Do not promise to finish by moving DDL: stored procedures and security are the work.

**Nulls as hash key**

```python
import zlib
from collections import Counter

keys = [None if i % 4 == 0 else i for i in range(60000)]
c = Counter(0 if k is None else zlib.crc32(str(k).encode()) % 60 for k in keys)
print(c[0] > 15000, round(c[0] / (len(keys) / 60), 1))
```

**Output:** True 15.7. One distribution has almost 16 times the average, and the query waits for it.

**Cost per query, serverless**

```python
tb_csv, tb_parquet, price = 2.0, 0.3, 5
used_columns = 0.2
print(tb_csv * price, round(tb_parquet * used_columns * price, 2))
```

**Output:** 10.0 0.3 with an illustrative price per TB: format and columns make the difference

## AWS and GCP

| Need | Azure | AWS | GCP |
|---|---|---|---|
| MPP warehouse | Dedicated SQL pool | Redshift | BigQuery |
| SQL on lake files | Serverless SQL pool | Athena | BigQuery external tables |
| Distribution choice | Hash, round robin, replicate | KEY, EVEN, ALL | Not chosen by user |

## Examples

**Python: 60 distributions and skew (simulation)**

```python
import zlib
from collections import Counter

def spread(keys):
    c = Counter(zlib.crc32(str(k).encode()) % 60 for k in keys)
    return len(c), max(c.values())

print(spread(range(60000)), spread([k % 3 for k in range(60000)]))
```

**Output:** (60, 1053) (3, 20000). Customer number is nearly even, a key with three values uses three distributions.

**Python: rows per columnstore segment**

```python
rows, distributions = 60_000_000, 60
for partitions in (1, 100):
    print(partitions, rows // distributions // partitions)
```

**Output:** 1 1000000, 100 10000. Too many partitions give bad segments.

**SQL: staging, then swap**

```sql
CREATE TABLE sales AS SELECT 1 AS id, 10 AS total;
CREATE TABLE sales_new AS SELECT * FROM (VALUES (1, 12), (2, 20)) AS t(id, total);
ALTER TABLE sales RENAME TO sales_old;
ALTER TABLE sales_new RENAME TO sales;
SELECT COUNT(*), SUM(total) FROM sales;
```

**Result:** 2 rows, total 32

**T-SQL: distributed table and load**

```text
CREATE TABLE dbo.fact_sales
WITH (DISTRIBUTION = HASH(customer_id), CLUSTERED COLUMNSTORE INDEX)
AS SELECT * FROM stg.sales;

COPY INTO stg.sales FROM 'https://stlake.dfs.core.windows.net/clean/sales/*.parquet'
WITH (FILE_TYPE = 'PARQUET', CREDENTIAL = (IDENTITY = 'Managed Identity'));
```

## Common Pitfalls

- Leaving a dedicated pool running
- Hash on a column with few values or many nulls
- Serverless over many small CSV files
- Outdated statistics

## Interview Questions

**1. Dedicated or serverless SQL?**

Dedicated for steady warehouse work with fixed capacity. Serverless for exploration and light queries paid by scanned data.

**2. Which distribution?**

Hash for large facts on the join key, replicate for small dimensions, round robin for staging.

**3. Synapse or Fabric for a new project?**

Usually Fabric or Databricks, as new development goes there. Synapse remains for existing systems.

## Interview Answers in Depth

**A join in the dedicated pool takes an hour. How do you proceed?**

**Strong answer:** Look at the request steps for data movement and rows, compare with estimated rows, update statistics, check skew by distribution, then align the distribution of both tables on the join key or replicate the small one, check columnstore quality and resource class.

**Follow-up: what if the key is skewed?** Another key with more values, or handle the dominant value separately.

**Trap:** scaling up first. One skewed distribution is served by one node anyway.

**Would you start a new project on Synapse?**

**Strong answer:** Usually not. New development is in Fabric. I did not find an end date, so existing systems can continue, and I would plan migration when there is a business reason.

**How do you keep a pool cheap?**

**Strong answer:** Pause outside hours, scale for the load window, use serverless for exploration, aggregate, and report cost by group.

## Links

- MPP and Columnar Execution
- Choosing a Warehouse: BigQuery, Redshift, Snowflake, Synapse and Fabric
