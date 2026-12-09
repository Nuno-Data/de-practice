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

## Deep Dive

**Functions are values**

You can store a function, pass it, and return it. A higher-order function takes or returns one. map does not know what your function does. It knows how to visit all elements. This separation, the traversal from the operation, is why the same code can run on a list, in parallel, or in a cluster: Spark's map accepts the function and sends it to the data.

**Methods and functions**

def defines a method, which belongs to a class or object. A function value is an object with apply. The compiler converts a method into a function when one is expected, called eta expansion. It matters in Spark: a method refers to its object, so passing it may try to serialize the complete object.

**Purity pays**

A pure function depends only on its arguments and has no effects. It can be tested alone, repeated and run anywhere. Distributed engines may run your function twice, because of retries and speculative execution. If it increments a counter in a database, the counter is wrong. Purity is therefore not style. It is a requirement of the execution model.

**Closures**

A function may use variables from its surroundings. Spark sends the function with copies of those values. Changing a captured variable on an executor changes the copy, so the driver sees nothing. Capturing a huge map sends it with every task: use a broadcast variable. Capturing a database connection fails, because it cannot be serialized: create it inside mapPartitions, one for each partition.

**Currying and partial application**

A function with two parameter lists, def add(a: Int)(b: Int), can receive the first and wait for the second. It is used to configure behavior, to improve type inference, and to allow block syntax, as in foldLeft(0) { ... }. Giving some arguments now and others later produces a specialized function.

**Composition**

f andThen g runs f and then g. f compose g runs g first. Pipelines are compositions of small, named steps. In Spark, Dataset.transform accepts functions from DataFrame to DataFrame, so each business step can be a tested function and the job reads as a list of steps.

**By-name parameters**

A parameter typed => A is evaluated each time it is used, not at the call. Loggers use it to avoid building messages, and retry needs it to repeat the block. Because it may be evaluated several times or never, store it in a val if you need one evaluation.

**Recursion and tail calls**

A recursive function uses a stack frame per call, and deep recursion overflows. If the recursive call is the last action, the compiler turns it into a loop. @tailrec makes the compiler check this and fail if it is not true. Otherwise use foldLeft.

**Partial functions**

A partial function is defined for some inputs only. collect uses it to filter and map in one step: collect { case Right(x) => x }. Calling it outside its domain throws MatchError.

**foldLeft is the master key**

sum, max, count, groupBy and many business rules can be expressed as a fold: initial state, next element, new state. Being able to write an unfamiliar aggregation as a fold is a typical exercise. For distributed use the combination must be associative, because parts are combined in unknown grouping.

**Why associativity matters**

```scala
val xs = List(1, 2, 3, 4)
println((xs.reduce(_ - _), xs.grouped(2).map(_.reduce(_ - _)).reduce(_ - _)))
println((xs.reduce(_ + _), xs.grouped(2).map(_.reduce(_ + _)).reduce(_ + _)))
```

**Output:** (-8,0), then (10,10). Subtraction gives another result when the data is split, addition does not.

**Retry needs a by-name parameter**

```scala
import scala.util.{Try, Success}
def retry[A](times: Int)(block: => A): Try[A] =
  Try(block) match
    case ok @ Success(_) => ok
    case _ if times > 1 => retry(times - 1)(block)
    case failed => failed
var calls = 0
println(retry(3) { calls += 1; if calls < 3 then sys.error("busy") else calls })
```

**Output:** Success(3)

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

## Interview Answers in Depth

**What is a higher-order function, and why does Spark need them?**

**Strong answer:** It takes or returns functions. Spark transformations take my function, serialize it and run it where the data is. So it should be serializable, deterministic and free of side effects.

**Follow-up: what is a Task not serializable error?** The closure refers to something that cannot be sent, often the enclosing object. I copy the needed value to a local val, or create the resource inside the partition.

**Explain foldLeft and reduce.**

**Strong answer:** foldLeft has an initial value and may return a different type, processing from left to right. reduce combines elements of the same type and fails for empty collections. In distributed reduce the operation must be associative, and for unordered data commutative too.

**Trap:** computing an average with reduce on averages.

**What is tail recursion?**

**Strong answer:** The recursive call is the final action, so it can be compiled to a loop with constant stack. I mark it with @tailrec to have it verified.

## Links

- Collections
- For Comprehensions
