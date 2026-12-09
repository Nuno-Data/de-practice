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

## Deep Dive

**val by default**

A val cannot be reassigned. A var can. Using val means that when you read a name, you know its value without following the program's history. In parallel code this is a correctness property: what nobody can change cannot be changed at the wrong moment. Use var only in a small, local place where it clearly helps.

**Immutable reference, mutable object**

val buffer = ArrayBuffer(1) cannot point to another buffer, but its contents can change. Full immutability requires both a val and an immutable type. This difference is a frequent question, and the same as a tuple containing a list in Python.

**Types are inferred, not absent**

The compiler finds the type from the right side. Write types for public methods: they document the interface, give better errors, and prevent accidental changes of the return type. Inside a method, inference keeps code short.

**The type hierarchy**

Any is above all. AnyVal contains numbers, Boolean, Char and Unit. AnyRef contains all classes. Nothing is below everything, and has no values, which is why throwing an exception fits any type, and why the empty list is a List[Nothing]. Null is below reference types. If the compiler infers Any or Object, you probably mixed types by mistake. That is a useful warning sign.

**Expressions everywhere**

if, match, try and blocks return values. So you write val level = if x > 10 then "high" else "low" without a mutable variable. An if without else returns Unit in the other case, which can lead to strange types.

**Numbers**

Int has 32 bits and overflows silently: 2,147,483,647 plus 1 becomes negative. Counting rows or bytes needs Long. Integer division drops the remainder. Double is not exact. BigDecimal from a string is exact and slower, and the right choice for money. In Spark, use DecimalType with explicit precision. Math.addExact throws on overflow when correctness matters.

**Strings**

s"..." inserts values, f"..." formats, triple quotes span lines, and raw avoids escapes. Never build SQL with interpolated user values.

**Equality**

== compares by value and handles null safely. eq compares references. For arrays, == compares references, because they are Java arrays: use sameElements. That surprises people in tests.

**lazy val**

Computed at first use and then stored. Useful for expensive resources and for things that should be created on an executor instead of being serialized from the driver. @transient lazy val is a common Spark pattern. It uses locking, and if initialization fails it is tried again at the next use.

**def, val, lazy val**

val is evaluated once when defined, lazy val once when first needed, def each time. Confusing val with def for a current time gives a frozen clock.

**Null**

Java libraries return null. Wrap at the border: Option(value) gives None for null, whereas Some(null) keeps it, which is a trap. Inside your code, do not use null.

**Evaluation and overflow**

```scala
var n = 0
def d = { n += 1; n }
lazy val l = { n += 10; n }
val v = { n += 100; n }
println((v, l, l, d, d))
println(Int.MaxValue + 1)
println((Array(1) == Array(1), Array(1).sameElements(Array(1))))
println((Option(null), Some(null)))
```

**Output:** (100,110,110,111,112), then -2147483648, then (false,true), then (None,Some(null))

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

## Interview Answers in Depth

**val, var, lazy val and def?**

**Strong answer:** val is evaluated once and cannot be reassigned. var can be reassigned. lazy val is evaluated at first use and stored. def is evaluated at each call. I use val by default, and lazy val for expensive or executor-side resources.

**Follow-up: does val make the object immutable?** No, only the reference.

**What is Nothing used for?**

**Strong answer:** It is the subtype of all types, with no values. It types expressions that never return, such as throw, and empty collections, so they fit anywhere.

**Trap:** confusing it with null, Unit or None.

**What can go wrong with numeric types in a pipeline?**

**Strong answer:** Int overflow in counts, integer division, floating errors in money and precision loss when converting. I use Long for counts, decimals for money with defined scale, and test boundary values.

## Links

- Functions and Higher-Order Functions
- Option, Either and Try
