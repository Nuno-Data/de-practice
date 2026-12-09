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

## Deep Dive

**Most Spark time is decided before the first join**

If the input layout is good, Spark reads a fraction of the data in balanced tasks. If it is bad, no tuning later will save the job. Reading and writing are therefore design questions, not boilerplate.

**How a read becomes tasks**

The driver lists files, which for thousands of folders on object storage can itself take minutes. It then packs file pieces into partitions of about 128 MB by default, adding an assumed opening cost per file so that many tiny files are grouped. Splittable formats, such as Parquet, ORC, uncompressed CSV or bzip2, can be divided. A plain gzip file cannot. One huge gzip CSV is the most common cause of a first stage with a single task.

**Why Parquet wins**

A Parquet file has row groups, and within each, separate column chunks with statistics such as minimum and maximum. Spark can skip columns it does not need, and row groups whose statistics prove that no row matches. For this to help, data must be clustered: if every row group contains all dates, the minimum and maximum exclude nothing. Sorting within files by a commonly filtered column can reduce reading dramatically. Check PushedFilters and the number of files and rows read in the plan, and do not assume.

**Schema: inference, merging and evolution**

Give CSV and JSON an explicit schema. For Parquet, the schema is in the files, but they may disagree after a change. mergeSchema reads all footers to combine them, which is slow on large tables. Table formats solve this better by keeping a schema in metadata.

**Corrupt and unexpected records**

PERMISSIVE keeps the row and puts nulls in bad fields, so errors can silently become nulls. DROPMALFORMED removes rows silently. FAILFAST stops. For pipelines, prefer PERMISSIVE with a column that stores the corrupt record, count it, quarantine it, and fail above a threshold. Silent nulls are worse than a failed job.

**How a write really happens**

Each task writes its own file, or one per output partition value it contains. So 200 tasks and 365 dates can produce up to 73,000 files. Repartitioning by the date before writing with partitionBy makes each date's rows meet in one task, but then a large date is one large file and one slow task. Adding a second expression, such as a random bucket or a secondary key, splits large dates into several files. Table formats offer optimized writes and compaction that handle much of this.

**Commit protocols: why a failed write can leave a mess**

Tasks write temporary files, and a commit step makes them final. On a file system, rename is cheap and nearly atomic. On object storage, rename is copy and delete, so it is slow and not atomic for a directory. Special committers reduce the problem, and table formats remove it, by making a new version visible through one metadata commit. Plain Parquet directories do not give readers isolation from writers.

**Overwrite is dangerous**

With partitioned output, the default overwrite mode of file sources replaces the whole path, unless dynamic partition overwrite is enabled, in which case only partitions present in the data are replaced. Many people have deleted years of data while reprocessing one day. Also never overwrite the path you are reading from in the same job: laziness means that the read may happen after the delete.

**JDBC: the one-connection surprise**

Without partitioning options, a JDBC read uses one connection and one task. With partitionColumn, lower and upper bounds and numPartitions, Spark opens several queries. The bounds only decide how ranges are cut, they do not filter. Rows below the lower bound go to the first partition and above the upper bound to the last. If the column is skewed, so are the tasks. And 100 partitions mean 100 connections to a database that may allow 200. Choose the number by what the source can bear, not by your cluster.

The fetch size matters too: too small means many round trips, too large means memory. Push filters and column selection into the query, so the database sends less.

**Idempotent output**

Tasks and jobs will be retried. Appending twice duplicates data. Safer patterns: replace a partition, MERGE by key in a table format, or write to a new path and publish it with a single pointer change. For external systems, use a staging table and one transaction at the end.

**Count the files before you create them**

```python
tasks, dates = 200, 365
print(tasks * dates)
rows_mb_per_date, target_mb = 2_000, 256
print(-(-rows_mb_per_date // target_mb) * dates)
```

**Output:** up to 73000 files without care, compared with about 2920 files near the target size.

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

## Interview Answers in Depth

**Your Spark job writes thousands of tiny files. Why, and how do you fix it?**

**Strong answer:** Each task writes a file per output partition it holds, so the number of files can be tasks times partitions. I repartition by the partition column, with an extra key when a partition is large, and target a useful size, such as 128 MB to 1 GB depending on the engine. With Delta or Iceberg I also use optimized writes and compaction. I avoid coalesce(1), which forces one task to write everything.

**Trap:** coalesce(1) as the solution.

**How do you read a 500 GB table from PostgreSQL into Spark safely?**

**Strong answer:** Not as one query from the primary. I read from a replica if its lag is acceptable, partition by an evenly distributed indexed column, limit parallel connections, select only needed columns, and take a consistent snapshot if the data changes. For regular loads I prefer CDC or incremental extraction. For a one-time load, a database export to files may be faster.

**Follow-up: what do lowerBound and upperBound do?** They only define the partition stride. They do not filter rows.

**How do you make a Spark write safe to rerun?**

**Strong answer:** I define the unit of output, such as a date, and replace exactly that unit, or merge by key in a transactional table. I avoid blind append. I validate the output before publishing, and I make sure overwrite settings affect only the intended partitions.

## Links

- Open Table Formats Overview
- File Formats: CSV, JSON, Avro, Parquet, ORC
