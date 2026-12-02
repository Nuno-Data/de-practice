# Shuffles and Data Skew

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


# Find a hot key
df = spark.createDataFrame([("big", n) for n in range(80)] + [(f"k{n}", n) for n in range(20)], ["key", "value"])
top = df.groupBy("key").count().orderBy(F.desc("count")).first()
print(top["key"], top["count"] / df.count())
# Output: big 0.8

# Aggregate in two steps with salt
salted = df.withColumn("salt", F.pmod(F.xxhash64("value"), F.lit(4)))
partial = salted.groupBy("key", "salt").agg(F.sum("value").alias("partial"))
final = partial.groupBy("key").agg(F.sum("partial").alias("total"))
expected = df.where("key = 'big'").agg(F.sum("value")).first()[0]
print(final.where("key = 'big'").first()["total"] == expected)
# Output: True. Spark already performs partial aggregation, so salt only when measurement supports it.

# Salt a skewed join
facts = spark.createDataFrame([("big", n) for n in range(8)], ["key", "value"])
dims = spark.createDataFrame([("big", "label")], ["key", "name"])
left = facts.withColumn("salt", F.pmod(F.xxhash64("value"), F.lit(4)))
right = dims.withColumn("salt", F.explode(F.sequence(F.lit(0), F.lit(3))))
print(left.join(right, ["key", "salt"]).count())
# Output: 8

# Reduce values before moving them
pairs = spark.sparkContext.parallelize([("a", 1), ("a", 2), ("b", 3)], 2)
print(sorted(pairs.reduceByKey(lambda a, b: a + b).collect()))
# Output: [('a', 3), ('b', 3)]

# Check relevant settings
for key in ["spark.sql.adaptive.enabled", "spark.sql.adaptive.skewJoin.enabled"]:
    print(key, spark.conf.get(key))
# Output: both are true in the tested setup.

spark.stop()
