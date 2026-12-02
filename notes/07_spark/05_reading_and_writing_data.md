# Reading and Writing Data

## Summary

Reliable reads define schemas and handle bad records. Reliable writes use a suitable **format, mode, partitioning and commit protocol**.

## Key Concepts

| Mode | Behavior |
|---|---|
| errorifexists | Fail if output exists |
| append | Add data |
| overwrite | Replace according to the source and settings |
| ignore | Do nothing if output exists |

- Parquet supports column pruning and predicate pushdown
- A directory of Parquet files does not provide full table transactions
- Delta Lake, Iceberg and Hudi add table management

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Files | S3 | Cloud Storage |
| Catalog | Glue Data Catalog | Lakehouse runtime catalog, Dataproc Metastore where used |
| Warehouse | Redshift connector | BigQuery connector |
| Iceberg table | Glue, EMR or Athena | Lakehouse and Managed Service for Apache Spark |

## Examples

**Read Parquet with selected columns**

```python
import tempfile
import pyarrow as pa
import pyarrow.parquet as pq
from pathlib import Path

path = str(Path(tempfile.mkdtemp()) / "orders.parquet")
pq.write_table(pa.table({"id": [1, 2], "total": [20, 80], "city": ["Lisbon", "Porto"]}), path)
df = spark.read.parquet(path).where("total > 50").select("id")
print(df.collect()[0]["id"])
```

**Output:** 2

**Read CSV with a schema**

```python
import tempfile
from pathlib import Path

path = Path(tempfile.mkdtemp()) / "orders.csv"
path.write_text("id,total\n001,20.5\n002,30.0\n", encoding="utf-8")
df = spark.read.option("header", True).schema("id STRING, total DOUBLE").csv(str(path))
print([tuple(row) for row in df.orderBy("id").collect()])
```

**Output:** [('001', 20.5), ('002', 30.0)]

**Keep bad JSON records**

```python
raw = spark.createDataFrame([('{"id": 1}',), ('broken',)], ["value"])
schema = "id INT, _corrupt_record STRING"
parsed = raw.select(F.from_json(
    "value", schema, {"mode": "PERMISSIVE", "columnNameOfCorruptRecord": "_corrupt_record"}
).alias("data")).select("data.*")
print([row["_corrupt_record"] for row in parsed.collect()])
```

**Output:** [None, 'broken']

**Write partitioned Parquet**

```text
df.write.mode("overwrite").partitionBy("order_date").parquet("s3://my-bucket/orders/")
```

Check dynamic partition overwrite settings before replacing existing data.

**Read and write BigQuery (connector required)**

```text
orders = spark.read.format("bigquery").load("project.dataset.orders")
orders.write.format("bigquery").option("writeMethod", "direct").mode("append").save("project.dataset.orders_copy")
```

**Read JDBC in parallel**

```text
import os

orders = (
    spark.read.format("jdbc")
    .option("url", os.environ["JDBC_URL"])
    .option("dbtable", "orders")
    .option("partitionColumn", "id")
    .option("lowerBound", "1")
    .option("upperBound", "1000000")
    .option("numPartitions", "8")
    .load()
)
```

The bounds set partition ranges. They do not filter rows.

## Common Pitfalls

- Inferring large CSV schemas in production
- Writing too many small files
- Overwriting more data than intended
- Opening too many JDBC connections

## Interview Questions

**1. Why define a schema?**

For predictable types, earlier problem detection and no inference scan.

**2. Do JDBC bounds filter data?**

No. They determine partition ranges.

**3. Why use a table format?**

For transactions, snapshots, schema evolution and maintenance.

## Links

- Open Table Formats Overview
- File Formats: CSV, JSON, Avro, Parquet, ORC
