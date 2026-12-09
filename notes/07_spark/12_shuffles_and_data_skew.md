# Shuffles and Data Skew

## Summary

A shuffle redistributes data by writing, transferring and reading blocks. **Skew** sends much more work to some partitions, leaving a few slow tasks.

## Key Concepts

| Problem | Possible response |
|---|---|
| Too much data | Filter and select earlier |
| Large join | Broadcast a suitable small side |
| Skewed join | AQE, isolate or salt hot keys |
| Small shuffle partitions | AQE coalescing |
| Spill | Reduce data or adjust memory and partitions |

- Combine values before shuffling when possible
- Task median and maximum help reveal skew
- Salting adds work and needs matching salted keys

## Deep Dive

**What physically happens in a shuffle**

Each map task takes its rows, decides the target partition for each by hashing the key, and writes them, grouped by target, to local disk. Then each reduce task asks every map output for its piece, over the network, and merges them. With 1,000 map and 1,000 reduce tasks, there are a million small pieces to find and transfer. Serialization, compression, disk writes, network, deserialization and sorting are all involved. That is why a shuffle dominates many jobs.

**Reduce the bytes before you move them**

The cheapest shuffle is the one that moves less. Select only needed columns before a join or groupBy. Filter early. Aggregate early. Replace long strings by IDs. A wide row with 100 columns that is shuffled to compute a count of one is common in real code, because someone wrote select("*") at the top.

**Combine before the shuffle**

For sum, count, min and max, Spark aggregates inside each map task first. If a partition of a million rows contains 50 cities, it sends 50 partial results. This makes many aggregations cheap. It does not help when almost every row has its own key, as in counting by user ID, nor for exact distinct counts and collect_list, which need all values.

**Skew: when hashing cannot help**

Hashing spreads keys evenly, not rows. If one key has most rows, its partition is large, whatever the hash or the number of partitions. Doubling executors changes nothing. Typical causes are null or default values, one giant customer, bots, a popular product, or a date such as 1900-01-01. First ask whether these rows belong in the result at all.

**Recognize it in the UI**

Median task 8 seconds, maximum 25 minutes. Median shuffle read 40 MB, maximum 60 GB. The stage stays at 199 of 200 for a long time. Spill only on one task. Contrast with a generally slow stage: all tasks are equally slow, which means too little parallelism, heavy computation or a slow source.

**Remedies in order**

| Remedy | Works when |
|---|---|
| Filter meaningless keys | Nulls, tests, bots |
| Broadcast the other side | It is small enough |
| AQE skew join | Join, detected, supported type |
| Pre-aggregate | Aggregation on the hot key |
| Handle hot keys separately | Few known hot keys |
| Two-step aggregation with salt | Aggregations that can be combined |
| Salt the join | Large join, last resort |

**Two-step aggregation**

Add a random bucket, aggregate by key and bucket, then aggregate by key. The first step spreads a hot key over many tasks, the second combines few partial results. It only works for aggregations that can be merged, such as sum, count, min and max. For an average, keep sum and count. For a distinct count, the first step must group by the value itself.

Since Spark already combines partially on the map side, salting a simple sum often gives little. It helps when the partial step is ineffective.

**Spill is a symptom**

When a sort, join or aggregation does not fit in memory, Spark writes parts to disk and merges them. Spill memory in the UI is the size in memory, and spill disk is the size written after compression. Some spill is acceptable. Heavy spill means that partitions are too large or skewed. More partitions are usually better than more memory.

**Fetch failures**

If an executor that holds shuffle files disappears, reducers fail to fetch, and Spark reruns the map tasks that produced the lost files. Frequent fetch failures are usually caused by executors being killed for memory, by preemptible machines or by overloaded disks. Fix the cause. An external shuffle service or decommissioning support can preserve shuffle data.

**Small shuffle files**

Map tasks times reduce tasks gives the number of blocks. 10,000 by 10,000 is 100 million. The metadata alone can overload the driver. This is the reason not to use an extreme number of partitions.

**Design away repeated shuffles**

If three steps use the same key, arrange them consecutively. If the same large join is needed daily, store the data bucketed or clustered, or maintain the joined table incrementally. The biggest improvement is frequently architectural: not recomputing what did not change.

