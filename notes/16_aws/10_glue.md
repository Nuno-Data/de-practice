# Glue

## Summary

Glue combines a data catalog with managed data integration jobs. Treat **catalog, transformation, quality and job state** as separate responsibilities.

## Key Concepts

| Feature | Purpose |
|---|---|
| Data Catalog | Technical metadata |
| Spark job | Distributed transformation |
| Crawler | Infer metadata |
| Bookmark | Track supported processed input |
| Data Quality | Evaluate rules |
| Worker type | Compute shape |

- Inferred schemas need review
- A bookmark does not replace idempotent writes
- G workers are general purpose. R workers provide more memory

## Deep Dive

**Four things under one name**

Data Catalog (metadata for Athena, EMR, Redshift), crawlers (guess schemas), ETL jobs (Spark, Python shell, streaming, Ray in some versions), and extras: Data Quality, Workflows, Schema Registry, DataBrew. In an interview ask which part is meant.

**Crawlers, with caution**

They guess from samples. A column with numbers in a sample and letters later, a folder with one file of another structure, or partition names that look like tables give many wrong tables. Production schemas belong in code (Terraform, Iceberg DDL). Use crawlers for discovery. Partitions: projection or table formats remove the need to crawl every hour.

**Job basics**

DPU: 4 vCPU and 16 GB. Worker types G.1X, G.2X and larger, R types with more memory. Billed per second with a one-minute minimum. Autoscaling adds workers when useful. Flex execution is cheaper with spare capacity and no start guarantee: for non-urgent jobs. Python shell for small things at a fraction of a DPU. Not every job needs Spark: 200 MB of CSV on 10 workers costs money for nothing.

**DynamicFrame or DataFrame?**

DynamicFrame tolerates mixed types (choice) and works with bookmarks and connectors. DataFrame is standard, faster, portable. Read with a DynamicFrame if needed, convert early, write by format.

**Bookmarks in detail**

They remember processed files by modification time or keys for JDBC. Needs transformation_ctx and job.commit(). Traps: late file with an older timestamp, overwritten file, job failing after writing but before commit (repeat creates duplicates), JDBC key must increase. Therefore write idempotently: replace partition or MERGE. JDBC keys do not detect updates.

**JDBC reading**

By default one connection, one executor, everything else idle. Use hashfield and hashpartitions, or partitionColumn with bounds in Spark. 20 parallel queries load the source: use a replica and limit. Very common performance question.

**Small files**

groupFiles for reading many small files, Iceberg compaction (managed optimizers in the catalog) for writing.

**Network**

VPC connection with a self-referencing security group and S3 endpoint. Job starts slower by creating network interfaces.

**Iceberg in Glue**

Native format option, MERGE via Spark SQL. Set the catalog configuration and warehouse. Table optimizers for compaction, snapshot expiry and orphan files.

**Debugging**

Spark UI logs to S3, continuous logging, job metrics, observability metrics (skewness, resource use). Out of memory on the driver: too many small files or collect. On executors: skew or wide rows.

**Glue or EMR or Athena?**

Glue: serverless ETL with catalog integration. EMR: control, cost at scale, other frameworks. Athena: SQL transformations with CTAS or Iceberg MERGE. Choose SQL if it suffices.

**Cost of a job**

```python
def glue_cost(workers, dpu_per_worker, minutes, price=0.44):
    return round(workers * dpu_per_worker * max(1, minutes) / 60 * price, 3)

print(glue_cost(10, 1, 6), glue_cost(10, 1, 0.5), round(0.0625 * 6 / 60 * 0.44, 4))
```

**Output:** 0.44 0.073 0.0028. Ten workers for 6 minutes, the one-minute minimum, and a Python shell of 1/16 DPU for 6 minutes. Illustrative price.

**A bookmark by time misses a late file**

```python
files = [("a", 10), ("b", 20), ("late", 15)]
bookmark = 20
missed = [f for f, t in files if t <= bookmark and f not in {"a", "b"}]
done = {"a", "b"}
by_name = [f for f, _ in files if f not in done]
print(missed, by_name)
```

**Output:** ['late'] ['late']. A pure time rule would skip it, and a list of processed names finds it. Real bookmarks have more rules, so test yours.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Catalog | Glue Data Catalog | Lakehouse runtime catalog, Knowledge Catalog |
| Managed ETL | Glue | Dataflow, Managed Service for Apache Spark |

## Examples

**Python: bookmark idea**

```python
processed, available = {"a.json"}, ["a.json", "b.json", "c.json"]
new = [name for name in available if name not in processed]
print(new)
```

**Output:** ['b.json', 'c.json']

**Python: catch risky schema inference**

```python
values = ["00123", "00456"]
inferred = "int" if all(value.isdigit() for value in values) else "string"
print(inferred, any(len(value) > 1 and value.startswith("0") for value in values))
```

**Output:** int True. The identifier should remain text.

**SQL: quality result**

```sql
CREATE TABLE orders AS SELECT * FROM (VALUES (1, 20), (2, -5), (2, 30)) AS t(id, total);
SELECT COUNT(*) = COUNT(DISTINCT id) AS unique_ids, MIN(total) >= 0 AS valid_totals FROM orders;
```

**Result:** false, false

**Glue PySpark job**

```text
import sys
from awsglue.context import GlueContext
from awsglue.job import Job
from awsglue.utils import getResolvedOptions
from pyspark.context import SparkContext

args = getResolvedOptions(sys.argv, ["JOB_NAME"])
glue = GlueContext(SparkContext.getOrCreate())
job = Job(glue)
job.init(args["JOB_NAME"], args)
orders = glue.spark_session.read.parquet("s3://example-data/raw/orders/")
orders.dropDuplicates(["id"]).write.mode("append").parquet("s3://example-data/clean/orders/")
job.commit()
```

## Common Pitfalls

- Trusting a crawler without review
- Appending duplicates after reruns
- Choosing workers before measuring partitions and memory

## Interview Questions

**1. Catalog or crawler?**

The catalog stores metadata. A crawler discovers or updates it.

**2. What is a job bookmark?**

State that helps track processed supported input.

**3. How do you make Glue idempotent?**

Use stable keys, partition replacement or table upserts and checked publication.

## Interview Answers in Depth

**How do Glue bookmarks work and what can go wrong?**

**Strong answer:** They store state per source and context so the next run reads new files or keys. Problems: missing context or commit, late or rewritten files, failure between write and commit, updates in JDBC sources. I make the sink idempotent and reconcile.

**Trap:** "bookmarks give exactly once".

**A Glue job reading from PostgreSQL uses one executor. Why?**

**Strong answer:** Unpartitioned JDBC. I partition by an indexed numeric column or hash, with limited parallelism on a replica, or use CDC or snapshot export.

**When would you not use Glue?**

**Strong answer:** Small scripts (Lambda, Python shell, ECS), pure SQL (Athena, Redshift, dbt), very large constant Spark (EMR may cost less), or special libraries.

**Follow-up: how do you control schema?** DDL in code, crawlers off in production, quality rules at the border.

## Links

- Reading and Writing Data
- Catalogs and Metastores
