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

## Links

- pandas Essentials
- Row vs Columnar Storage
