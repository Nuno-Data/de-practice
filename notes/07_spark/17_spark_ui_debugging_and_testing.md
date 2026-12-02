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

## Links

- Testing with pytest
- Finding Bottlenecks
