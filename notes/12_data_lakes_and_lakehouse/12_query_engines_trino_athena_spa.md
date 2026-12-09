# Query Engines: Trino, Athena, Spark

## Summary

Query engines read catalogs and files, plan work and return results. Choose from **workload, concurrency, latency, writes, cost and operations**.

## Key Concepts

| Engine | Strong fit |
|---|---|
| Trino | Interactive and federated SQL |
| Athena | Serverless SQL on AWS lake data |
| Spark | Large processing and batch pipelines |
| BigQuery | Managed analytics and lake access on GCP |
| DuckDB | Local and embedded analytics |
| Flink | Stateful streaming and batch |

- File pruning and column selection often matter before adding compute
- Federation can overload operational sources
- Results can differ in types, functions and supported table features

## Deep Dive

**Engine, not storage**

An engine plans and computes. It can be changed while data remains. That is the gain of open formats: Spark writes at night, Trino serves analysts, DuckDB runs in a test, all on one table. The cost: types, functions, null ordering, time zones and features differ a little in each.

**Trino in depth**

A coordinator plans, workers run stages with pipelined data in memory, so results start early. Great for interactive SQL and federation through connectors. By default a lost worker fails the query. Fault-tolerant execution exists, with exchange storage, for long jobs. Memory limits: big joins and aggregations may exceed them, with spill as option. It needs operation, or a managed service.

**Athena in depth**

Trino technology, serverless, paid per TB scanned (5 per TB is the classic list price, check region) or with provisioned capacity. So columnar, compressed, partitioned data is directly the bill: a 1 TB CSV scan costs 5, the same data in Parquet with 3 of 30 columns at 5 times compression costs about 0.10. Limits on concurrency and time exist. It needs the region of the bucket.

**Spark in depth**

Stages write shuffle files to disk, so a lost task is repeated and huge jobs survive. Starting takes longer. Suits transformation, machine learning, streaming, and code beyond SQL. For 20 dashboards at once it is not the first choice, although SQL services based on it exist.

**DuckDB in depth**

One process, vectorized, reads Parquet, CSV, JSON, and Iceberg or Delta through extensions. On one large machine it handles hundreds of GB surprisingly well. No cluster, no concurrency of many users. Excellent for tests, CI and small pipelines. Do not use a cluster for 5 GB.

**Pushdown is everything**

Filter, column, limit and aggregate pushed to the source reduce movement. In federation check the plan: did PostgreSQL execute the filter or did the engine read the whole table? A function that the connector does not know ends pushdown silently.

**Federation, the honest view**

Good for exploration, small lookups and migration. Bad for daily joins of 500 million rows between two operational databases: it loads them, moves data on a network, has no consistent snapshot over both, and depends on both being up. Then replicate.

**Join order and statistics**

Without statistics an engine guesses. Trino and Athena use table statistics from Glue or Iceberg. Run analyze, or the large table may become the build side of a hash join, with memory errors. If you see "exceeded memory limit", look at statistics and join order before adding memory.

**Choose by four numbers**

Data scanned per query, concurrency, latency goal, duration of the longest job. Seconds with many users: Trino, warehouse. Rare queries: Athena or BigQuery. Hours: Spark. Under 100 GB and one user: DuckDB.

**Semantic differences to test**

Integer division, NULLS FIRST or LAST, timestamp with and without zone, decimal rounding, string comparison and case, regular expressions, approximate functions. Keep a set of 20 queries with known results, and run it per engine and upgrade.

**What a scan costs**

```python
price_per_tb = 5
csv_tb = 1.0
parquet_tb = csv_tb * (3 / 30) / 5
print(csv_tb * price_per_tb, round(parquet_tb * price_per_tb, 2))
```

**Output:** 5.0 0.1

**Choose by numbers**

```python
def engine(gb, users, latency_s, hours):
    if hours >= 1:
        return "Spark"
    if gb < 100 and users == 1:
        return "DuckDB"
    return "Trino or warehouse" if users > 10 or latency_s <= 5 else "Athena or BigQuery"

print(engine(20, 1, 10, 0), engine(500, 50, 3, 0), engine(300, 3, 60, 0), engine(20000, 1, 9999, 4), sep=" | ")
```

