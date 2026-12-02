# Implicits and Givens

## Summary

Scala can supply values from context. Scala 2 uses **implicit**, while Scala 3 makes intent clearer with **given, using, extension and Conversion**.

## Key Concepts

| Purpose | Scala 2 | Scala 3 |
|---|---|---|
| Contextual value | implicit val | given |
| Context parameter | implicit parameter | using |
| Extra method | implicit class | extension |
| Conversion | implicit def | given Conversion |

- A **type class** adds behavior without changing the original type
- Keep givens near the data type or type class, and make imports clear

## Examples

**Type class in Scala 3**

```scala
trait Encoder[A]:
  def encode(value: A): String

given Encoder[Int] with
  def encode(value: Int): String = value.toString
given Encoder[String] with
  def encode(value: String): String = s"'$value'"

def encode[A](value: A)(using encoder: Encoder[A]): String = encoder.encode(value)
println(encode(42))
println(encode("Porto"))
```

**Output:** 42, then 'Porto'

**Extension method in Scala 3**

```scala
extension (value: String)
  def cleanCity: String = value.trim.toLowerCase.capitalize

println(" PORTO ".cleanCity)
```

**Output:** Porto

**Contextual configuration**

```scala
case class Settings(batchSize: Int)
def load(rows: List[Int])(using settings: Settings): Int =
  rows.grouped(settings.batchSize).size

given Settings = Settings(2)
println(load(List(1, 2, 3)))
```

**Output:** 2

**Type class in Scala 2.13**

```scala
object Encoding {
  trait Encoder[A] { def encode(value: A): String }
  implicit val intEncoder: Encoder[Int] = new Encoder[Int] {
    def encode(value: Int): String = value.toString
  }
  def encode[A](value: A)(implicit encoder: Encoder[A]): String = encoder.encode(value)
}
import Encoding._
println(encode(42))
```

**Output:** 42

**Extension method in Scala 2.13**

```scala
object Syntax {
  implicit class CityOps(private val value: String) {
    def cleanCity: String = value.trim.toLowerCase.capitalize
  }
}
import Syntax._
println(" PORTO ".cleanCity)
```

**Output:** Porto

**Spark implicits (Scala 2.13)**

```text
import spark.implicits._

case class Order(id: Int, total: Double)
val orders = Seq(Order(1, 20.0)).toDS()
```

## Common Pitfalls

- Hiding business choices in broad implicit values
- Creating ambiguous givens
- Using surprising conversions
- Confusing Scala 2 and Scala 3 imports

## Interview Questions

**1. What is a given?**

A value the compiler may supply for a contextual parameter.

**2. What is a type class?**

A pattern that defines behavior for types through contextual instances.

**3. Why import spark.implicits?**

It provides encoders and conversions such as toDS and toDF.

## Links

- RDDs, DataFrames and Datasets
- Classes, Objects and Traits
