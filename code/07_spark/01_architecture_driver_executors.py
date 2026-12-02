# Architecture: Driver, Executors, Cluster Manager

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


# Setup for the examples in this section
from pyspark.sql import SparkSession, Window, functions as F

spark = (
    SparkSession.builder
    .appName("notes")
    .master("local[2]")
    .config("spark.sql.shuffle.partitions", "2")
    .config("spark.sql.session.timeZone", "UTC")
    .getOrCreate()
)
print(spark.range(5).count())
# Output: 5. On a managed cluster, use its existing session and master settings.

# See how data is divided
df = spark.range(0, 8, numPartitions=4)
print(df.rdd.getNumPartitions(), df.rdd.glom().map(len).collect())
# Output: 4 [2, 2, 2, 2]

spark.stop()
