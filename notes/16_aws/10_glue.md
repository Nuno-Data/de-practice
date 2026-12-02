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

## Links

- Reading and Writing Data
- Catalogs and Metastores
