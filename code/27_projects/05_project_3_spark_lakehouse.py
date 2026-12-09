# Project 3: Spark Lakehouse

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


# PySpark: bronze to silver with validation and deduplication
raw = spark.createDataFrame([
    ("e1", "2026-12-01 10:00:00", "PT", "mobile", "12.5"),
    ("e1", "2026-12-01 10:00:00", "PT", "mobile", "12.5"),
    ("e2", "2026-12-01 11:30:00", "DE", "web", "8.0"),
    ("e3", "not a time", "DE", "web", "5.0"),
    ("e4", "2026-12-02 09:15:00", "pt", "web", "-3.0"),
    ("e5", "2026-12-02 12:00:00", "FR", "mobile", "20.0"),
], "event_id string, ts string, country string, device string, amount string")
typed = (raw.withColumn("event_ts", F.try_to_timestamp("ts"))
    .withColumn("amount", F.col("amount").cast("double"))
    .withColumn("country", F.upper("country")))
valid_rule = F.col("event_ts").isNotNull() & (F.col("amount") >= 0)
quarantine = typed.filter(~valid_rule).withColumn("reason", F.when(F.col("event_ts").isNull(), "bad timestamp").otherwise("negative amount"))
w = Window.partitionBy("event_id").orderBy(F.col("event_ts").desc())
silver = (typed.filter(valid_rule)
    .withColumn("rn", F.row_number().over(w)).filter("rn = 1").drop("rn", "ts")
    .withColumn("event_date", F.to_date("event_ts")))
print(silver.count(), sorted((r.event_id, r.reason) for r in quarantine.collect()))
# Output: 3 [('e3', 'bad timestamp'), ('e4', 'negative amount')]. Six raw rows become three silver rows: one duplicate is removed and two invalid rows go to quarantine with a reason.

# PySpark: gold aggregates for the affected dates only
affected = [r.event_date for r in silver.select("event_date").distinct().collect()]
gold = (silver.filter(F.col("event_date").isin(affected))
    .groupBy("event_date", "country").agg(F.count("*").alias("events"), F.sum("amount").alias("revenue"))
    .orderBy("event_date", "country"))
print([(str(r.event_date), r.country, r.events, r.revenue) for r in gold.collect()])
# Output: [('2026-12-01', 'DE', 1, 8.0), ('2026-12-01', 'PT', 1, 12.5), ('2026-12-02', 'FR', 1, 20.0)]. In the real job these partitions are overwritten in the gold table (replaceWhere in Delta, overwrite of partitions in Iceberg), so reruns are safe. Writing to Delta or Iceberg was not run here.

spark.stop()
