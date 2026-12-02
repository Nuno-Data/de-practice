# Caching and Persistence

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


# Cache reused data
df = spark.range(1000).where("id % 2 = 0").cache()
print(df.count(), df.agg(F.sum("id")).first()[0])
print(df.is_cached)
df.unpersist()
print(df.is_cached)
# Output: 500 249500, True, False

# Choose storage
from pyspark import StorageLevel

df = spark.range(100).persist(StorageLevel.DISK_ONLY)
print(df.count(), df.storageLevel.useDisk, df.storageLevel.useMemory)
df.unpersist()
# Output: 100 True False

# See cache in the plan
df = spark.range(10).cache()
df.count()
print("InMemoryTableScan" in df._jdf.queryExecution().executedPlan().toString())
df.unpersist()
# Output: True

spark.stop()
