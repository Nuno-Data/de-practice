# For Comprehensions

## Summary

A for comprehension provides readable syntax over operations such as **map, flatMap, withFilter and foreach**. It can combine collections, optional values, errors and futures.

## Key Concepts

| Syntax | Meaning |
|---|---|
| value <- source | Generator |
| if condition | Filter |
| name = expression | Intermediate value |
| yield result | Return transformed values |

- Without yield, it runs for side effects
- All generators usually need compatible container types

## Examples

**Combine collections**

```scala
val pairs = for
  city <- List("Porto", "Lisbon")
  month <- List(1, 2)
yield s"$city-$month"
println(pairs)
```

**Output:** List(Porto-1, Porto-2, Lisbon-1, Lisbon-2)

**Filter and calculate**

```scala
val values = for
  amount <- List(20, 50, 80)
  withTax = amount * 1.2
  if withTax > 50
yield withTax
println(values)
```

**Output:** List(60.0, 96.0)

**Combine Options**

```scala
val customers = Map(1 -> 10)
val accounts = Map(10 -> "active")
val status = for
  accountId <- customers.get(1)
  value <- accounts.get(accountId)
yield value
println(status)
```

**Output:** Some(active)

**Validate with Either**

```scala
def number(name: String, value: String): Either[String, Int] =
  value.toIntOption.toRight(s"bad $name")

val result = for
  id <- number("id", "7")
  total <- number("total", "x")
yield (id, total)
println(result)
```

**Output:** Left(bad total)

**See the equivalent calls**

```scala
val result = List(1, 2).flatMap(x => List(10, 20).map(y => x * y))
println(result)
```

**Output:** List(10, 20, 20, 40)

## Common Pitfalls

- Assuming for always runs a loop immediately
- Mixing Option, Either and Future without conversion
- Hiding many side effects
- Expecting Either to accumulate all errors

## Interview Questions

**1. What does a for comprehension become?**

Usually calls to map, flatMap, withFilter or foreach.

**2. What does yield do?**

It produces transformed results.

**3. When does an Either comprehension stop?**

At the first Left.

## Links

- Option, Either and Try
- Futures and Concurrency
