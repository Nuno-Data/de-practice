# Structured Streaming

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


# Use the same aggregation on batch data
events = spark.createDataFrame(
    [("2026-01-01 10:01:00", "A"), ("2026-01-01 10:04:00", "A"), ("2026-01-01 10:07:00", "B")],
    ["event_time", "key"],
).withColumn("event_time", F.to_timestamp("event_time"))
result = events.groupBy(F.window("event_time", "5 minutes"), "key").count()
rows = result.select(F.date_format("window.start", "HH:mm").alias("start"), "key", "count").orderBy("start").collect()
print([tuple(row) for row in rows])
# Output: [('10:00', 'A', 2), ('10:05', 'B', 1)]

# Build a streaming query without starting it
stream = spark.readStream.format("rate").option("rowsPerSecond", 5).load()
counts = (
    stream.withWatermark("timestamp", "10 minutes")
    .groupBy(F.window("timestamp", "5 minutes"))
    .count()
)
print(stream.isStreaming, counts.isStreaming)
# Output: True True

spark.stop()
