# Joins and Broadcast Joins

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


# Salting keeps the result and spreads the work
facts = spark.createDataFrame([("hot", n) for n in range(90)] + [("cold", n) for n in range(10)], ["key", "v"])
dims = spark.createDataFrame([("hot", "H"), ("cold", "C")], ["key", "name"])
salted = facts.withColumn("salt", F.pmod(F.xxhash64("v"), F.lit(8)))
spread = dims.withColumn("salt", F.explode(F.sequence(F.lit(0), F.lit(7))))
print(facts.join(dims, "key").count(), salted.join(spread, ["key", "salt"]).count())
print(salted.where("key = 'hot'").select("salt").distinct().count() > 1)
# Output: 100 100, then True. The same rows result, and the hot key is spread over several groups.

# Broadcast a dimension
orders = spark.createDataFrame([(10, 1, 50), (11, 99, 20)], ["order_id", "customer_id", "total"])
customers = spark.createDataFrame([(1, "Ana")], ["customer_id", "name"])
joined = orders.join(F.broadcast(customers), "customer_id", "left")
print([tuple(row) for row in joined.select("order_id", "name").orderBy("order_id").collect()])
print("BroadcastHashJoin" in joined._jdf.queryExecution().executedPlan().toString())
# Output: [(10, 'Ana'), (11, None)], then True

# Anti join
print([row["order_id"] for row in orders.join(customers, "customer_id", "left_anti").collect()])
# Output: [11]

# Check uniqueness before joining
keys = spark.createDataFrame([(1,), (1,), (2,)], ["customer_id"])
print([tuple(row) for row in keys.groupBy("customer_id").count().where("count > 1").collect()])
# Output: [(1, 2)]

# Avoid ambiguous columns
left = spark.createDataFrame([(1, "old")], ["id", "status"]).alias("l")
right = spark.createDataFrame([(1, "new")], ["id", "status"]).alias("r")
result = left.join(right, F.col("l.id") == F.col("r.id")).select(
    F.col("l.id").alias("id"),
    F.col("l.status").alias("old_status"),
    F.col("r.status").alias("new_status"),
)
print(tuple(result.first()))
# Output: (1, 'old', 'new')

# Match nulls deliberately
a = spark.createDataFrame([(None,), ("x",)], "a STRING")
b = spark.createDataFrame([(None,), ("x",)], "b STRING")
print(a.join(b, a["a"] == b["b"]).count(), a.join(b, a["a"].eqNullSafe(b["b"])).count())
# Output: 1 2

spark.stop()
