# Window Functions in Spark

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


# Compare two ways to get the latest row
df = spark.createDataFrame([(k, v, f"c{v}") for k in range(5) for v in range(4)], ["id", "version", "city"])
w = Window.partitionBy("id").orderBy(F.desc("version"))
by_window = df.withColumn("rn", F.row_number().over(w)).where("rn = 1").select("id", "city")
by_agg = df.groupBy("id").agg(F.max_by("city", "version").alias("city"))
print(by_window.exceptAll(by_agg).isEmpty() and by_agg.exceptAll(by_window).isEmpty())
print("Window" in by_window._jdf.queryExecution().executedPlan().toString(), "Window" in by_agg._jdf.queryExecution().executedPlan().toString())
# Output: True, then True False. The second gets the same answer without a window.

# Rank rows
scores = spark.createDataFrame([("Ana", 100), ("Rui", 100), ("Eva", 90)], ["name", "score"])
ordered = Window.orderBy(F.desc("score"))
result = scores.select("name", F.rank().over(ordered).alias("rank"), F.dense_rank().over(ordered).alias("dense"))
print([tuple(row) for row in result.orderBy("name").collect()])
# Output: [('Ana', 1, 1), ('Eva', 3, 2), ('Rui', 1, 1)]

# Running total and previous value
sales = spark.createDataFrame([("Porto", 1, 10), ("Porto", 2, 20), ("Lisbon", 1, 5)], ["city", "day", "amount"])
window = Window.partitionBy("city").orderBy("day")
result = sales.select(
    "city", "day",
    F.sum("amount").over(window.rowsBetween(Window.unboundedPreceding, Window.currentRow)).alias("running"),
    F.lag("amount").over(window).alias("previous"),
)
print([tuple(row) for row in result.orderBy("city", "day").collect()])
# Output: [('Lisbon', 1, 5, None), ('Porto', 1, 10, None), ('Porto', 2, 30, 10)]

# Moving average
data = spark.createDataFrame([(1, 10), (2, 20), (3, 60)], ["day", "amount"])
window = Window.orderBy("day").rowsBetween(-2, 0)
print([row["avg"] for row in data.select("day", F.avg("amount").over(window).alias("avg")).orderBy("day").collect()])
# Output: [10.0, 15.0, 30.0]

# Build sessions
clicks = spark.createDataFrame([(1, 0), (1, 10), (1, 60)], ["user", "minute"])
window = Window.partitionBy("user").orderBy("minute")
marked = clicks.withColumn("new", F.when(F.col("minute") - F.lag("minute").over(window) <= 30, 0).otherwise(1))
sessions = marked.withColumn("session", F.sum("new").over(window.rowsBetween(Window.unboundedPreceding, 0)))
print([row["session"] for row in sessions.orderBy("minute").collect()])
# Output: [1, 1, 2]

spark.stop()
