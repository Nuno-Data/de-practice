# Case Classes and Pattern Matching

## Summary

Case classes model immutable data, while pattern matching selects and extracts its shape. Together they work well for **records, events and domain rules**.

## Key Concepts

| Feature | Benefit |
|---|---|
| case class | Equality, copy and useful output |
| enum or sealed trait | Known set of cases |
| match | Select behavior by shape |
| guard | Extra condition |
| extractor | Custom pattern |

- Case class fields are val by default
- Use Spark Dataset schemas carefully, because nullable input may not fit primitive fields

## Examples

**Copy an immutable record**

```scala
case class Order(id: Int, status: String)

val original = Order(1, "new")
val updated = original.copy(status = "paid")
println(original)
println(updated)
println(original == Order(1, "new"))
```

**Output:** Order(1,new), Order(1,paid), true

**Match events**

```scala
enum Event:
  case Created(id: Int, total: BigDecimal)
  case Cancelled(id: Int)

def describe(event: Event): String = event match
  case Event.Created(id, total) if total > 50 => s"large $id"
  case Event.Created(id, _) => s"created $id"
  case Event.Cancelled(id) => s"cancelled $id"

println(describe(Event.Created(7, 80)))
```

**Output:** large 7

**Match lists**

```scala
def first(values: List[Int]): String = values match
  case Nil => "empty"
  case one :: Nil => s"one: $one"
  case first :: _ => s"first: $first"

println(first(List(10, 20)))
```

**Output:** first: 10

**Extract text with a pattern**

```scala
val OrderPattern = raw"order-(\d+)".r
val result = "order-42" match
  case OrderPattern(id) => id.toInt
  case _ => -1
println(result)
```

**Output:** 42

**Update nested data**

```scala
case class Address(city: String)
case class Customer(id: Int, address: Address)

val customer = Customer(1, Address("Porto"))
val moved = customer.copy(address = customer.address.copy(city = "Lisbon"))
println(moved.address.city)
```

**Output:** Lisbon

## Common Pitfalls

- Adding a catch-all that hides new cases
- Matching erased generic element types
- Using floating-point fields for equality rules
- Putting mutable objects inside records

## Interview Questions

**1. What does a case class provide?**

Structural equality, copy, pattern extraction and generated output.

**2. Why use a sealed hierarchy?**

The compiler can check matches against the known cases.

**3. What is a guard?**

An extra condition on a pattern.

## Links

- Option, Either and Try
- RDDs, DataFrames and Datasets
