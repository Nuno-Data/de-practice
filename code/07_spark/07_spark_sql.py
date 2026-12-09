# Spark SQL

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


# See that both forms give the same plan
df = spark.range(1000).withColumn("city", (F.col("id") % 3).cast("string"))
df.createOrReplaceTempView("numbers")
a = df.where("id > 10").groupBy("city").count()
b = spark.sql("SELECT city, count(1) AS count FROM numbers WHERE id > 10 GROUP BY city")
print(sorted(map(tuple, a.collect())) == sorted(map(tuple, b.collect())))
print("HashAggregate" in a._jdf.queryExecution().executedPlan().toString(), "HashAggregate" in b._jdf.queryExecution().executedPlan().toString())
# Output: True, then True True. Both use the same operators.

# Query a temporary view
orders = spark.createDataFrame([("Porto", 50), ("Porto", 30), ("Lisbon", 20)], ["city", "total"])
orders.createOrReplaceTempView("orders")
result = spark.sql("SELECT city, SUM(total) AS revenue FROM orders GROUP BY city ORDER BY city")
print([tuple(row) for row in result.collect()])
# Output: [('Lisbon', 20), ('Porto', 80)]

# Pass a value as a parameter
result = spark.sql("SELECT SUM(total) AS revenue FROM orders WHERE city = :city", args={"city": "Porto"})
print(result.first()["revenue"])
# Output: 80

# Use CTEs and windows
query = (
    "WITH ranked AS ("
    " SELECT *, ROW_NUMBER() OVER (PARTITION BY city ORDER BY total DESC) AS rn FROM orders"
    ") SELECT city, total FROM ranked WHERE rn = 1 ORDER BY city"
)
print([tuple(row) for row in spark.sql(query).collect()])
# Output: [('Lisbon', 20), ('Porto', 50)]

# Query arrays with a higher-order function
spark.createDataFrame([(1, [10, 20])], ["id", "amounts"]).createOrReplaceTempView("baskets")
row = spark.sql("SELECT transform(amounts, x -> x * 2) AS doubled FROM baskets").first()
print(row["doubled"])
# Output: [20, 40]

# Compare SQL and DataFrame results
left = spark.sql("SELECT city, COUNT(*) AS n FROM orders GROUP BY city")
right = orders.groupBy("city").agg(F.count("*").alias("n"))
print(left.exceptAll(right).isEmpty() and right.exceptAll(left).isEmpty())
# Output: True

spark.stop()
