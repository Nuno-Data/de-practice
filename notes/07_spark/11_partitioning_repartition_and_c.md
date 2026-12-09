# Partitioning, Repartition and Coalesce

## Summary

Partitions divide data into units of parallel work. **Repartition** usually shuffles to change or balance partitions, while **coalesce** usually reduces them with less movement.

## Key Concepts

| Operation | Effect |
|---|---|
| repartition(n) | Shuffle into n partitions |
| repartition(key) | Hash by key |
| repartitionByRange | Partition by ordered ranges |
| coalesce(n) | Reduce partitions without a full shuffle |
| partitionBy on write | Create output directories |

- In-memory partitions and output directories are different
- Ideal partition size depends on data and workload
- AQE can combine small shuffle partitions

## Deep Dive

**Partition means three different things**

People say partition and mean: a piece of a DataFrame in memory, which becomes one task. A shuffle partition, which is how many pieces exist after a shuffle. Or a directory on disk, such as date=2026-01-01. They are related but independent. A DataFrame with 8 in-memory partitions can write 365 directories, and a table with 365 directories can be read into 40 partitions. Half of the confusion in Spark discussions disappears when you say which one you mean.

**The right size is about work, not number**

A partition should be small enough to fit comfortably in the memory of one task, and large enough to justify the overhead of starting it. 100 to 200 MB of input is a common starting point. After a shuffle, rows are decompressed and may be larger. If tasks spill, use more partitions. If tasks take under a second, use fewer. A partition count that is perfect today is wrong when the data triples, so prefer adaptive execution and sizes over fixed numbers.

**Calculate it**

A stage will shuffle 300 GB. With a target of 200 MB per partition you need 1,500 partitions. With 100 cores, that is 15 waves. With the default of 200 partitions, each would be 1.5 GB, and tasks would spill or fail. With 20,000 partitions, each would be 15 MB, and the overhead of tasks and shuffle files would dominate. Being able to do this estimate aloud is a strong interview skill.

**repartition**

repartition(n) shuffles rows evenly, in a round-robin way. repartition("customer_id") shuffles by hash of the key, so equal keys meet, but balance depends on the keys. repartitionByRange sorts ranges into partitions, which is good before a sorted write, and it samples the data first. A full shuffle costs network and disk, so each repartition must earn its cost, for example by avoiding a later shuffle or producing better files.

**coalesce and its trap**

coalesce(n) merges existing partitions without a shuffle. It is cheap. But it is also part of the same stage as the work before it. If you write heavy_transformation().coalesce(1).write, the heavy transformation itself runs with one task. repartition(1) would keep the heavy work parallel and only then move the result to one task. This is one of the most useful facts to know. Use coalesce to reduce moderately, such as 1,000 to 200 after a selective filter.

**After a filter, partitions may be nearly empty**

Filtering 99 percent of the rows leaves the same number of partitions, mostly empty. The next write creates thousands of tiny files. That is a good moment to coalesce, or for AQE to combine after a shuffle.

**Disk partitioning**

Directories let the engine skip data when the filter is on the partition column. Choose columns used in filters, with moderate cardinality and enough data per value. Date is typical. Customer ID is not. A rule of thumb is that each directory should hold at least several hundred megabytes. A table of 10 GB partitioned by day for five years has about 5 MB per day, which is too small: month would be better, or no partitioning, with sorting or clustering.

Partitioning by two columns multiplies: 365 days times 50 countries is 18,250 directories per year. Open table formats and clustering features often make deep directory partitioning unnecessary.

**Pre-partitioning to save shuffles**

If you repartition by customer_id once, and then do a window, an aggregation and a join all by customer_id, Spark can reuse the arrangement and avoid shuffling again. Order your pipeline so that operations on the same key follow each other. Check that Exchange nodes really disappear from the plan.

**Controlling output files**

