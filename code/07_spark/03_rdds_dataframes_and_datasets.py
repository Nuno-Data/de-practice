# RDDs, DataFrames and Datasets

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


# RDD
rdd = spark.sparkContext.parallelize([1, 2, 3, 4], 2)
print(rdd.filter(lambda n: n % 2 == 0).map(lambda n: n * 10).collect())
# Output: [20, 40]

# DataFrame with an explicit schema
from pyspark.sql.types import IntegerType, StringType, StructField, StructType

schema = StructType([
    StructField("id", IntegerType(), False),
    StructField("city", StringType(), True),
])
df = spark.createDataFrame([(1, "Porto"), (2, None)], schema)
print(df.where(F.col("city").isNotNull()).count())
# Output: 1

# Convert between RDD and DataFrame
people = spark.sparkContext.parallelize([(1, "Ana"), (2, "Rui")]).toDF(["id", "name"])
print(people.rdd.map(lambda row: row["name"]).collect())
# Output: ['Ana', 'Rui']

spark.stop()
