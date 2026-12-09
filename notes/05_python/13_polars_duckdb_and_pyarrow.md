# Polars, DuckDB and PyArrow

## Summary

These tools provide fast analytics on one machine. **Polars** is a DataFrame engine, **DuckDB** is an in-process analytical database, and **PyArrow** provides columnar memory, files and data interchange.

## Key Concepts

| Tool | Best for | Query style |
|---|---|---|
| Polars | DataFrame pipelines | Expressions, eager or lazy |
| DuckDB | SQL over tables and files | SQL |
| PyArrow | Arrow data and Parquet | Table and dataset APIs |
| pandas | Broad ecosystem | DataFrame methods |

- Lazy Polars builds a plan before collect()
- DuckDB can query local Parquet and Arrow data
- Arrow can reduce copying between tools

## Deep Dive

**A quiet change in what a single machine can do**

A laptop or one cloud server today can process hundreds of gigabytes with columnar, vectorized, multi-threaded engines. Many jobs that run on clusters for historical reasons would be faster and cheaper on one node, without network shuffles or cluster start-up. Recognizing this is a valuable engineering judgment: distributed systems are needed for data or availability that one machine cannot give, not for status.

**Arrow: the common language**

Arrow defines how columns are laid out in memory. If two tools agree on it, they can share data without converting each value. That is why moving data between Polars, DuckDB, pandas and Spark's Python workers can be cheap. Zero-copy is possible in many cases, but not always: types, nulls, strings and chunking may force a copy. Measure before promising it.

**DuckDB: a database in your process**

No server, one file or none, full analytical SQL, reads Parquet, CSV and JSON directly, pushes filters and columns into Parquet, and can spill to disk when memory is short. It is excellent for exploration, tests, local transformation and small serving. Limits: one process writes to a database file at a time, it is not a multi-user server, and it scales on one machine.

**Polars: expressions and a planner**

Polars describes columns with expressions and, in lazy mode, optimizes the whole query: projection and filter pushdown, common subexpressions, parallel execution. There is no index, which removes a class of pandas surprises. Its streaming engine can process data larger than memory for supported operations. collect as late as possible. If you call a Python function per element, you leave the engine and lose its advantages, as with Spark UDFs.

**How to choose**

| Need | Reasonable choice |
|---|---|
| SQL over files, ad hoc | DuckDB |
| DataFrame pipeline, large on one node | Polars lazy |
| Broad ecosystem, small data, plotting | pandas |
| Reading, writing and moving columnar data | PyArrow |
| Larger than one machine, or cluster services | Spark |
| Shared governed data for many users | Warehouse |

These tools combine well: read with DuckDB, continue in Polars, hand over to a library that expects pandas.

**Larger-than-memory techniques**

Select columns and filter first. Aggregations with few groups need little memory, whatever the input size. Joins and sorts are the difficult ones, and engines partition them to disk. Check that temporary disk space is available. Write results as partitioned Parquet rather than collecting them.

**Reading many Parquet files**

Use a glob or dataset, and let hive partition columns be derived from paths. Check for differing schemas across files: DuckDB can union by name, but a type that changed is a data problem. Thousands of small files cost more than their size suggests.

**Types and exactness**

Different engines infer different types from the same CSV, divide integers differently, treat NaN and null differently, and sort nulls in different places. Polars separates null and NaN clearly. When migrating from pandas, compare results on nulls, duplicates, ties, time zones and empty groups.

**Benchmarks: read with suspicion**

They depend on data shape, memory, threads, version and who tuned them. Use yours: the real query, realistic size, cold and warm, several runs, and the result checked for equality.

**Testing pipelines locally**

A great modern practice: develop warehouse transformations on DuckDB with sample Parquet, test logic in seconds, and run the same models in the cloud, keeping an eye on dialect differences. It shortens the feedback loop more than any amount of compute.

**Filter and columns pushed to Parquet**

```python
import duckdb, tempfile
import polars as pl
from pathlib import Path

with tempfile.TemporaryDirectory() as folder:
    path = (Path(folder) / "t.parquet").as_posix()
    pl.DataFrame({"id": range(100_000), "city": ["Porto", "Faro"] * 50_000, "x": range(100_000)}).write_parquet(path)
    lazy = pl.scan_parquet(path).filter(pl.col("id") < 10).select("city")
    plan = lazy.explain()
    print(lazy.collect().height, "PROJECT" in plan, "SELECTION" in plan)
    print(duckdb.sql(f"SELECT COUNT(*) FROM read_parquet('{path}') WHERE id < 10").fetchall()[0][0])
```

