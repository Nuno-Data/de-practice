# Option, Either and Try

## Summary

Use types to represent expected absence and failure. **Option** models absence, **Either** carries an error or success, and **Try** captures exceptions.

## Key Concepts

| Type | Success | Other result |
|---|---|---|
| Option | Some(value) | None |
| Either | Right(value) | Left(error) |
| Try | Success(value) | Failure(exception) |

- map and flatMap continue only with a successful value
- Avoid unchecked get
- Try catches nonfatal exceptions

## Deep Dive

**Make absence and failure visible in the type**

A method that returns Customer but may return null lies. One that returns Option[Customer] tells the truth, and the compiler makes you handle it. Likewise, Either[Error, Customer] says that it can fail, and how. The signature becomes documentation that cannot be outdated.

**Which one?**

| Type | Meaning |
|---|---|
| Option | Present or absent, reason not important |
| Either | Success or a described error |
| Try | Success or an exception caught |
| Exception | Unexpected, cannot continue here |

Use Option for normal absence, Either for expected business or parsing errors, Try at the border with libraries that throw, and exceptions for real defects or unrecoverable situations.

**Work inside, unwrap at the end**

map changes the value if present. flatMap chains steps that may also fail. The first failure skips the rest. At the end, fold or match decides what to do. Calling .get throws if empty, which brings back the problem that you tried to avoid.

**Fail fast or collect all**

Either in a for comprehension stops at the first error. For validating a record it is better to report every problem at once, so the producer corrects them together. Collect the Left values of independent checks, or use a validated type from a library. Knowing this distinction is a strong signal.

**partitionMap: the pipeline tool**

rows.map(parse).partitionMap(identity) gives a list of errors and a list of good records. That is a quarantine in one line. Count both and compare with the input.

**Try catches what?**

Try catches nonfatal exceptions. Fatal ones, such as out of memory, pass through, rightly. Remember that Try(block) runs at once. Future has its own failure. Wrapping everything in Try and calling getOrElse(0) is the Scala version of except: pass. It turns an error into a plausible wrong number.

**getOrElse can lie**

amount.getOrElse(0) makes a missing amount count as zero. The sum looks right and the average is wrong. A missing value is not zero. Keep the Option until somebody makes a business decision.

**Converting between them**

opt.toRight("missing id") adds a reason. Try(...).toEither keeps the exception. either.toOption drops the reason. Convert in the direction of more information.

**Error types**

Use a sealed trait for errors, instead of strings: MissingField(name), BadNumber(field, value), Rejected(rule). Then the caller can decide by type: quarantine, retry, stop. Add message rendering at the edge.

**Performance**

Wrapping creates an object per value. For billions of rows inside Spark use columns and null handling by the engine, and keep Option and Either for configuration, control flow and moderate volumes.

**null from Java**

Option(javaCall()) turns null to None. Some(javaCall()) does not.

**Quarantine with reasons and a balance check**

```scala
enum Bad:
  case Missing(field: String)
  case NotNumber(field: String, value: String)
import Bad.*
def parse(row: Map[String, String]): Either[Bad, Int] =
  for
    raw <- row.get("total").toRight(Missing("total"))
    n <- raw.toIntOption.toRight(NotNumber("total", raw))
  yield n
val rows = List(Map("total" -> "10"), Map("x" -> "1"), Map("total" -> "abc"))
val (bad, good) = rows.map(parse).partitionMap(identity)
println((bad, good, bad.size + good.size == rows.size))
```

**Output:** (List(Missing(total), NotNumber(total,abc)),List(10),true)

**The default that changes an average**

```scala
val amounts = List(Some(10.0), None, Some(20.0))
println((amounts.map(_.getOrElse(0.0)).sum / amounts.size, amounts.flatten.sum / amounts.flatten.size))
```

**Output:** (10.0,15.0)

## Examples

**Option for a missing value**

```scala
val cities = Map(1 -> "Porto")
println(cities.get(1).map(_.toUpperCase).getOrElse("Unknown"))
println(cities.get(99).map(_.toUpperCase).getOrElse("Unknown"))
```

**Output:** PORTO, then Unknown

**Either for useful validation errors**

```scala
def positive(value: String): Either[String, Int] =
  value.toIntOption.toRight("not an integer").filterOrElse(_ > 0, "must be positive")

println(positive("10"))
println(positive("0"))
println(positive("bad"))
```

**Output:** Right(10), Left(must be positive), Left(not an integer)

**Try around exception-based code**

```scala
import scala.util.Try

println(Try("42".toInt).map(_ + 1).getOrElse(-1))
println(Try("bad".toInt).toEither.isLeft)
```

**Output:** 43, then true

**Collect several errors**

```scala
case class Row(id: String, total: String)
def errors(row: Row): List[String] = List(
  Option.when(row.id.toIntOption.isEmpty)("bad id"),
  Option.when(row.total.toDoubleOption.isEmpty)("bad total")
).flatten

println(errors(Row("x", "y")))
```

**Output:** List(bad id, bad total)

**Separate good and bad rows**

```scala
val parsed = List("1", "x", "3").map(value => value.toIntOption.toRight(value))
val (bad, good) = parsed.partitionMap(identity)
println(s"bad=$bad good=$good")
```

**Output:** bad=List(x) good=List(1, 3)

**Wrap a nullable Java value**

```scala
val missing: String = null
println(Option(missing))
```

**Output:** None

## Common Pitfalls

- Using Some(null)
- Calling get without checking
- Turning programming bugs into ordinary values
- Losing the reason by converting every failure to None

## Interview Questions

**1. Option, Either or Try?**

Choose absence, typed failure or captured exception.

**2. Why avoid get?**

It throws when the value is absent.

**3. How do you accumulate validation errors?**

Validate independently and combine all errors, rather than short-circuiting.

## Interview Answers in Depth

**Option, Either, Try: when do you use each?**

**Strong answer:** Option for absence, Either for expected failure with a typed reason, Try to capture exceptions from code that throws. I compose them with map and flatMap, and decide at the edge. I avoid get.

**Follow-up: how do you report all validation errors?** I evaluate independent checks separately and accumulate the Left values, as a for comprehension stops at the first.

**How do you handle bad records in a Scala job?**

**Strong answer:** Parse into Either, split good and bad, store bad ones with reason and origin, compare the rate with a threshold, and check that counts balance. In Spark I express this with columns so the engine can optimize.

**What is wrong with getOrElse(0)?**

**Strong answer:** It hides missing data as a valid value and changes averages, minimums and counts. A default needs a business reason.

**Trap:** saying it is always safer than null.

## Links

- For Comprehensions
- Error Handling, Retries and Dead Letters
