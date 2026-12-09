# Why Scala for Data Engineering

## Summary

Scala combines **functional and object-oriented programming** on the JVM. It is useful for Spark development, typed data transformations and integration with Java libraries.

## Key Concepts

| Aspect | Scala | Python |
|---|---|---|
| Typing | Static | Dynamic with optional hints |
| Runtime | Usually JVM | Usually CPython |
| Spark API | Native JVM API, including typed Datasets | PySpark DataFrames and Python functions |
| Ecosystem | JVM and backend | Data science and automation |
| Learning curve | Often steeper | Often easier |

- PySpark and Scala DataFrame expressions generally use the same Spark engine
- Python functions can add serialization costs
- Spark requires a compatible Scala version. Check this before choosing Scala 3

## Deep Dive

**What Scala is trying to do**

Scala joins two ideas that were usually separate: objects, which organize large programs, and functions as values, which transform data without changing it. It runs on the Java Virtual Machine, so it can use every Java library. Data processing is mostly transformation of immutable collections, which is exactly what functional programming describes well. That is why Spark was written in Scala, and why the Spark API looks like Scala collections.

**Why a data engineer may still meet it**

Many companies have years of Spark jobs in Scala, especially those with large-scale or low-latency needs. Spark's own source code is in Scala, as are many connectors. Kafka Streams and Flink work from the JVM. Reading Scala is valuable even if you write Python: stack traces, documentation and custom extensions become understandable.

**What is really faster, and what is not**

This is the question that interviewers ask. DataFrame operations in Python and Scala build the same plan and run in the same engine, so their speed is nearly equal. The difference appears when your own code runs for each row. A Python UDF sends rows to a Python process and back. Arrow and pandas UDFs reduce that cost, and a Scala UDF stays in the JVM. But even a Scala UDF hides its logic from the optimizer, so a built-in function is still better. So Scala is faster is wrong, and Scala is faster for custom row logic is right.

**Types as a safety net**

The compiler checks names, types and, with sealed hierarchies, whether you handled all cases. In Spark, a Dataset of a case class checks field names when compiling, while a DataFrame finds a misspelled column when the job is analyzed. Typed Dataset lambdas have a cost: the engine must build objects and cannot see inside the lambda, so filters may not be pushed down to Parquet. Many Scala teams use DataFrames for transformation and case classes at the edges.

**The price**

Compilation takes time. Build tools, binary versions and dependency conflicts need knowledge. The language has many features, and code by different people can look like different languages. Hiring is harder than for Python. Machine-learning libraries are mostly Python. A team that nobody can replace is a risk.

**Versions matter**

Libraries are compiled for a Scala binary version, such as 2.12, 2.13 or 3. Spark 4 uses Scala 2.13. A library for 2.12 will not work there, and the error often appears at run time as a missing method. Scala 3 changed syntax and improved implicits, but Spark's main interface remains on 2.13, so know the differences.

**Comparison for a decision**

| Question | Points toward |
|---|---|
| Mostly SQL and DataFrames | Python or SQL |
| Heavy custom JVM logic | Scala or Java |
| Existing Scala platform | Scala |
| Machine learning libraries | Python |
| Small team, varied skills | Python |
| Library or connector for Spark | Scala or Java |

In most modern companies the answer is SQL and Python first, with Scala for special needs.

**Functional ideas that help in any language**

Immutable data, pure functions, explicit absence and errors, and composition make pipelines easier to test and repeat. Learning them in Scala improves your Python too. That is a good reason to mention in interviews.

**The collection style that Spark copied**

```scala
val lines = List("spark scala", "scala sql")
val counts = lines.flatMap(_.split(" ")).groupMapReduce(identity)(_ => 1)(_ + _)
println(counts.toList.sorted)
```

**Output:** List((scala,2), (spark,1), (sql,1))

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Run Scala Spark | EMR, Glue | Managed Service for Apache Spark |
| JVM streaming | Managed Service for Apache Flink | Managed Service for Apache Kafka with a Scala consumer |
| JVM service | ECS, EKS, Lambda | Cloud Run, GKE |

## Examples

**Transform a collection**

```scala
case class Order(id: Int, city: String, total: BigDecimal)

val orders = List(Order(1, "Porto", 50), Order(2, "Lisbon", 20), Order(3, "Porto", 30))
val revenue = orders.groupMapReduce(_.city)(_.total)(_ + _)
println(revenue("Porto"))
```

**Output:** 80

**Catch a missing case at compile time**

```scala
enum Status:
  case Paid, Cancelled

def label(status: Status): String = status match
  case Status.Paid => "include"
  case Status.Cancelled => "exclude"

println(label(Status.Paid))
```

**Output:** include. The compiler can warn if a new status is not handled.

**Use a Java library**

```scala
import java.time.LocalDate

val date = LocalDate.parse("2026-01-31").plusDays(1)
println(date)
```

**Output:** 2026-02-01

## Common Pitfalls

- Choosing Scala only because Spark uses it internally
- Assuming Scala always makes Spark faster
- Mixing Scala binary versions
- Writing dense code that the team cannot maintain

## Interview Questions

**1. Why use Scala with Spark?**

For the native JVM API, typed Datasets, JVM libraries and compile-time checks.

**2. Is PySpark always slower?**

No. Built-in DataFrame expressions generally run through the same engine.

**3. When would you choose Python?**

When team skill, library support or delivery speed matters more.

## Interview Answers in Depth

**Is Spark faster in Scala than in Python?**

**Strong answer:** For DataFrame and SQL operations there is little difference, because both create the same logical plan and run in the JVM. Python costs more when data crosses to a Python worker, as in UDFs. I first use built-in functions, then pandas or Arrow UDFs, and Scala UDFs if needed.

**Follow-up: and RDDs?** Python RDD code is much slower, as every element is processed in Python.

**Trap:** answering yes without the distinction.

**Dataset or DataFrame?**

**Strong answer:** A DataFrame is a Dataset of generic rows. DataFrame expressions are visible to the optimizer. Typed Datasets give compile-time safety, but lambdas are opaque and need object conversion. I normally use DataFrames and convert to case classes at the edges.

**Would you choose Scala for a new team?**

**Strong answer:** I consider existing code, skills, hiring, custom logic and libraries. Without a strong reason, Python and SQL are easier to staff. With an existing Scala platform, consistency wins.

## Links

- RDDs, DataFrames and Datasets
- UDFs and Pandas UDFs
