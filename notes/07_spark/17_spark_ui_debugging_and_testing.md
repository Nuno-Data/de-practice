# Spark UI, Debugging and Testing

## Summary

Use the Spark UI to find the **slow stage and cause**, and use small deterministic tests to protect transformation rules.

## Key Concepts

| UI area | Look for |
|---|---|
| Jobs | Failed or repeated actions |
| Stages | Task skew, spill and shuffle |
| SQL | Plans, joins and scan metrics |
| Storage | Cached data |
| Executors | Failures, memory and garbage collection |
| Streaming | Input, processing rate and state |

- The Spark UI normally starts at port 4040 for a local application
- A history server can show completed applications when event logs are enabled

## Deep Dive

**Debugging is answering where, then why**

People jump to why: maybe it is memory, maybe the cluster. The UI lets you answer where first. Which query, which stage, which operator, which task? Only after locating it does a cause become testable. A disciplined sequence beats experience with random settings.

**A route through the UI**

1. SQL tab: which query is slow, and which node has the most time, rows or bytes
1. Jobs and stages: which stage dominates
1. Stage page: distribution of task time, input, shuffle, spill and GC
1. Executors: failures, lost nodes, memory, uneven work
1. Storage: what is cached, and how much of it
1. Environment: the configuration that was really used

The event timeline on the stage page shows at a glance whether tasks wait, compute or shuffle, and whether one long bar sticks out.

**Patterns and what they mean**

| Pattern | Diagnosis |
|---|---|
| One very long task | Skew or one bad node |
| All tasks slow, high GC | Memory pressure |
| Thousands of tiny tasks | Too many partitions or small files |
| Few tasks, many idle cores | Too few partitions or unsplittable input |
| Long gap between jobs | Driver work: planning, listing, collect |
| Repeated stage attempts | Lost executors, fetch failures |
| Rows explode at a join | Duplicate keys |
| Large spill | Partitions too big |

**The gap nobody looks at**

If the timeline shows minutes in which no task is running, the driver is busy or waiting. It may be listing 500,000 files, optimizing a huge plan, collecting results, or committing output by renaming files. Adding executors cannot help. This observation alone often impresses interviewers.

**Read the right error**

The last message, such as job aborted due to stage failure, is only a summary. Find the first failure in the executor log, and the cause at the bottom of the chain. In PySpark, the Python traceback is usually inside a longer JVM one. For a killed container, the reason may be only in the cluster manager's log.

**Reproduce small**

Take the failing partition or key, save it as a tiny dataset, and run it locally. If it passes with small data, the cause is size or skew. If it fails, you have a unit test. Use explicit seeds and dates, so that the problem is stable.

**Testing: what and how**

Unit tests: DataFrame in, DataFrame out, with five rows that include nulls, duplicates, boundary values and an empty case. Compare schema and content, ignoring order unless order is part of the contract. Use several partitions, because code that depends on one partition passes locally and fails on a cluster. Contract tests: expected input schema and keys. Integration tests: real storage and table format with a small dataset. Regression tests: a saved input with a known answer. Data tests in production: counts, uniqueness, ranges and reconciliation.

Starting a Spark session takes seconds, so share one per test run, with few shuffle partitions and no UI. Put logic that needs no Spark into plain functions that test in milliseconds.

**Testing streaming**

Use a memory or file source and process available data, then check the sink. Control event times explicitly. Test late data, duplicates, and a restart from the checkpoint. Many streaming bugs appear only at restart.

**Logging that helps at night**

Log the run ID, the input versions or offsets, row counts at important steps, the output location and the version of the code. Be careful with counts: each may trigger a job. Use metrics from the write or observe to collect them during the main job. Never log full records with personal data.

**Performance tests**

A change that looks harmless can add a shuffle. For critical jobs, keep the plan or key metrics, such as the number of exchanges, bytes read and duration on a fixed dataset, and compare in CI or after release. Compare like with like: the same data, a similar cluster and no cache advantage.

**After the fix**

Write down the symptom, evidence, cause, fix and how you verified it. Add a test or alert. A team that records incidents stops solving the same one every quarter.

**Catch an accidental multiplication in a test**

