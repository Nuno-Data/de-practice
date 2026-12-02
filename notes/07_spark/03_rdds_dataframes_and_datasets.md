# RDDs, DataFrames and Datasets

## Summary

**RDDs** expose low-level distributed objects. **DataFrames** use named columns and optimized expressions. **Datasets** add typed operations in Scala and Java.

## Key Concepts

| API | Type checking | Optimization | Use |
|---|---|---|---|
| RDD | Language dependent | Limited by custom functions | Low-level processing |
| DataFrame | Mostly at analysis time | Catalyst and Tungsten | Default choice |
| Dataset | Compile time in Scala or Java | Catalyst when expressed as columns | Typed JVM records |

- Python does not have the typed Dataset API
- Scala DataFrame is an alias for Dataset[Row]
- RDDs can be necessary, but custom functions are harder to optimize

## Examples

**RDD**

```python
rdd = spark.sparkContext.parallelize([1, 2, 3, 4], 2)
print(rdd.filter(lambda n: n % 2 == 0).map(lambda n: n * 10).collect())
```

**Output:** [20, 40]

**DataFrame with an explicit schema**

```python
from pyspark.sql.types import IntegerType, StringType, StructField, StructType

schema = StructType([
    StructField("id", IntegerType(), False),
    StructField("city", StringType(), True),
])
df = spark.createDataFrame([(1, "Porto"), (2, None)], schema)
print(df.where(F.col("city").isNotNull()).count())
```

**Output:** 1

**Convert between RDD and DataFrame**

```python
people = spark.sparkContext.parallelize([(1, "Ana"), (2, "Rui")]).toDF(["id", "name"])
print(people.rdd.map(lambda row: row["name"]).collect())
```

**Output:** ['Ana', 'Rui']

**Typed Dataset (Scala)**

```text
case class Order(id: Int, total: Double)
import spark.implicits._

val orders = Seq(Order(1, 20.0), Order(2, 80.0)).toDS()
orders.filter(_.total > 50).show()
```

## Common Pitfalls

- Choosing RDDs for ordinary column operations
- Relying on schema inference for production files
- Assuming schema nullability validates all source data
- Using typed lambdas when a column expression is clearer

## Interview Questions

**1. RDD or DataFrame?**

Use DataFrames by default, and RDDs for needs the structured API cannot express well.

**2. What is a Dataset?**

A distributed collection with typed operations in Scala or Java.

**3. Why are DataFrames optimized well?**

Spark understands their expressions, columns and data types.

## Links

- Case Classes and Pattern Matching
- Catalyst, Tungsten and Adaptive Query Execution
