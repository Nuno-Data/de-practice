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

## Links

- Partitioning and Sharding
- Spark Tuning Checklist
