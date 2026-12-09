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

## Deep Dive

**The compiler fills in arguments**

Some values are the same throughout a program: an execution context, an encoder, an ordering. Passing them by hand is noise. Scala can supply them: if a method asks for a using parameter, the compiler looks for a given value of that type in scope. In Scala 2 both are written with the word implicit. It is the base of the type class pattern, and of many Spark features.

**Three uses that were one keyword**

| Purpose | Scala 2 | Scala 3 |
|---|---|---|
| Context parameter | implicit val and parameter | given and using |
| Add methods to a type | implicit class | extension |
| Automatic conversion | implicit def | given Conversion |

Scala 3 separated them, so the code says what it wants. Since Spark is on 2.13, you will read the older form.

**Type classes**

A type class describes an ability without inheritance: Ordering[A], Encoder[A], Show[A]. You can give an ability to a type you did not write, such as Java's LocalDate. A method asks for it: def top[A: Ordering](xs: List[A]). This gives polymorphism at compile time, and it fails at compile time if the ability is missing. It is the important concept here, and the one to explain in interviews.

**Where the compiler looks**

First local definitions and imports, then companion objects of the types involved. So putting the given in the companion of your type makes it available everywhere. If two candidates are equally good, the compiler reports ambiguity. An explicit import is easier for readers than magic from a package object.

**spark.implicits._**

This import brings encoders for primitive and case class types and the $"column" syntax. The name spark is the session value, so the import works only from a stable identifier. Forgetting it gives value toDF is not a member, or unable to find encoder. If you recognize these two messages, you save time.

**Encoders**

Dataset[Order] needs an Encoder[Order], found implicitly, that knows how to translate between objects and Spark's binary format. For types without an encoder there is a generic serialization, which makes a single opaque binary column: queries cannot use fields.

**Implicit conversions: avoid**

If String turns silently into Int somewhere, a reader cannot see why something compiles. They also hide errors. Extension methods provide the convenience without converting. Scala 3 makes conversions noisy on purpose.

**Debugging**

Write the argument explicitly to see whether it is the one you expect. Use the compiler option that prints implicit resolution. An IDE can show them. The error could not find implicit value often means a missing import, a type that is slightly different, or a nested requirement that failed.

**Context bounds**

[A: Ordering] means there must be a given Ordering[A]. Use summon to obtain it, implicitly in Scala 2.

**Guidelines**

Use givens for abilities and context, not for business values. An implicit String as the environment name is a trap: any String will fit. Give types their own names. Keep the number of implicit scopes small.

**A type class for row encoding**

```scala
trait ToRow[A]:
  def row(a: A): List[String]
case class Order(id: Int, city: String)
object Order:
  given ToRow[Order] with
    def row(o: Order) = List(o.id.toString, o.city)
given [A](using t: ToRow[A]): ToRow[List[A]] with
  def row(xs: List[A]) = xs.flatMap(t.row)
extension [A](a: A)(using t: ToRow[A]) def toRow: List[String] = t.row(a)
println(Order(1, "Porto").toRow)
println(List(Order(1, "Porto"), Order(2, "Faro")).toRow)
```

**Output:** List(1, Porto), then List(1, Porto, 2, Faro). The encoder for a list was derived from the encoder of its element.

**The Scala 2 form that you will read in Spark code**

```scala
trait Show[A] { def show(a: A): String }
object Show { implicit val ints: Show[Int] = (a: Int) => s"#$a" }
implicit class ShowOps[A](private val a: A) { def display(implicit s: Show[A]): String = s.show(a) }
println(7.display)
```

**Output:** #7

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

## Interview Answers in Depth

**What is an implicit, or a given?**

**Strong answer:** A value that the compiler passes automatically when a parameter asks for it. It is used for context, such as ExecutionContext, and for type classes, such as Ordering and Encoder. Scala 3 uses given and using, and separate syntax for extensions and conversions.

**Follow-up: where does it search?** Local scope and imports, then the companion objects of the involved types.

**What is a type class?**

**Strong answer:** An interface parameterized by a type, with instances supplied separately from the type. It adds an ability without inheritance, even to types I do not own, and is resolved at compile time.

**Trap:** confusing it with a class hierarchy.

**Unable to find encoder: what does it mean?**

**Strong answer:** Spark needs an implicit encoder for the Dataset's type. I import spark.implicits._, define the case class at top level, use supported field types, or work with DataFrames.

## Links

- RDDs, DataFrames and Datasets
- Classes, Objects and Traits
