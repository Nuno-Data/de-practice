# Classes, Objects and Traits

## Summary

Classes define instances, objects provide single instances, and traits define reusable behavior or interfaces. Prefer **small traits and composition**.

## Key Concepts

| Feature | Purpose |
|---|---|
| class | Create instances |
| object | One shared instance |
| companion object | Methods beside a class |
| trait | Interface or reusable behavior |
| abstract class | Base class with constructor needs |
| private | Hide implementation |

- A class can extend one class and several traits
- Companion objects and classes can access each other's private members

## Examples

**Depend on an interface**

```scala
trait Writer:
  def write(rows: List[String]): Int

class MemoryWriter extends Writer:
  private var stored = List.empty[String]
  def write(rows: List[String]): Int =
    stored = stored ++ rows
    rows.size
  def count: Int = stored.size

class Pipeline(writer: Writer):
  def run(rows: List[String]): Int = writer.write(rows.filter(_.nonEmpty))

val writer = MemoryWriter()
println(Pipeline(writer).run(List("a", "", "b")))
println(writer.count)
```

**Output:** 2, then 2

**Validate through a companion**

```scala
final class BatchSize private (val value: Int)
object BatchSize:
  def from(value: Int): Either[String, BatchSize] =
    if value > 0 then Right(new BatchSize(value)) else Left("must be positive")

println(BatchSize.from(10).map(_.value))
println(BatchSize.from(0).map(_.value))
```

**Output:** Right(10), then Left(must be positive)

**Compose traits**

```scala
trait Named:
  def name: String
trait Timed:
  def label(milliseconds: Long): String = s"$milliseconds ms"
class Job(val name: String) extends Named, Timed

val job = Job("load")
println(s"${job.name}: ${job.label(25)}")
```

**Output:** load: 25 ms

**Use an object for stateless functions**

```scala
object Cleaner:
  def city(value: String): String = value.trim.toLowerCase.capitalize

println(Cleaner.city(" PORTO "))
```

**Output:** Porto

## Common Pitfalls

- Putting mutable global state in an object
- Building deep trait hierarchies
- Initializing dependent traits in an unsafe order
- Capturing a non-serializable class in Spark code

## Interview Questions

**1. What is a companion object?**

An object with the same name in the same file as a class.

**2. Trait or abstract class?**

Use traits for composable behavior. Use an abstract class when a base-class constructor or Java design calls for it.

**3. Why inject dependencies?**

To separate behavior and make it testable.

## Links

- Case Classes and Pattern Matching
- Testing with ScalaTest