For one file of about 256 MB each, compute the number from the size, or set a maximum number of records per file. For partitioned output, combine repartition by the partition column with an additional expression to split large days. Writing a single file for convenience of a consumer is a legitimate need for small outputs. For large ones, give the consumer a folder.

**Do not over-tune**

With AQE enabled, set a generous number of shuffle partitions and let Spark merge small ones. Manual numbers are then needed mostly for inputs, outputs and special cases. Tuning every stage by hand creates a job that nobody dares to change.

**coalesce before or after heavy work**

```python
tasks, seconds, cores = 100, 10, 20
parallel_then_one = (tasks / cores) * seconds
coalesced_to_one = tasks * seconds
print(parallel_then_one, coalesced_to_one)
```

**Output:** 50 seconds with the work in parallel, and 1000 when coalesce(1) forces the whole stage into one task.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Partitioned files | S3 | Cloud Storage |
| Partition metadata | Glue Data Catalog | Lakehouse runtime catalog |
| File compaction | Iceberg maintenance, EMR or Glue jobs | Iceberg maintenance or Spark jobs |

## Examples

**Compare partition counts**

```python
df = spark.range(0, 100, numPartitions=10)
print(df.repartition(20).rdd.getNumPartitions(), df.coalesce(2).rdd.getNumPartitions())
```

**Output:** 20 2

**Inspect balance**

```python
df = spark.range(0, 10, numPartitions=3)
print(df.rdd.glom().map(len).collect())
```

**Output:** [3, 3, 4]

**Keep equal keys together**

```python
df = spark.createDataFrame([("A", 1), ("B", 2), ("A", 3)], ["key", "value"])
located = df.repartition(4, "key").withColumn("partition", F.spark_partition_id())
print(located.where("key = 'A'").select("partition").distinct().count())
```

**Output:** 1

**Range partition**

```python
parts = spark.range(100).repartitionByRange(4, "id").withColumn("p", F.spark_partition_id())
ranges = parts.groupBy("p").agg(F.min("id").alias("low"), F.max("id").alias("high")).orderBy("low").collect()
print(all(a["high"] < b["low"] for a, b in zip(ranges, ranges[1:])))
```

**Output:** True

**Estimate a starting count**

```python
import math

data_bytes, target_bytes = 50 * 1024**3, 128 * 1024**2
print(math.ceil(data_bytes / target_bytes))
```

**Output:** 400. This is only a starting point, so measure task size and time.

**Write directories**

```text
df.repartition("order_date").write.partitionBy("order_date").mode("append").parquet("orders/")
```

## Common Pitfalls

- Coalescing to one partition for large data
- Partitioning output by a high-cardinality key
- Confusing task parallelism with file layout
- Choosing a fixed number and never measuring

## Interview Questions

**1. repartition or coalesce?**

repartition redistributes data. coalesce reduces partitions with less movement.

**2. What is partitionBy on write?**

It organizes output into directories by values.

**3. How do you choose partition count?**

Consider data size, task time, memory, skew and cluster cores, then measure.

## Interview Answers in Depth

**What is the difference between repartition and coalesce?**

**Strong answer:** repartition does a full shuffle and can increase or decrease partitions, optionally by key. coalesce merges partitions without a shuffle and is used to reduce them. But because it does not create a stage boundary, it can reduce the parallelism of the upstream work, so coalesce(1) after heavy computation is dangerous.

**Trap:** saying coalesce is always better because it avoids a shuffle.

**How do you decide the number of shuffle partitions?**

**Strong answer:** From data size and a target size, such as 300 GB divided by 200 MB is 1,500, then I check cores, spill and task time. With AQE I start higher and let it coalesce. I look at the actual distribution, because skew cannot be fixed by the count.

**How would you partition a 5 TB event table on disk?**

**Strong answer:** By event date if queries filter on time, checking that each day is large enough. I avoid high-cardinality columns, and I sort or cluster by a second common filter such as customer. With a table format I prefer hidden partitioning or clustering, so it can evolve.

## Links

- Partitioning and Sharding
- The Small Files Problem and Compaction
