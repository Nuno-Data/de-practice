# Partitioning, Repartition and Coalesce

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


# Compare partition counts
df = spark.range(0, 100, numPartitions=10)
print(df.repartition(20).rdd.getNumPartitions(), df.coalesce(2).rdd.getNumPartitions())
# Output: 20 2

# Inspect balance
df = spark.range(0, 10, numPartitions=3)
print(df.rdd.glom().map(len).collect())
# Output: [3, 3, 4]

# Keep equal keys together
df = spark.createDataFrame([("A", 1), ("B", 2), ("A", 3)], ["key", "value"])
located = df.repartition(4, "key").withColumn("partition", F.spark_partition_id())
print(located.where("key = 'A'").select("partition").distinct().count())
# Output: 1

# Range partition
parts = spark.range(100).repartitionByRange(4, "id").withColumn("p", F.spark_partition_id())
ranges = parts.groupBy("p").agg(F.min("id").alias("low"), F.max("id").alias("high")).orderBy("low").collect()
print(all(a["high"] < b["low"] for a, b in zip(ranges, ranges[1:])))
# Output: True

spark.stop()
