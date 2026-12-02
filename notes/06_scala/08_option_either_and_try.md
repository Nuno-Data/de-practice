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

## Links

- For Comprehensions
- Error Handling, Retries and Dead Letters