**Output:** 10 True True, then 10. The plan shows the projection and the selection at the scan.

## AWS and GCP

| Use | AWS | GCP |
|---|---|---|
| Local analysis of cloud files | S3 | Cloud Storage |
| Serverless alternative | Athena | BigQuery |
| Package a small job | Lambda or ECS | Cloud Run |

## Examples

**Polars lazy query**

```python
import polars as pl

df = pl.DataFrame({"city": ["Porto", "Porto", "Lisbon"], "total": [50, 30, 20]})
result = (
    df.lazy()
    .filter(pl.col("total") >= 20)
    .group_by("city")
    .agg(pl.col("total").sum().alias("revenue"))
    .sort("city")
    .collect()
)
print(result.to_dicts())
```

**Output:** Lisbon 20, Porto 80

**Polars window**

```python
import polars as pl

df = pl.DataFrame({"city": ["P", "P", "L"], "total": [10, 20, 5]})
result = df.with_columns(pl.col("total").sum().over("city").alias("city_total"))
print(result["city_total"].to_list())
```

**Output:** [30, 30, 5]

**DuckDB with Arrow input**

```python
import duckdb
import pyarrow as pa

orders = pa.table({"city": ["Porto", "Porto", "Lisbon"], "total": [50, 30, 20]})
with duckdb.connect() as db:
    db.register("orders", orders)
    query = "SELECT city, SUM(total) AS revenue FROM orders GROUP BY city ORDER BY city"
    print(db.execute(query).fetchall())
```

**Output:** [('Lisbon', 20), ('Porto', 80)]

**DuckDB over Parquet**

```python
import duckdb, tempfile
import pyarrow as pa
import pyarrow.parquet as pq
from pathlib import Path

with tempfile.TemporaryDirectory() as folder:
    path = Path(folder) / "orders.parquet"
    pq.write_table(pa.table({"id": [1, 2], "total": [20, 80]}), path)
    with duckdb.connect() as db:
        print(db.execute("SELECT id FROM read_parquet(?) WHERE total > 50", [str(path)]).fetchall())
```

**Output:** [(2,)]

**DuckDB QUALIFY**

```python
import duckdb

with duckdb.connect() as db:
    db.execute("CREATE TABLE sales (city VARCHAR, amount INTEGER)")
    db.execute("INSERT INTO sales VALUES ('Porto', 10), ('Porto', 30), ('Lisbon', 20)")
    query = "SELECT * FROM sales QUALIFY ROW_NUMBER() OVER (PARTITION BY city ORDER BY amount DESC) = 1 ORDER BY city"
    print(db.execute(query).fetchall())
```

**Output:** Lisbon 20, Porto 30

**Convert between Arrow, pandas and Polars**

```python
import polars as pl
import pyarrow as pa

table = pa.table({"id": [1, 2], "city": ["Porto", "Lisbon"]})
print(table.to_pandas().shape, pl.from_arrow(table).shape)
```

**Output:** (2, 2) (2, 2)

## Common Pitfalls

- Collecting a lazy plan too early
- Assuming every conversion is zero-copy
- Trusting one benchmark for every workload
- Using a local engine when shared access or distributed recovery is required

## Interview Questions

**1. When would you use DuckDB?**

For local or embedded SQL analytics without operating a server.

**2. Why does lazy execution help?**

The optimizer can combine work and push filters and columns toward the source.

**3. What is Arrow?**

A language-independent columnar memory format and related ecosystem.

## Interview Answers in Depth

**When would you use DuckDB or Polars instead of Spark?**

**Strong answer:** When the data fits one machine's disk and time budget, which today includes hundreds of gigabytes. They avoid cluster start, shuffles and operations. I choose Spark when data, concurrency, streaming or platform integration exceed one node. I decide with a test on real data.

**Trap:** dismissing single-node tools as toys.

**What is Apache Arrow?**

**Strong answer:** A standard columnar memory format with libraries for many languages. It enables fast vectorized work and cheap exchange between systems. Parquet is the storage counterpart on disk.

**How do you migrate a pandas job to Polars safely?**

**Strong answer:** I fix tests first, with golden outputs including nulls, ties and empty cases. I rewrite with lazy expressions and no Python lambdas, compare schemas and values, watch index-dependent logic and null handling, then measure time and memory.

## Links

- pandas Essentials
- Row vs Columnar Storage
