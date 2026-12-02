# Jobs, Stages and Tasks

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


# Narrow work followed by a shuffle
df = spark.createDataFrame([("Porto", 50), ("Lisbon", 20), ("Porto", 30)], ["city", "total"])
filtered = df.where(F.col("total") >= 20)
result = filtered.groupBy("city").agg(F.sum("total").alias("revenue"))
print([tuple(row) for row in result.orderBy("city").collect()])
# Output: [('Lisbon', 20), ('Porto', 80)]

# Inspect partitions
numbers = spark.range(0, 10, numPartitions=5)
print(numbers.rdd.getNumPartitions())
# Output: 5. A simple scan stage for this data needs up to five tasks.

# Find an exchange in a plan
plan = result._jdf.queryExecution().executedPlan().toString()
print("Exchange" in plan)
# Output: True. Use result.explain("formatted") for normal inspection.

spark.stop()
