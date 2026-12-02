# Reading and Writing Data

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


# Read Parquet with selected columns
import tempfile
import pyarrow as pa
import pyarrow.parquet as pq
from pathlib import Path

path = str(Path(tempfile.mkdtemp()) / "orders.parquet")
pq.write_table(pa.table({"id": [1, 2], "total": [20, 80], "city": ["Lisbon", "Porto"]}), path)
df = spark.read.parquet(path).where("total > 50").select("id")
print(df.collect()[0]["id"])
# Output: 2

# Read CSV with a schema
import tempfile
from pathlib import Path

path = Path(tempfile.mkdtemp()) / "orders.csv"
path.write_text("id,total\n001,20.5\n002,30.0\n", encoding="utf-8")
df = spark.read.option("header", True).schema("id STRING, total DOUBLE").csv(str(path))
print([tuple(row) for row in df.orderBy("id").collect()])
# Output: [('001', 20.5), ('002', 30.0)]

# Keep bad JSON records
raw = spark.createDataFrame([('{"id": 1}',), ('broken',)], ["value"])
schema = "id INT, _corrupt_record STRING"
parsed = raw.select(F.from_json(
    "value", schema, {"mode": "PERMISSIVE", "columnNameOfCorruptRecord": "_corrupt_record"}
).alias("data")).select("data.*")
print([row["_corrupt_record"] for row in parsed.collect()])
# Output: [None, 'broken']

spark.stop()