```python
def enrich(orders, customers):
    return orders.join(customers, "customer_id", "left")

orders = spark.createDataFrame([(1, 7), (2, 8)], ["order_id", "customer_id"])
good = spark.createDataFrame([(7, "Ana"), (8, "Rui")], ["customer_id", "name"])
bad = good.union(spark.createDataFrame([(7, "Ana B")], ["customer_id", "name"]))
print(enrich(orders, good).count() == orders.count(), enrich(orders, bad).count() == orders.count())
```

**Output:** True False. A row-count check finds the duplicate customer.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Spark history | EMR, Glue Spark UI | Managed Service for Apache Spark history server |
| Logs | CloudWatch, S3 | Cloud Logging, Cloud Storage |
| Test environment | Dedicated test account or resources | Dedicated test project |

## Examples

**Test a pure DataFrame transformation**

```python
def assert_same(left, right):
    assert left.dtypes == right.dtypes
    assert left.exceptAll(right).isEmpty()
    assert right.exceptAll(left).isEmpty()

def transform(df):
    return df.where("total >= 0").select("id", F.upper(F.trim("city")).alias("city"))

source = spark.createDataFrame([(1, " Porto ", 20), (2, "Lisbon", -1)], ["id", "city", "total"])
expected = spark.createDataFrame([(1, "PORTO")], ["id", "city"])
assert_same(transform(source), expected)
print("passed")
```

**Output:** passed. Spark also has assertDataFrameEqual, but it failed with Spark 4.3.0 and pandas 3.1.2 when tested.

**Check data quality in one aggregation**

```python
df = spark.createDataFrame([(1, 20), (2, None), (2, 30)], "id INT, total INT")
row = df.agg(
    F.count("*").alias("rows"),
    F.countDistinct("id").alias("ids"),
    F.sum(F.col("total").isNull().cast("int")).alias("nulls"),
).first()
print(tuple(row))
```

**Output:** (3, 2, 1)

**Identify a bad record safely**

```python
raw = spark.createDataFrame([("1",), ("bad",)], ["value"])
parsed = raw.withColumn("number", F.expr("try_cast(value AS INT)"))
print([row["value"] for row in parsed.where("number IS NULL AND value IS NOT NULL").collect()])
```

**Output:** ['bad']

**Show a formatted plan**

```text
df.explain("formatted")
```

**A pytest Spark fixture**

```text
import pytest
from pyspark.sql import SparkSession

@pytest.fixture(scope="session")
def spark():
    session = SparkSession.builder.master("local[2]").appName("tests").getOrCreate()
    yield session
    session.stop()
```

**Debugging checklist**

1. Find the failed or slow stage
1. Compare median and maximum tasks
1. Check input, shuffle, spill and garbage collection
1. Read the first useful error and executor logs
1. Reproduce with a small sample
1. Change one thing and compare

## Common Pitfalls

- Reading only the final driver error
- Testing with one partition and no nulls
- Comparing rows in an unspecified order
- Logging complete sensitive records

## Interview Questions

**1. How do you debug a slow Spark job?**

Find the dominant stage, inspect its plan and tasks, form a cause, then test one change.

**2. How do you test a transformation?**

Use small DataFrames, explicit schemas, edge cases and exact comparisons.

**3. Where do you see skew?**

In stage task sizes and durations, especially median versus maximum.

## Interview Answers in Depth

**How do you debug a slow Spark job?**

**Strong answer:** I locate before explaining. From the SQL tab I find the dominant query and node, then the stage, and compare median and maximum task metrics. I look at shuffle, spill, GC, failures and gaps where the driver works. I form one hypothesis, change one thing, verify the same result, and measure again. Finally I add monitoring or a test.

**Follow-up: no tasks are running but the job is not finished?** The driver is probably listing files, planning, collecting or committing.

**Trap:** listing configuration settings.

**How do you test PySpark code?**

**Strong answer:** I write transformations as functions, test them with small explicit DataFrames, including nulls, duplicates and empty input, and compare schema and rows without depending on order. I share one session. I add integration tests for storage and table formats, and data-quality checks in production. For streaming I test late data and restarts.

**A job succeeded but the numbers are wrong. What now?**

**Strong answer:** I stop or flag publication if it affects users, and determine the extent. I compare counts and totals layer by layer to find where they diverge, checking joins, filters, duplicates, late data and recent changes. I fix, backfill in a controlled way, reconcile, and communicate. Then I add the test that would have caught it.

## Links

- Testing with pytest
- Finding Bottlenecks
