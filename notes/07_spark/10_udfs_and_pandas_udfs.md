# UDFs and Pandas UDFs

## Summary

A user-defined function adds custom logic. Use **built-in expressions first**, because regular Python UDFs hide logic from the optimizer and move data between processes.

## Key Concepts

| Option | Use |
|---|---|
| Built-in expression | Default choice |
| Python UDF | Custom row logic |
| Pandas UDF | Vectorized Python batches |
| mapInPandas | Iterator of DataFrames |
| JVM UDF | Custom Scala or Java logic |

- Pandas UDFs use Arrow batches
- Spark does not guarantee UDF evaluation order
- Declare return types carefully and handle nulls

## Deep Dive

**A UDF is a wall**

To the optimizer, a UDF is a box with inputs and outputs. It cannot push a filter through it, cannot know whether it returns null, cannot combine it with neighboring code, and cannot use statistics on its result. Performance advice usually mentions speed, but the bigger loss is often this lost understanding: a filter written as a UDF prevents Parquet from skipping data.

**What happens with a regular Python UDF**

For each batch of rows, the JVM serializes the input columns, sends them through a socket to a Python worker process, Python deserializes them, calls your function once per row, serializes the results, and sends them back. The calculation itself may be trivial. The transport dominates. The Python workers also use memory outside the JVM heap, which counts toward the container limit.

**Pandas UDFs: fewer, larger crossings**

A Pandas UDF receives a whole batch as a Series, using Arrow, a columnar format that both sides understand. The cost per row of crossing drops greatly, and you can use vectorized operations that run in compiled code. Newer Spark versions can also use Arrow for regular Python UDFs. But it remains a wall for the optimizer. And if inside your Pandas UDF you loop over rows in Python, you keep much of the old cost.

**Built-ins first, always**

Before writing a UDF, search the functions library: string, date, array, map, JSON, regular expressions and higher-order functions cover most needs. Conditional logic is when and otherwise. Table lookups are broadcast joins. Parsing is from_json. A surprising number of UDFs in production can be replaced by one line.

**The ladder**

| Option | Crosses to Python | Optimizer understands |
|---|---|---|
| Built-in expression | No | Yes |
| SQL UDF, where available | No | Often, as it can be inlined |
| Scala or Java UDF | No | No |
| Pandas UDF | Yes, in batches | No |
| Python UDF | Yes | No |

**Grouped functions: power with a limit**

applyInPandas gives you one pandas DataFrame per group, so you can train a model for each store or use any Python library. The whole group must fit in the memory of one Python worker. One huge group breaks it. Check group sizes first, and reduce columns before the call. The output schema must be declared, and mismatches in types or column order cause errors that are hard to read.

mapInPandas works on an iterator of batches without grouping. It suits loading a heavy model once and predicting batch by batch: create the model before the loop, so it is not reloaded for each batch.

**Nulls and types**

A Python UDF receives None for null, and many functions fail on it. If the returned Python type does not match the declared type, Spark may return null without an error. Returning a Python int for a declared string, or a numpy type, are known traps. Write tests for null, empty and unexpected types.

**Evaluation is not guaranteed**

Spark may call a UDF more than once for a row, change the order of conditions, or not call it at all. Writing where x is not null and my_udf(x) > 0 does not guarantee that the UDF sees only non-null values. Handle null inside the function. A nondeterministic UDF must be marked as such, so that the optimizer does not duplicate it.

**Calling an API inside a UDF**

It is tempting and usually wrong. A million rows become a million requests, from many executors at once, with retries that repeat them. The service blocks you, the job is slow, and results are not reproducible. Better: collect the distinct keys, call the API in controlled batches outside, or with mapInPandas and limited parallelism, store the results as a table, and join.

**Closures and serialization**

The function and everything it refers to are sent to executors. Referring to a large dictionary sends it with the tasks: use a broadcast variable. Referring to an object that cannot be serialized, such as a database connection, fails: create it inside, per partition.

**When a UDF is the right answer**

Complex domain logic with an existing tested library, machine learning inference, or an algorithm that is unreadable in expressions. Then use Pandas UDFs or a JVM UDF, isolate the logic in plain functions with unit tests, measure, and document why a built-in was not enough.