**Average is not distribution**

```python
tasks = [8] * 199 + [1500]
tasks.sort()
print(sum(tasks) / len(tasks), tasks[len(tasks) // 2], tasks[-1])
```

**Output:** the average is 15.46 seconds and the median 8, but the stage takes 1500.

## AWS and GCP

| Service | Inspect |
|---|---|
| AWS EMR | Spark UI, YARN and CloudWatch metrics |
| AWS Glue | Spark UI and job metrics |
| GCP Managed Service for Apache Spark | Spark history, Cloud Monitoring and logs |

## Examples

**Find a hot key**

```python
df = spark.createDataFrame([("big", n) for n in range(80)] + [(f"k{n}", n) for n in range(20)], ["key", "value"])
top = df.groupBy("key").count().orderBy(F.desc("count")).first()
print(top["key"], top["count"] / df.count())
```

**Output:** big 0.8

**Aggregate in two steps with salt**

```python
salted = df.withColumn("salt", F.pmod(F.xxhash64("value"), F.lit(4)))
partial = salted.groupBy("key", "salt").agg(F.sum("value").alias("partial"))
final = partial.groupBy("key").agg(F.sum("partial").alias("total"))
expected = df.where("key = 'big'").agg(F.sum("value")).first()[0]
print(final.where("key = 'big'").first()["total"] == expected)
```

**Output:** True. Spark already performs partial aggregation, so salt only when measurement supports it.

**Salt a skewed join**

```python
facts = spark.createDataFrame([("big", n) for n in range(8)], ["key", "value"])
dims = spark.createDataFrame([("big", "label")], ["key", "name"])
left = facts.withColumn("salt", F.pmod(F.xxhash64("value"), F.lit(4)))
right = dims.withColumn("salt", F.explode(F.sequence(F.lit(0), F.lit(3))))
print(left.join(right, ["key", "salt"]).count())
```

**Output:** 8

**Reduce values before moving them**

```python
pairs = spark.sparkContext.parallelize([("a", 1), ("a", 2), ("b", 3)], 2)
print(sorted(pairs.reduceByKey(lambda a, b: a + b).collect()))
```

**Output:** [('a', 3), ('b', 3)]

**Check relevant settings**

```python
for key in ["spark.sql.adaptive.enabled", "spark.sql.adaptive.skewJoin.enabled"]:
    print(key, spark.conf.get(key))
```

**Output:** both are true in the tested setup.

## Common Pitfalls

- Adding machines without fixing a hot key
- Salting only one side of an equality join
- Using groupByKey for a simple sum
- Ignoring null or default values as hot keys

## Interview Questions

**1. How do you detect skew?**

Compare task sizes and times, then inspect key counts.

**2. How do you fix it?**

Reduce data, use AQE, broadcast, isolate hot keys or salt after measuring.

**3. Why is a shuffle costly?**

It uses serialization, disk, network, memory and coordination.

## Interview Answers in Depth

**What is a shuffle and why is it expensive?**

**Strong answer:** It redistributes rows so that equal keys or ranges meet. Map tasks write partitioned files to disk, reduce tasks fetch them over the network and merge or sort. It costs serialization, disk, network and memory, and creates a stage boundary. I reduce it by filtering, selecting, pre-aggregating, broadcasting and reusing partitioning.

**How do you detect and fix data skew?**

**Strong answer:** In the UI I compare median and maximum task time and shuffle read. I confirm with a count by key. Then in order: exclude meaningless keys, broadcast, rely on AQE, pre-aggregate, isolate hot keys, salt. I verify the results are the same and that the stage time really dropped.

**Follow-up: why not just add machines?** One key is processed by one task, so extra cores stay idle.

**Trap:** starting with salting.

**A stage spills 500 GB to disk. Good or bad?**

**Strong answer:** It is a sign that tasks have more data than memory. It prevents failure but slows the job. I check whether it is skew or uniformly large partitions, reduce columns and rows, increase the number of partitions, and only then memory.

## Links

- Partitioning and Sharding
- Spark Tuning Checklist
