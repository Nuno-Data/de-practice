# Catalyst, Tungsten and Adaptive Query Execution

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


# See columns and filters disappear from the read
df = spark.range(1000).selectExpr("id", "id * 2 AS a", "id * 3 AS b", "id * 4 AS c")
q = df.where("a > 100").select("a").where("a < 110")
optimized = q._jdf.queryExecution().optimizedPlan().toString()
print(q.count(), "* 3" in optimized, "* 4" in optimized)
# Output: 4 False False. The unused columns are never computed.

# Inspect an optimized plan
df = spark.range(100).select("id", (F.col("id") * 2).alias("unused")).where("id < 5").select("id")
plan = df._jdf.queryExecution().optimizedPlan().toString()
print("unused" not in plan, df.count())
# Output: True 5. Use explain("formatted") in normal work.

# See Parquet filter pushdown
import tempfile
import pyarrow as pa
import pyarrow.parquet as pq
from pathlib import Path

path = str(Path(tempfile.mkdtemp()) / "data.parquet")
pq.write_table(pa.table({"id": list(range(100)), "text": ["x"] * 100}), path)
df = spark.read.parquet(path).where("id = 7").select("id")
plan = df._jdf.queryExecution().executedPlan().toString()
print("PushedFilters" in plan, "text" not in plan)
# Output: True True

# See adaptive execution
df = spark.range(1000).groupBy((F.col("id") % 10).alias("group")).count()
df.collect()
print("AdaptiveSparkPlan" in df._jdf.queryExecution().executedPlan().toString())
# Output: True

spark.stop()
