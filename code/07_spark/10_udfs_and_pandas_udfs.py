# UDFs and Pandas UDFs

import os
os.environ.setdefault("SPARK_LOCAL_IP", "127.0.0.1")
from pyspark.sql import SparkSession, Window, functions as F

spark = (
    SparkSession.builder.appName("notes").master("local[2]")
    .config("spark.sql.shuffle.partitions", "2")
    .config("spark.sql.session.timeZone", "UTC")
    .getOrCreate()
)
spark.sparkContext.setLogLevel("ERROR")


# The wall, visible in the plan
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
# Output: True True False. Same answer, but only the built-in filter reaches the file reader.

# Built-in expression
df = spark.createDataFrame([(" Porto ",), (None,)], "city STRING")
print([row["clean"] for row in df.select(F.upper(F.trim("city")).alias("clean")).collect()])
# Output: ['PORTO', None]

# Python UDF
from pyspark.sql.types import StringType

@F.udf(returnType=StringType())
def label(total):
    if total is None:
        return None
    return "large" if total >= 50 else "small"

df = spark.createDataFrame([(50,), (20,), (None,)], "total INT")
print([row["label"] for row in df.select(label("total").alias("label")).collect()])
# Output: ['large', 'small', None]

# The same rule with built-ins
rule = F.when(F.col("total") >= 50, "large").when(F.col("total").isNotNull(), "small")
print([row["label"] for row in df.select(rule.alias("label")).collect()])
# Output: ['large', 'small', None]

# Pandas UDF
import pandas as pd

@F.pandas_udf("double")
def add_tax(values: pd.Series) -> pd.Series:
    return values * 1.2

df = spark.createDataFrame([(10.0,), (20.0,)], ["amount"])
print([row["gross"] for row in df.select(add_tax("amount").alias("gross")).collect()])
# Output: [12.0, 24.0]

# Process grouped pandas data
def center(frame):
    frame["difference"] = frame["amount"] - frame["amount"].mean()
    return frame

df = spark.createDataFrame([("A", 10.0), ("A", 20.0), ("B", 5.0)], ["group", "amount"])
result = df.groupBy("group").applyInPandas(center, "group STRING, amount DOUBLE, difference DOUBLE")
print([tuple(row) for row in result.orderBy("group", "amount").collect()])
# Output: A has differences -5 and 5. B has 0.

spark.stop()
