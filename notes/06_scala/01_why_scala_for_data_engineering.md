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

## Links

- RDDs, DataFrames and Datasets
- UDFs and Pandas UDFs
