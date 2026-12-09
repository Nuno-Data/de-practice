# Spark UI, Debugging and Testing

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


# Catch an accidental multiplication in a test
def enrich(orders, customers):
    return orders.join(customers, "customer_id", "left")

orders = spark.createDataFrame([(1, 7), (2, 8)], ["order_id", "customer_id"])
good = spark.createDataFrame([(7, "Ana"), (8, "Rui")], ["customer_id", "name"])
bad = good.union(spark.createDataFrame([(7, "Ana B")], ["customer_id", "name"]))
print(enrich(orders, good).count() == orders.count(), enrich(orders, bad).count() == orders.count())
# Output: True False. A row-count check finds the duplicate customer.

# Test a pure DataFrame transformation
def assert_same(left, right):
    assert left.dtypes == right.dtypes
    assert left.exceptAll(right).isEmpty()
    assert right.exceptAll(left).isEmpty()

def transform(df):
    return df.where("total >= 0").select("id", F.upper(F.trim("city")).alias("city"))

source = spark.createDataFrame([(1, " Porto ", 20), (2, "Lisbon", -1)], ["id", "city", "total"])
expected = spark.createDataFrame([(1, "PORTO")], ["id", "city"])
assert_same(transform(source), expected)
print("passed")
# Output: passed. Spark also has assertDataFrameEqual, but it failed with Spark 4.3.0 and pandas 3.1.2 when tested.

# Check data quality in one aggregation
df = spark.createDataFrame([(1, 20), (2, None), (2, 30)], "id INT, total INT")
row = df.agg(
    F.count("*").alias("rows"),
    F.countDistinct("id").alias("ids"),
    F.sum(F.col("total").isNull().cast("int")).alias("nulls"),
).first()
print(tuple(row))
# Output: (3, 2, 1)

# Identify a bad record safely
raw = spark.createDataFrame([("1",), ("bad",)], ["value"])
parsed = raw.withColumn("number", F.expr("try_cast(value AS INT)"))
print([row["value"] for row in parsed.where("number IS NULL AND value IS NOT NULL").collect()])
# Output: ['bad']

spark.stop()
