# Values, Variables and Types

## Summary

Prefer **val** for stable references and use **var** only when reassignment is useful. Scala infers many types while checking them at compile time.

## Key Concepts

| Type | Example |
|---|---|
| Int and Long | 10, 10L |
| Double and BigDecimal | 10.5, BigDecimal("10.50") |
| Boolean and String | true, "Porto" |
| Unit | No useful result |
| Any | Top type |
| Nothing | Type with no values |

- A val can still refer to a mutable object
- **lazy val** evaluates on first use
- Use BigDecimal for exact decimal values

## Examples

**Values and inferred types**

```scala
val city = "Porto"
val orders: Int = 2
var total = BigDecimal("20.50")
total += BigDecimal("9.50")
println(s"$city: $orders orders, $total total")
```

**Output:** Porto: 2 orders, 30.00 total

**A val can hold a mutable collection**

```scala
import scala.collection.mutable.ListBuffer

val values = ListBuffer(1)
values += 2
println(values.toList)
```

**Output:** List(1, 2)

**Lazy evaluation**

```scala
var calls = 0
lazy val settings = {
  calls += 1
  "loaded"
}
println(calls)
println(settings)
println(settings)
println(calls)
```

**Output:** 0, loaded, loaded, 1

**Convert input safely**

```scala
println("42".toIntOption)
println("bad".toIntOption)
```

**Output:** Some(42), then None

**Prevent mixing identifiers (Scala 3)**

```scala
object Ids:
  opaque type CustomerId = Int
  def customer(value: Int): CustomerId = value
  extension (id: CustomerId) def number: Int = id

val id = Ids.customer(7)
println(id.number)
```

**Output:** 7

## Common Pitfalls

- Assuming val makes the object immutable
- Using Double for exact money
- Calling unsafe conversions on input
- Letting inferred public types become unclear

## Interview Questions

**1. val or var?**

val cannot be reassigned. var can.

**2. What is Unit?**

The type used when an expression has no meaningful value.

**3. What is Nothing?**

A subtype of every type, used for expressions such as throw.

## Links

- Functions and Higher-Order Functions
- Option, Either and Try