**The wall, visible in the plan**

```python
import tempfile
import pyarrow as pa
import pyarrow.parquet as pq
from pathlib import Path
from pyspark.sql.types import BooleanType

path = str(Path(tempfile.mkdtemp()) / "t.parquet")
pq.write_table(pa.table({"id": list(range(100))}), path)
big = F.udf(lambda x: x > 50, BooleanType())
a = spark.read.parquet(path).where("id > 50")
b = spark.read.parquet(path).where(big("id"))
plan = lambda df: df._jdf.queryExecution().executedPlan().toString()
print(a.count() == b.count(), "GreaterThan(id,50)" in plan(a), "GreaterThan(id,50)" in plan(b))
```

**Output:** True True False. Same answer, but only the built-in filter reaches the file reader.

## Examples

**Built-in expression**

```python
df = spark.createDataFrame([(" Porto ",), (None,)], "city STRING")
print([row["clean"] for row in df.select(F.upper(F.trim("city")).alias("clean")).collect()])
```

**Output:** ['PORTO', None]

**Python UDF**

```python
from pyspark.sql.types import StringType

@F.udf(returnType=StringType())
def label(total):
    if total is None:
        return None
    return "large" if total >= 50 else "small"

df = spark.createDataFrame([(50,), (20,), (None,)], "total INT")
print([row["label"] for row in df.select(label("total").alias("label")).collect()])
```

**Output:** ['large', 'small', None]

**The same rule with built-ins**

```python
rule = F.when(F.col("total") >= 50, "large").when(F.col("total").isNotNull(), "small")
print([row["label"] for row in df.select(rule.alias("label")).collect()])
```

**Output:** ['large', 'small', None]

**Pandas UDF**

```python
import pandas as pd

@F.pandas_udf("double")
def add_tax(values: pd.Series) -> pd.Series:
    return values * 1.2

df = spark.createDataFrame([(10.0,), (20.0,)], ["amount"])
print([row["gross"] for row in df.select(add_tax("amount").alias("gross")).collect()])
```

**Output:** [12.0, 24.0]

**Process grouped pandas data**

```python
def center(frame):
    frame["difference"] = frame["amount"] - frame["amount"].mean()
    return frame

df = spark.createDataFrame([("A", 10.0), ("A", 20.0), ("B", 5.0)], ["group", "amount"])
result = df.groupBy("group").applyInPandas(center, "group STRING, amount DOUBLE, difference DOUBLE")
print([tuple(row) for row in result.orderBy("group", "amount").collect()])
```

**Output:** A has differences -5 and 5. B has 0.

## Common Pitfalls

- Writing a UDF for an existing function
- Returning a different type from the declared one
- Loading one huge group into pandas memory
- Calling an external API row by row

## Interview Questions

**1. Why avoid Python UDFs?**

They limit optimization and add Python processing and data transfer.

**2. What is a Pandas UDF?**

A vectorized function that processes Arrow-backed batches as pandas data.

**3. How do you handle nulls?**

Define and test null behavior explicitly.

## Interview Answers in Depth

**Why are Python UDFs slow, and what do you use instead?**

**Strong answer:** Rows are serialized to a Python process and back, and the function is called per row. The optimizer also cannot see inside, so pushdown and other rules stop. I use built-in expressions first, then Pandas UDFs with vectorized code, or a JVM UDF. I measure, because the transport is often the main cost.

**Follow-up: is a Pandas UDF always better?** Not if it loops over rows or the batches are tiny. And it still blocks optimization.

**You need to call an external API for each of 10 million rows. How?**

**Strong answer:** I avoid per-row calls. I reduce to distinct inputs, use a bulk endpoint if there is one, control total concurrency and rate, make calls idempotent, cache results in a table, and join them. If it must run in Spark, I use mapInPandas with few partitions and a connection per partition.

**Trap:** a UDF with requests.get.

**How do you apply a scikit-learn model in Spark?**

**Strong answer:** With mapInPandas or an iterator Pandas UDF: load the model once per worker from a broadcast or local file, predict per batch, declare the schema. I keep feature code shared with training and check versions. Training per group uses applyInPandas if groups fit in memory.

## Links

- DataFrame Operations
- pandas Essentials
