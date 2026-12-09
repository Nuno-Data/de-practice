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

## Deep Dive

**Data with meaning**

A case class is an immutable record. The compiler creates fields, equality by value, hashCode, toString, copy, and an extractor for matching. A row of data becomes a thing with a name, typed fields and no hidden behavior. This is the natural type for events, configuration and rows.

**Equality by value**

Two case class instances with the same fields are equal. It works as a key in a Map or Set, and in tests a comparison shows differing fields. Beware of fields that are arrays, as they are compared by reference, and of mutable var fields, as a changed hash loses the key in a Map.

**copy**

order.copy(status = "paid") returns a new instance with one change. For deep structures the nesting becomes tedious, and lenses or flatter models help. If the class has a validating factory, remember that copy may bypass it, unless the constructor is private in Scala 3.

**Algebraic data types**

A product type contains this and that: a case class. A sum type is this or that: a sealed trait or enum. Together they model a domain so that impossible states cannot be written. A payment is either Pending, or Paid with a time, or Failed with a reason. A single class with nullable time and reason permits paid without time. Make illegal states unrepresentable is the phrase to know.

**Pattern matching**

match tests a value against shapes and extracts parts in one step. Patterns can be literals, types, case classes, sequences, alternatives, with guards and bindings. The first that matches wins, so specific cases must come before general ones. The result is an expression.

**Exhaustiveness**

For sealed types the compiler warns if a case is missing. Make this warning an error in the build. A catch-all case _ switches the help off: when a new event type is added, nothing tells you about the forgotten place. Avoid it for your own sealed types. Use it for external strings, with an explicit unknown result.

**MatchError**

If no case matches at run time, an exception is thrown. With external data that means one new value stops the job. Parse external values into your own type with an Unknown case or an Either.

**Type erasure**

At run time, List[Int] and List[String] are both List. case xs: List[Int] matches any list, and the compiler warns. Match on elements, or keep the type in a wrapper.

**Extractors and regular expressions**

An object with unapply can be used as a pattern. Regular expressions are extractors: case LogLine(time, level, text). They match the whole string, so a partial pattern fails silently to the next case.

**Case classes in Spark**

An encoder turns a case class into columns, by field name. Option becomes a nullable column. A primitive Int cannot hold null, so reading a null into it fails when the typed operation runs: use Option[Int]. Define the class outside the method, otherwise the encoder may not be found. BigDecimal becomes a decimal with a default precision of 38 and scale 18.

**Versioned events as a sum type**

```scala
enum Event:
  case OrderV1(id: Int, total: Double)
  case OrderV2(id: Int, cents: Long)
  case Unknown(kind: String)
import Event.*
def cents(e: Event): Either[String, Long] = e match
  case OrderV1(_, total) => Right(math.round(total * 100))
  case OrderV2(_, c) => Right(c)
  case Unknown(k) => Left(s"unknown event $k")
println(List(OrderV1(1, 10.5), OrderV2(2, 300), Unknown("X")).map(cents))
```

**Output:** List(Right(1050), Right(300), Left(unknown event X))

**Regular expressions match the whole text**

```scala
val Line = raw"(\w+): (\d+)".r
def parse(s: String) = s match
  case Line(k, v) => s"$k=$v"
  case _ => "no match"
println((parse("rows: 10"), parse("total rows: 10")))
```

**Output:** (rows=10,no match)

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

## Interview Answers in Depth

**Why use case classes?**

**Strong answer:** They are concise immutable records with value equality, copy and pattern matching. They document the data, support tests, and Spark derives encoders from them.

**Follow-up: what if a column may be null?** I use Option in the field.

**What is a sealed trait good for?**

**Strong answer:** It closes the set of subtypes, so matching can be checked for completeness. It models alternatives and states. When I add a case, the compiler shows every place to update.

**Trap:** adding case _ everywhere and losing that benefit.

**How would you model pipeline run status?**

**Strong answer:** An enum with cases carrying their own data: Running(start), Succeeded(start, end, rows), Failed(start, error, retryable). So a success always has an end, and a failure always has a reason.

## Links

- Option, Either and Try
- RDDs, DataFrames and Datasets
