# Athena and Lake Formation

## Summary

Athena queries data in supported sources, especially S3 lakes. Lake Formation governs **table, column, row and cell access where supported**.

## Key Concepts

| Feature | Purpose |
|---|---|
| Workgroup | Separate settings and cost controls |
| CTAS | Create data from a query |
| Partition projection | Calculate supported partitions |
| Iceberg support | Managed open tables |
| LF-Tag | Tag-based data permissions |
| Data location | Governed storage path |

- Compressed columnar data can reduce scanning
- Direct S3 access can bypass intended query controls if not restricted

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Serverless SQL | Athena | BigQuery |
| Data permissions | Lake Formation | IAM and BigQuery data policies |
| Open tables | S3 Tables, Glue Iceberg | Lakehouse Iceberg |

## Examples

**Python: estimate scan reduction**

```python
csv_gb, parquet_gb, columns_read, total_columns = 100, 25, 3, 10
print(csv_gb, parquet_gb * columns_read / total_columns)
```

**Output:** 100 7.5 GB in an illustrative equal-column case

**SQL: create a columnar result in DuckDB**

```python
import duckdb, tempfile
from pathlib import Path

with tempfile.TemporaryDirectory() as folder:
    path = (Path(folder) / "result.parquet").as_posix()
    with duckdb.connect() as db:
        db.execute(f"COPY (SELECT range AS id, range % 2 AS city FROM range(100)) TO '{path}' (FORMAT parquet)")
        print(db.execute("SELECT COUNT(*) FROM read_parquet(?) WHERE city = 1", [path]).fetchone()[0])
```

**Output:** 50

**Python: tag permission (simulation)**

```python
table_tags = {"domain": "sales", "sensitivity": "internal"}
grant = {"domain": {"sales"}, "sensitivity": {"public", "internal"}}
print(all(table_tags[key] in values for key, values in grant.items()))
```

**Output:** True

**Athena: CTAS**

```text
CREATE TABLE analytics.daily_sales
WITH (format = 'PARQUET', partitioned_by = ARRAY['order_date']) AS
SELECT city, SUM(total) AS revenue, order_date
FROM analytics.orders
GROUP BY city, order_date;
```

## Common Pitfalls

- Querying large raw CSV repeatedly
- Giving broad S3 access alongside restricted tables
- Creating too many partitions

## Interview Questions

**1. How do you reduce Athena scanning?**

Use columnar compressed data, select columns, partition and materialize repeated work.

**2. What does Lake Formation do?**

Manages governed access to supported data lake resources.

**3. Athena or Redshift?**

Athena suits serverless lake queries. Redshift suits warehouse workloads, with overlap to test.

## Links

- Query Engines: Trino, Athena, Spark
- Row and Column-Level Security
