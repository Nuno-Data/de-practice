# Memory Management and Tuning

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


# Check active settings
for key in ["spark.memory.fraction", "spark.memory.storageFraction"]:
    print(key, spark.sparkContext.getConf().get(key, "default"))
# Output: both use their defaults in the tested setup.

# Avoid large driver results
rows = spark.range(1_000_000).orderBy(F.desc("id")).limit(3).collect()
print([row["id"] for row in rows])
# Output: [999999, 999998, 999997]

# Stream through rows with bounded driver batches
print(sum(row["id"] for row in spark.range(1000).toLocalIterator()))
# Output: 499500. Large exports should normally be written by executors.

spark.stop()
