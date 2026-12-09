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

## Deep Dive

**Three building blocks**

A class describes instances. An object is a single instance, created at first use. A trait describes behavior that classes can mix in, with or without implementation. A companion object has the same name and file as a class, shares private members, and is the place for factories and constants. Java's static does not exist. Companion objects replace it.

**Constructor and parameters**

Parameters in the class line are the primary constructor. With val they become public fields. Without it they are private and kept only if used. The class body runs when an instance is created, so validation can be there: require(total >= 0). Expensive work there makes objects hard to create in tests.

**apply and factories**

Order(1) is Order.apply(1). A factory can validate and return Either, so that an invalid object cannot exist. Make the constructor private to enforce it. This smart constructor is an excellent pattern for data at the border.

**Traits and linearization**

A class can mix in several traits. If two define the same method, the order decides: the last trait is called first, and super goes to the one before it. So a trait that logs can wrap one that retries. It is powerful, and confusing when overused. Prefer small independent traits.

**Trait or abstract class**

Use a trait for behavior that several unrelated types share. Use an abstract class if you need a Java-friendly base or a true shared base. Trait parameters exist in Scala 3 only.

**Initialization order**

A val in a trait that is used by another val before initialization is null or zero. It happens as parents initialize before children. Use lazy val or def, or pass parameters. This is a real bug that looks like magic.

**Composition and dependency injection**

Pass a Reader and a Writer trait to a Pipeline class. Tests provide in-memory versions. You do not need a framework. The cake pattern, which combines traits to inject dependencies, was fashionable and is now usually considered too complicated.

**Sealed hierarchies**

A sealed trait can only be extended in the same file, so the compiler knows all cases and warns when a match forgets one. Scala 3 enums express this briefly. Use them for states and results instead of strings.

**Objects in Spark**

A singleton object exists once in each JVM. So on a cluster there is one on the driver and one in each executor, and they do not share state. A counter in an object counts separately in each. A connection pool in an object with lazy initialization is useful precisely for that reason: one pool per executor.

**Variance in two sentences**

List[+A] is covariant: a list of cats is a list of animals, because it only produces. A consumer, such as a function's input, is contravariant: something that handles any animal can handle cats. For invariant types, such as Array, neither holds.

**Visibility**

private, protected, and private[package] limit access. Keep the public surface small: everything public is a promise.

**Order of traits**

```scala
trait Writer { def write(s: String): String = s"write($s)" }
trait Logged extends Writer { override def write(s: String) = s"log(${super.write(s)})" }
trait Retried extends Writer { override def write(s: String) = s"retry(${super.write(s)})" }
println((new Writer with Logged with Retried).write("x"))
println((new Writer with Retried with Logged).write("x"))
```

**Output:** retry(log(write(x))), then log(retry(write(x)))

**An object that cannot be invalid**

```scala
final class Percent private (val value: Int)
object Percent:
  def from(v: Int): Either[String, Percent] =
    if v >= 0 && v <= 100 then Right(new Percent(v)) else Left(s"$v is out of range")
println(List(50, 120).map(v => Percent.from(v).map(_.value)))
```

**Output:** List(Right(50), Left(120 is out of range))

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

## Interview Answers in Depth

**Trait versus abstract class?**

**Strong answer:** A class can mix in many traits but extend one class. Traits are for reusable behavior and interfaces. Abstract classes offer constructor parameters in Scala 2 and simpler Java interoperability. I prefer small traits and composition.

**What is a companion object?**

**Strong answer:** An object with the same name in the same file as a class. They can access each other's private members. It holds factories, constants and given instances.

**Trap:** calling it a static class without further explanation.

**Why did my counter in an object stay at zero in Spark?**

**Strong answer:** Executors are different JVMs with their own instance. Changes there do not reach the driver. I use an accumulator for diagnostics, or better, an aggregation for a correct result, as accumulators can count retries twice in transformations.

## Links

- Case Classes and Pattern Matching
- Testing with ScalaTest
