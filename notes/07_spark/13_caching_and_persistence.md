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

## Deep Dive

**A cache is a bet**

You pay now, with memory, disk and time to write the cached blocks, and hope to be repaid later by avoiding recomputation. The bet is good when the data is expensive to compute, used several times, and small enough to keep. It is bad when the data is used once, cheap to read, or so large that it pushes other things out of memory. Many slow jobs contain caches that were added hopefully and never measured.

**What cache really does**

cache marks the plan. Nothing is stored until an action runs. Then each partition computed by that action is stored on the executor that computed it. If the action was show, only the partitions needed for a few rows are cached. If you want everything cached, run an action that touches all partitions, such as count, and be sure the count is worth it.

**The plan must match**

Spark reuses cached data when a later query contains the same logical plan. Reading the same file again and applying the same filter often matches, but small differences may prevent it. Keep a reference to the cached DataFrame and build from it. In the plan, look for InMemoryTableScan. If it is missing, your cache is not used.

A subtle trap: if you cache a DataFrame and then write to the source table, the cache may be outdated or invalidated. Caches are snapshots of computation, not live views.

**Storage levels**

| Level | Meaning | Use |
|---|---|---|
| MEMORY_AND_DISK | Memory first, the rest to disk | Usual for DataFrames |
| MEMORY_ONLY | Evicted blocks are recomputed | Cheap to recompute |
| DISK_ONLY | Disk only | Large, expensive to compute |
| Serialized variants | Smaller, more CPU | Tight memory |
| Replicated variants | Two copies | Faster recovery, rarely needed |

For DataFrames, cached data is stored in a compressed columnar form, so it can be smaller than you think, and a later select of two columns reads only those.

**Memory is shared**

Storage and execution share one region. Execution, such as joins and sorts, can evict cached blocks down to a protected amount. A large cache therefore does not always break a join, but the join may evict the cache, and you recompute it without noticing. The Storage tab shows the fraction cached. If it says 40 percent, your cache is not what you think.

**When caching helps**

- The same filtered, joined result feeds several outputs
- An iterative algorithm reads the data in each round
- Interactive exploration of a moderate subset
- A source that is slow or limited, such as JDBC or an API

**When it hurts**

- A linear pipeline in which each result is used once
- Parquet that could be read with pruning: caching the full table can be slower than reading two columns
- Data larger than the cluster memory
- Forgotten unpersist calls in a long-running application

**Cache, checkpoint or write?**

A cache keeps lineage and lives with the executors. If an executor dies, lost blocks are recomputed. A reliable checkpoint writes data to durable storage and cuts lineage, so the plan becomes short and recovery simple. A local checkpoint cuts lineage but uses executor storage, so it is faster and less safe. Writing a real table is the most robust of all: it can be inspected, tested, reused by other jobs and restarted from. For expensive intermediate results in production, a table is often the better answer than a cache.

**Iterative algorithms**

In a loop, each iteration's plan includes all earlier ones. After 100 iterations, planning itself becomes slow and may overflow the stack. Cache the current result, materialize it, checkpoint every few iterations, and unpersist the previous one. Forgetting the last step fills memory.

**Cleaning up**

unpersist releases storage. By default it may return before blocks are removed. Spark also evicts the least recently used blocks, but relying on that mixes useful and useless data. In notebooks, old cached DataFrames from earlier cells are a common hidden cause of memory pressure.

**Measure the bet**

Compare total time with and without it, look at the Storage tab, and check eviction and garbage collection. If you cannot show an improvement, remove the cache. Simpler code wins ties.

**Is the bet worth it?**

```python
def worth_it(compute, write_cache, read_cache, uses):
    return compute * uses, compute + write_cache + read_cache * (uses - 1)

print(worth_it(100, 30, 10, 1), worth_it(100, 30, 10, 3))
```

**Output:** with one use the cache loses, 130 against 100. With three it wins, 150 against 300.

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

## Interview Answers in Depth

**When do you cache a DataFrame?**

**Strong answer:** When it is expensive to compute, used several times and fits. I cache after filtering and selecting, materialize it with an action that touches all partitions, confirm in the plan and the Storage tab that it is used, and unpersist it afterwards.

**Follow-up: what if it does not fit?** With MEMORY_AND_DISK it goes to disk. I check whether reading that is still better than recomputing, or write a table instead.

**Trap:** caching every intermediate DataFrame.

**Difference between cache, persist and checkpoint?**

**Strong answer:** cache uses a default storage level. persist lets me choose it. Both keep lineage and are lost with executors. checkpoint writes to reliable storage and truncates lineage, which helps long iterative plans. In production I often prefer to write a table.

**You cached a table but queries are still slow. Why?**

**Strong answer:** The cache may not be materialized, may be only partly stored, may have been evicted, or the plan may not match it. Or the bottleneck is elsewhere, for example a shuffle. I check InMemoryTableScan and the Storage tab, then the stage times.

## Links

- Lazy Evaluation: Transformations and Actions
- Memory Management and Tuning
