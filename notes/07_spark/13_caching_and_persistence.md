# Caching and Persistence

## Summary

Caching stores computed data for reuse. It helps only when **repeated computation costs more than storing and reading the cache**.

## Key Concepts

| Method | Purpose |
|---|---|
| cache | Default storage level for the API |
| persist | Choose a storage level |
| unpersist | Release cached blocks |
| checkpoint | Save data and shorten lineage |

- Caching is lazy until an action computes it
- Cached data can be evicted and recomputed
- Filter and select before caching

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Executor cache | EMR and Glue Spark memory or disk | Managed Service for Apache Spark memory or disk |
| Durable checkpoint | S3 with a supported connector | Cloud Storage with a supported connector |

## Examples

**Cache reused data**

```python
df = spark.range(1000).where("id % 2 = 0").cache()
print(df.count(), df.agg(F.sum("id")).first()[0])
print(df.is_cached)
df.unpersist()
print(df.is_cached)
```

**Output:** 500 249500, True, False

**Choose storage**

```python
from pyspark import StorageLevel

df = spark.range(100).persist(StorageLevel.DISK_ONLY)
print(df.count(), df.storageLevel.useDisk, df.storageLevel.useMemory)
df.unpersist()
```

**Output:** 100 True False

**See cache in the plan**

```python
df = spark.range(10).cache()
df.count()
print("InMemoryTableScan" in df._jdf.queryExecution().executedPlan().toString())
df.unpersist()
```

**Output:** True

**Shorten lineage reliably**

```text
spark.sparkContext.setCheckpointDir("s3://my-bucket/checkpoints/")
checkpointed = df.checkpoint(eager=True)
```

## Common Pitfalls

- Caching data used once
- Forgetting to release it
- Caching a large unfiltered table
- Treating cache as durable storage

## Interview Questions

**1. cache or persist?**

persist allows a chosen storage level. cache uses the default.

**2. Cache or checkpoint?**

Cache aims at reuse and can be recomputed. A reliable checkpoint stores data and truncates lineage.

**3. When should you cache?**

When expensive data is reused and measurement shows a benefit.

## Links

- Lazy Evaluation: Transformations and Actions
- Memory Management and Tuning
