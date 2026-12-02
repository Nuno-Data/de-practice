# Functions and Higher-Order Functions

## Summary

Functions are values in Scala. **Higher-order functions** accept or return functions and make transformations easy to combine.

## Key Concepts

| Feature | Meaning |
|---|---|
| Method | Defined with def |
| Function value | Stored or passed as a value |
| Pure function | Same input, same output, no side effects |
| Partial function | Defined for some inputs |
| Currying | Parameters in separate groups |
| By-name parameter | Evaluated when used |

- map transforms, filter selects, and flatMap transforms then flattens
- andThen and compose combine functions

## Examples

**Combine functions**

```scala
val trim: String => String = _.trim
val lower: String => String = _.toLowerCase
val clean = trim.andThen(lower)
println(clean("  PORTO "))
```

**Output:** porto

**Accept a function**

```scala
def transform(values: List[Int], rule: Int => Int): List[Int] =
  values.map(rule)

println(transform(List(1, 2, 3), _ * 10))
```

**Output:** List(10, 20, 30)

**Curry a configuration**

```scala
def withTax(rate: BigDecimal)(amount: BigDecimal): BigDecimal = amount * (1 + rate)

val standard = withTax(BigDecimal("0.23"))
println(standard(BigDecimal("100")))
```

**Output:** 123.00

**Use a partial function**

```scala
val values: List[Any] = List(1, "two", 3)
val numbers = values.collect { case number: Int => number }
println(numbers)
```

**Output:** List(1, 3)

**Delay evaluation**

```scala
def whenEnabled(enabled: Boolean)(work: => String): String =
  if enabled then work else "skipped"

println(whenEnabled(false)(throw RuntimeException("not called")))
```

**Output:** skipped

**Tail recursion**

```scala
import scala.annotation.tailrec

@tailrec
def total(values: List[Int], result: Int = 0): Int = values match
  case Nil => result
  case head :: tail => total(tail, result + head)

println(total(List(1, 2, 3)))
```

**Output:** 6

## Common Pitfalls

- Hiding side effects inside map
- Creating unreadable chains
- Assuming every recursion is safe for the stack
- Using many custom operators

## Interview Questions

**1. What is a higher-order function?**

One that accepts or returns a function.

**2. map or flatMap?**

map keeps the nested result. flatMap flattens one level.

**3. What is tail recursion?**

Recursion where the recursive call is the final operation.

## Links

- Collections
- For Comprehensions
