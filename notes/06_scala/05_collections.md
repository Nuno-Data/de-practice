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

## Deep Dive

**A uniform toolbox**

List, Vector, Set, Map, Array and others share operations: map, filter, flatMap, fold, groupBy. You learn one vocabulary and use it everywhere, including Spark. By default they are immutable: an operation returns a new collection and shares unchanged parts with the old one, so it is not a full copy.

**Choosing by access**

| Type | Strength | Weakness |
|---|---|---|
| List | Add at the front, head and tail | Access by index, append |
| Vector | Balanced access and updates | Slightly more overhead |
| Array | Compact, fastest index | Mutable, Java semantics |
| Map, Set | Lookup by key | No order by default |
| Range | No storage | Only regular sequences |
| LazyList | Computed when needed | Holds what it computed |

Appending to a List in a loop is quadratic. Prepend and reverse at the end, or use a builder or Vector. This is the most common performance exercise.

**map, flatMap, filter**

map keeps the number of elements. flatMap lets every element produce zero or more, and joins them. filter keeps some. flatMap over Option removes empty results. If you understand flatMap, for comprehensions and Spark's explode become obvious.

**groupBy and its memory**

groupBy builds a collection for every key, holding all elements. If you only need a sum, groupMapReduce combines while it goes. Spark has the same lesson: reduceByKey combines before the shuffle, groupByKey does not.

**Views: avoid intermediate collections**

xs.map(f).filter(g).take(5) on a strict collection processes everything twice. xs.view.map(f).filter(g).take(5).toList processes only what is needed. A view is recalculated at each use, so do not traverse it repeatedly.

**Iterator**

It visits once, with constant memory. Spark's mapPartitions gives you one. Calling toList on it loads the complete partition and can cause an out-of-memory error. Transform it lazily with map and filter. Reading its size consumes it.

**Map access**

m("x") throws if absent. m.get("x") returns an Option. getOrElse provides a default. updated and + return a new map. In a counting loop, updatedWith is convenient. A default hides missing keys, so decide whether missing is normal.

**Sorting**

sortBy(x => (x.city, -x.total)) sorts by several criteria. It is stable. For descending strings use Ordering.reverse. maxBy on an empty collection throws, maxByOption does not. Doubles containing NaN need an explicit ordering.

**Unexpected behavior**

map on a Set may reduce elements, since equal results merge: Set(1, -1).map(abs) has one element. map on a Map to non-pairs returns an Iterable. Converting to a Set removes duplicates, so a sum afterwards is wrong. zip stops at the shorter collection without any error.

**Java collections**

Use scala.jdk.CollectionConverters, asScala and asJava. They are wrappers, so a change in the Java collection is visible.

**Parallel collections are not Spark**

They use threads in one machine and are a separate module. They need pure functions, and help only for heavy computation.

**Traps and lazy evaluation**

```scala
println((Set(1, -1, 2).map(math.abs).sum, List(1, -1, 2).map(math.abs).sum))
println(List(1, 2, 3).zip(List("a", "b")))
var work = 0
val strict = (1 to 1000).toList.map { x => work += 1; x * 2 }.take(3)
val strictWork = work
work = 0
val lazyResult = (1 to 1000).view.map { x => work += 1; x * 2 }.take(3).toList
println((strictWork, work, strict == lazyResult))
```

**Output:** (3,4), then List((1,a), (2,b)), then (1000,3,true)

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

## Interview Answers in Depth

**Count words and return the three most frequent.**

**Strong answer:** Normalize, split, remove empties, groupMapReduce, sort by count descending and word ascending for determinism, and take three. Time is linear plus sorting of distinct words. For many distinct words, I keep a heap of three.

**Trap:** no tie-breaker.

**List or Vector?**

**Strong answer:** List for head and tail processing and prepending. Vector for index access, appending or unknown patterns. Array for compact numeric work with care about mutability.

**What is the difference between map and flatMap?**

**Strong answer:** map transforms each element into one result. flatMap transforms each into a collection, or Option, and flattens one level. It can drop or multiply elements.

**Follow-up: what does it become in SQL?** A lateral join with unnest.

## Links

- Functions and Higher-Order Functions
- DataFrame Operations
