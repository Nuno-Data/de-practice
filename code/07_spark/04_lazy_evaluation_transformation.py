# Lazy Evaluation: Transformations and Actions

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


# Repeated execution made visible
counter = spark.sparkContext.accumulator(0)
def tracked(value):
    counter.add(1)
    return value

data = spark.sparkContext.parallelize(range(10), 2).map(tracked)
data.count()
data.sum()
print(counter.value)
cached = spark.sparkContext.parallelize(range(10), 2).map(tracked).cache()
cached.count()
cached.sum()
print(counter.value - 20)
cached.unpersist()
# Output: 20 calls without caching, for two actions. Then 10 with caching.

# Build, then run
df = spark.range(10)
even = df.where(F.col("id") % 2 == 0).select((F.col("id") * 10).alias("value"))
print([row["value"] for row in even.collect()])
# Output: [0, 20, 40, 60, 80]

# Prove that a transformation is delayed
calls = spark.sparkContext.accumulator(0)
def track(value):
    calls.add(1)
    return value

delayed = spark.sparkContext.parallelize([1, 2, 3]).map(track)
print(calls.value)
delayed.count()
print(calls.value)
# Output: 0, then 3. Accumulators can be counted again when tasks are retried.

# Inspect the optimized filter
df = spark.range(100).where("id >= 20").where("id < 30")
print(df.count(), "Filter" in df._jdf.queryExecution().optimizedPlan().toString())
# Output: 10 True. Use df.explain("formatted") in normal work.

# Limit what returns to the driver
print([row["id"] for row in spark.range(1_000_000).take(3)])
# Output: [0, 1, 2]

spark.stop()
