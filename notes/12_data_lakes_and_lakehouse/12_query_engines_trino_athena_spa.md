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

## Links

- Architecture: Driver, Executors, Cluster Manager
- Finding Bottlenecks
