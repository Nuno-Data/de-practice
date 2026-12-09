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

## Deep Dive

**The trade: freedom against understanding**

An RDD is a distributed collection of objects and functions you apply to it. Spark knows that there is a function, but not what it does. A DataFrame is a description of columns and expressions. Spark knows that you filter total above 50 and read only two columns. That understanding is worth more than the freedom, because it allows the optimizer to skip files, reorder joins, choose algorithms and generate efficient code. An RDD lambda is a closed box.

**Why DataFrames are faster, concretely**

- The optimizer can prune columns and push filters into Parquet
- Rows are stored in a compact binary format rather than as JVM objects, which reduces memory and garbage collection
- Code for several operators can be compiled into one tight loop
- Join strategies are chosen from sizes and can adapt at runtime
- In Python, work stays in the JVM or native engine, so rows do not pass through Python

A Python RDD lambda sends each row to a Python process and back. The same logic as a DataFrame expression can be many times faster, and the reason is not that Python is slow in general, but that data has to cross the boundary.

**What lineage means**

An RDD remembers how it was computed from its parents. If a partition is lost, Spark recomputes only that partition by following the lineage. Narrow dependencies need one or few parent partitions. Wide ones may need all. This is fault tolerance without replicating data. DataFrames are executed as RDDs underneath, so the same mechanism protects them.

**Datasets: types in the JVM**

In Scala, a Dataset of a case class gives compile-time checks: if you write order.totl the code does not compile. A DataFrame is a Dataset of generic rows, where a wrong column name fails only when the plan is analyzed. The hidden cost: typed lambdas such as ds.filter(o => o.total > 50) are opaque again. Spark must turn the binary row into an object, call your function, and turn it back, and it cannot push that filter to Parquet. Column expressions on a Dataset keep the optimization. So a Dataset is safest at the edges, with column expressions in between.

**Python has no typed Dataset**

Python is dynamically typed, so there is nothing for a compiler to check. You can get similar safety with explicit schemas, tests and schema assertions. Claiming that PySpark cannot use the optimizer is wrong: DataFrames in both languages use the same one.

**Schema on your terms**

Schema inference for CSV and JSON reads data an extra time, guesses from what it sees, and may guess differently tomorrow. An explicit schema is faster, stable and documents your contract. But note that nullable = false in a schema given for reading is often not enforced on file data. Validate it yourself.

**When RDDs still make sense**

- Unstructured input that needs a custom parser
- Fine control over partitioning or per-partition resources
- Libraries that only work on iterators of objects
- Maintaining old code

Even then, convert to DataFrames as early as possible. And check your platform: Spark Connect and several serverless offerings do not support RDD APIs, so code that uses df.rdd may not run there.

**reduceByKey against groupByKey**

If you do use RDDs, this is the classic question. groupByKey sends every value over the network and collects them per key, which may not fit in memory. reduceByKey combines values inside each partition first, then sends only partial results. With 1 million values of one key in 100 partitions, the first moves 1 million values and the second about 100. DataFrame aggregations do the partial step automatically.

**Immutability**

None of these can be changed in place. Each transformation returns a new description. This is why lineage works, why df.filter(...) alone has no effect unless you use its result, and why parallel work needs no locks.

**Combining before moving**

```python
partitions = [["a"] * 1000 + ["b"] * 10, ["a"] * 1000 + ["b"] * 20]
moved_grouping = sum(len(p) for p in partitions)
moved_reducing = sum(len(set(p)) for p in partitions)
print(moved_grouping, moved_reducing)
```

**Output:** 2030 values would move when grouping, and only 4 partial results when reducing.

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

## Interview Answers in Depth

**RDD, DataFrame or Dataset: what is the difference and which do you use?**

**Strong answer:** RDD is a low-level distributed collection with opaque functions. DataFrame is a structured, optimized API with named columns. Dataset adds compile-time types in Scala and Java. I use DataFrames by default because Catalyst can optimize them. In Scala I use Datasets at boundaries, where type safety helps. I use RDDs only for needs the structured API cannot express.

**Follow-up: is PySpark slower than Scala?** For built-in expressions, hardly. For Python UDFs, yes, because rows cross into Python processes.

**Trap:** saying Datasets are always fastest. Typed lambdas can be slower than DataFrame expressions.

**What is lineage?**

**Strong answer:** The recorded chain of transformations that lets Spark recompute lost partitions. It gives fault tolerance without replicating intermediate data. Very long lineage, as in iterative algorithms, makes planning and recovery expensive, so I checkpoint to cut it.

**Why prefer reduceByKey to groupByKey?**

**Strong answer:** It combines values locally before the shuffle, so less data moves and memory per key is bounded by the result. groupByKey materializes all values of a key. With DataFrames I simply use groupBy and agg.

## Links

- Case Classes and Pattern Matching
- Catalyst, Tungsten and Adaptive Query Execution
