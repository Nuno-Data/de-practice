# File Formats: CSV, JSON, Avro, Parquet, ORC

## Summary

File format affects **speed, size, compatibility and schema handling**. Text formats are easy to exchange. Avro suits record-based pipelines, while Parquet and ORC suit analytical reads.

## Key Concepts

| Format | Layout | Schema | Best for |
|---|---|---|---|
| CSV | Text rows | Not embedded | Simple exchange |
| JSON | Text, nested | Field names in data | APIs and logs |
| Avro | Binary rows | Stored in data files | Events and ingestion |
| Parquet | Binary columns | Stored in file | Analytics and data lakes |
| ORC | Binary columns | Stored in file | Analytics, especially Hive |

- **Column pruning:** read only required columns
- **Predicate pushdown:** use filters and file statistics to skip data
- **Splittable:** parts of one file can be processed in parallel
- **JSON Lines:** one JSON record per line, useful for large files

Kafka messages often store an Avro schema ID instead of the full schema.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Store files | S3 | Cloud Storage |
| Query files | Athena, Redshift Spectrum | BigQuery external tables |
| Convert formats | Glue, Athena CTAS, EMR | BigQuery, Dataflow, Managed Service for Apache Spark |
| Open table formats | Iceberg with Glue and S3 | Lakehouse (formerly BigLake) with Iceberg |

## Examples

**Convert CSV to Parquet in Python:**

```text
import pandas as pd
df = pd.read_csv("orders.csv", dtype={"postal_code": "string"})
df.to_parquet("orders.parquet", index=False)
```

pandas needs a Parquet engine such as PyArrow.

**A common pattern:** receive JSON from an API, keep the raw files, and publish cleaned data as Parquet.

**Python: protect identifiers in CSV**

```python
import csv, io

data = io.StringIO('customer_id,name\n00042,"Silva, Ana"\n')
row = next(csv.DictReader(data))
print(row["customer_id"], row["name"])
```

**Output:** 00042 Silva, Ana

**Python: read JSON Lines one record at a time**

```python
import io, json

file = io.StringIO('{"id": 1, "total": 20}\n{"id": 2, "total": 30}\n')
total = sum(json.loads(line)["total"] for line in file)
print(total)
```

**Output:** 50

**Python: read selected Parquet columns (needs PyArrow)**

```text
import pyarrow.parquet as pq

table = pq.read_table(
    "orders.parquet",
    columns=["order_id", "total"],
    filters=[("total", ">", 100)],
)
print(table.num_rows)
```

**SQL: query Parquet directly (DuckDB)**

```text
SELECT customer_id, SUM(total) AS revenue
FROM read_parquet('orders/*.parquet')
GROUP BY customer_id;
```

## Common Pitfalls

- Letting a CSV reader guess important types
- Losing leading zeros in identifiers
- Writing thousands of tiny Parquet files
- Using a columnar format for frequent single-record updates
- Assuming every reader supports the same types and compression

## Interview Questions

**1. Why is Parquet good for analytics?**

It can skip unneeded columns and data blocks, and its columns compress well.

**2. When would you use Avro instead of Parquet?**

For record-by-record exchange or events, especially with schema evolution.

**3. What are the limits of CSV?**

It has no embedded types, weak nesting, and inconsistent escaping and encoding.

**4. Are Parquet and Delta Lake the same?**

No. Parquet is a file format. Delta Lake adds a transaction log and table features over Parquet files.

## Links

- Row vs Columnar Storage
- Open Table Formats Overview
- Working with Files: CSV, JSON, Parquet
