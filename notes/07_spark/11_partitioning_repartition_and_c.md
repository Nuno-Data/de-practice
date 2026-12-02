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

## Links

- Partitioning and Sharding
- The Small Files Problem and Compaction
