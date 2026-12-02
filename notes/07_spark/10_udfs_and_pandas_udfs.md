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

## Links

- DataFrame Operations
- pandas Essentials
