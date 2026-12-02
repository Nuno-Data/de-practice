# Collections

## Summary

Scala collections provide a consistent set of transformations. **Immutable collections are the default**, while mutable ones are available for controlled local use.

## Key Concepts

| Collection | Good for |
|---|---|
| List | Prepend and sequential processing |
| Vector | Indexed immutable access |
| Map | Key lookup |
| Set | Unique values |
| LazyList | Values evaluated when needed |
| Iterator | One-pass processing |
| ArrayBuffer | Mutable growth |

- foldLeft combines from a starting value
- groupMapReduce groups, transforms and combines
- Views delay some transformations

## Examples

**Transform and summarize**

```scala
case class Order(city: String, total: Int)
val orders = List(Order("Porto", 50), Order("Lisbon", 20), Order("Porto", 30))

val totals = orders.groupMapReduce(_.city)(_.total)(_ + _).toList.sortBy(_._1)
println(totals)
```

**Output:** List((Lisbon,20), (Porto,80))

**Use folds**

```scala
val counts = List("a", "b", "a").foldLeft(Map.empty[String, Int]) { (result, value) =>
  result.updated(value, result.getOrElse(value, 0) + 1)
}
println(counts.toList.sorted)
```

**Output:** List((a,2), (b,1))

**Partition valid and invalid values**

```scala
val (good, bad) = List("1", "x", "3").partition(_.toIntOption.isDefined)
println(s"$good $bad")
```

**Output:** List(1, 3) List(x)

**Join by a key**

```scala
val customers = Map(1 -> "Ana", 2 -> "Rui")
val orders = List((10, 1), (11, 99))
val joined = orders.map((orderId, customerId) => (orderId, customers.get(customerId)))
println(joined)
```

**Output:** List((10,Some(Ana)), (11,None))

**Process batches**

```scala
val batches = Iterator.range(0, 7).grouped(3).map(_.toList).toList
println(batches)
```

**Output:** List(List(0, 1, 2), List(3, 4, 5), List(6))

**Avoid evaluating everything**

```scala
val result = LazyList.from(1).map(_ * 2).filter(_ % 3 == 0).take(3).toList
println(result)
```

**Output:** List(6, 12, 18)

**Find a running total**

```scala
println(List(10, 20, 30).scanLeft(0)(_ + _).tail)
```

**Output:** List(10, 30, 60)

## Common Pitfalls

- Using list indexing repeatedly
- Reusing an iterator
- Calling reduce on an empty collection
- Retaining a large LazyList

## Interview Questions

**1. List or Vector?**

List suits sequential work. Vector gives better general indexed access.

**2. foldLeft or reduce?**

foldLeft has a starting value and can produce another type. reduce needs a nonempty collection.

**3. Why use immutable collections?**

They are easier to reason about and share safely.

## Links

- Functions and Higher-Order Functions
- DataFrame Operations
