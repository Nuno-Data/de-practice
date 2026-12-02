# Memory Management and Tuning

## Summary

Spark memory supports execution, cached storage and application objects. Tune after identifying **where memory is used**, because adding executor memory is not always the right fix.

## Key Concepts

| Area | Used for |
|---|---|
| Execution | Joins, sorts, aggregations and shuffles |
| Storage | Cached blocks and broadcasts |
| User memory | Application objects |
| Reserved memory | Spark internals |
| Memory overhead | Native, off-heap and container needs |

- Execution and storage share unified memory
- PySpark worker memory can be outside the JVM heap
- Spill can prevent some failures but adds disk and serialization work

## AWS and GCP

| Service | Resource controls |
|---|---|
| AWS EMR | Executor, container and instance settings |
| AWS Glue | Worker type and worker count |
| GCP Managed Service for Apache Spark | Cluster workers or serverless resource settings |

## Examples

**Estimate unified memory**

```python
heap_mb, reserved_mb, fraction = 8192, 300, 0.6
print(round((heap_mb - reserved_mb) * fraction))
```

**Output:** 4735 MB with these example settings. Execution and storage share it.

**Estimate container memory**

```python
heap_mb = 8192
overhead_mb = max(384, int(heap_mb * 0.10))
print(heap_mb + overhead_mb)
```

**Output:** 9011 MB. Defaults vary by workload and Spark version, and Python may need more.

**Check active settings**

```python
for key in ["spark.memory.fraction", "spark.memory.storageFraction"]:
    print(key, spark.sparkContext.getConf().get(key, "default"))
```

**Output:** both use their defaults in the tested setup.

**Avoid large driver results**

```python
rows = spark.range(1_000_000).orderBy(F.desc("id")).limit(3).collect()
print([row["id"] for row in rows])
```

**Output:** [999999, 999998, 999997]

**Stream through rows with bounded driver batches**

```python
print(sum(row["id"] for row in spark.range(1000).toLocalIterator()))
```

**Output:** 499500. Large exports should normally be written by executors.

**Example submission**

```text
spark-submit --executor-cores 4 --executor-memory 8g --conf spark.executor.memoryOverhead=1g job.py
```

**Out-of-memory checklist**

1. Identify driver, executor, Python or container memory
1. Check recent collects, broadcasts, caches and large groups
1. Inspect task size, skew and spill
1. Reduce data or change partitioning
1. Adjust memory and measure again

## Common Pitfalls

- Increasing memory before checking skew
- Using very large executors by default
- Collecting or converting large data to pandas
- Forgetting Python and container overhead

## Interview Questions

**1. Driver or executor OOM?**

Driver issues often involve results or plans. Executor issues often involve partitions, joins, aggregation or cache.

**2. What is spill?**

Moving data from memory to disk during execution.

**3. Why can a container fail when heap has space?**

Native, off-heap, Python or other memory may exceed the container limit.

## Links

- Shuffles and Data Skew
- Spark Tuning Checklist