**Output:** DuckDB | Trino or warehouse | Athena or BigQuery | Spark

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Serverless lake SQL | Athena | BigQuery |
| Spark | EMR, Glue | Managed Service for Apache Spark |
| Interactive cluster | Trino on EMR or EKS | Trino on GKE |

## Examples

**SQL: DuckDB over generated files**

```python
import duckdb, tempfile
from pathlib import Path

with tempfile.TemporaryDirectory() as folder:
    path = (Path(folder) / "sales.parquet").as_posix()
    with duckdb.connect() as db:
        db.execute(f"COPY (SELECT range AS id, range % 10 AS city, range * 2 AS amount FROM range(1000)) TO '{path}' (FORMAT parquet)")
        print(db.execute("SELECT COUNT(*), SUM(amount) FROM read_parquet(?) WHERE city = 3", [path]).fetchone())
```

**Output:** (100, 99600)

**SQL: inspect a query plan**

```python
import duckdb, tempfile
from pathlib import Path

with tempfile.TemporaryDirectory() as folder:
    path = (Path(folder) / "data.parquet").as_posix()
    with duckdb.connect() as db:
        db.execute(f"COPY (SELECT range AS id, 'unused' AS notes FROM range(100)) TO '{path}' (FORMAT parquet)")
        plan = db.execute("EXPLAIN SELECT id FROM read_parquet(?) WHERE id > 90", [path]).fetchall()[0][1]
        print("id" in plan, "notes" not in plan)
```

**Output:** True True

**Python: estimate pruning benefit**

```python
files = [(0, 100, 128), (101, 200, 128), (201, 300, 128), (301, 400, 128)]
selected = [size for low, high, size in files if high >= 150 and low <= 180]
print(sum(selected), sum(size for _, _, size in files))
```

**Output:** 128 512 MB

**Python: compare engines**

```python
weights = {"interactive": 5, "large_etl": 2, "low_operations": 4}
scores = {
    "serverless SQL": {"interactive": 4, "large_etl": 3, "low_operations": 5},
    "Spark cluster": {"interactive": 2, "large_etl": 5, "low_operations": 2},
}
print({name: sum(weights[key] * values[key] for key in weights) for name, values in scores.items()})
```

**Output:** {'serverless SQL': 46, 'Spark cluster': 28} with these example priorities

**Trino: federated query**

```text
SELECT o.order_id, c.name
FROM lake.sales.orders AS o
JOIN postgresql.public.customers AS c ON c.id = o.customer_id
WHERE o.order_date >= DATE '2026-01-01';
```

**Athena: optimize an Iceberg table where supported**

```text
OPTIMIZE analytics.orders REWRITE DATA USING BIN_PACK;
```

## Common Pitfalls

- Choosing from one benchmark
- Federating heavy work into a production database
- Ignoring file layout
- Expecting identical table support in every engine

## Interview Questions

**1. Trino or Spark?**

Trino often suits interactive federated SQL. Spark suits broad distributed processing and pipelines.

**2. When is Athena useful?**

For serverless SQL over compatible data in AWS.

**3. Why can adding compute fail to help?**

Planning, files, source limits, movement or skew may be the bottleneck.

## Interview Answers in Depth

**Trino or Spark?**

**Strong answer:** Trino for interactive and federated SQL with pipelined execution and low latency. Spark for large, long or code-heavy processing with retry from shuffle. Many platforms use both on one Iceberg table. I decide from duration, concurrency and recovery needs.

**Follow-up: Trino can do ETL too?** Yes, with fault-tolerant execution, after testing its limits.

**Athena costs too much. What do you do?**

**Strong answer:** Find queries with the most scanned bytes. Convert to Parquet, partition or use Iceberg, compact files, select columns, pre-aggregate frequent dashboards, set workgroup limits, reuse results, and compare with provisioned capacity or another engine.

**Trap:** adding LIMIT, which may not reduce scanned data.

**Would you federate production databases?**

**Strong answer:** For exploration with limits, on a replica, after checking pushdown. For regular analytics I replicate, because load, consistency and availability are then controlled.

## Links

- Architecture: Driver, Executors, Cluster Manager
- Finding Bottlenecks
