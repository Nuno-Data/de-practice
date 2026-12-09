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

## Deep Dive

**Not a loop**

A for with yield is another way to write flatMap, map and withFilter. The compiler translates it: each generator except the last becomes flatMap, the last becomes map, and an if becomes withFilter. Once you can translate by hand, the same notation for lists, options, errors and futures stops being mysterious.

**The translation**

for { a <- xs; b <- ys(a); if b > 0 } yield a + b

becomes xs.flatMap(a => ys(a).withFilter(b => b > 0).map(b => a + b)). Because each step is inside the previous, later generators can use earlier values. That means dependency: step two cannot begin before step one gives a value.

**What it means per type**

| Type | Meaning of the arrow |
|---|---|
| List | For each element |
| Option | If present |
| Either | If successful, otherwise stop with the error |
| Try | If no exception |
| Future | When it is complete |

Same shape, different effect. The general name is monad, but in an interview the explanation with flatMap is better than the word.

**Do not mix types**

All generators must be of the same kind. A List generator followed by an Option may work in special cases through conversion, and often gives a confusing error. Convert: opt.toList, or toRight to make everything Either.

**Nested effects**

Future[Option[A]] appears frequently. A for over the Future gives an Option in the middle, and you must match. Libraries offer transformers. Often it is simpler to turn the absence into a failed Either, or handle it in a small helper method.

**Cartesian products and cost**

Two List generators create all pairs. 10,000 by 10,000 is 100 million. A condition in the for filters after creating the pairs. A join by key needs a Map: build it once and look up. That is the hash join, and interviewers like to see you recognize it.

**Sequential futures by accident**

for { a <- callA(); b <- callB() } yield ... starts B only after A has finished, because callB() is inside the flatMap. Start both first as vals, and then combine. One of the most common Scala performance mistakes.

**for without yield**

It translates to foreach, for effects only. Use it at the edge.

**Intermediate definitions**

name = expression inside a for defines a value without an arrow. It is calculated for each combination, so keep expensive things outside.

**Early exit and errors**

With Either the first Left ends it and becomes the result. All error types should be the same or related, or the result type becomes a union or a common parent, such as Any. Convert errors with left.map.

**Readability limit**

A for with nine generators is a function that wants to be divided. Name the steps.

**The same logic as a product and as a hash join**

```scala
val orders = (1 to 2000).map(i => (i, i % 500))
val customers = (0 until 500).map(i => (i, s"c$i"))
var compared = 0
val slow = for (o, c) <- orders; (id, name) <- customers; if { compared += 1; c == id } yield (o, name)
val byId = customers.toMap
val fast = for (o, c) <- orders; name <- byId.get(c).toList yield (o, name)
println((compared, slow.sortBy(_._1) == fast.sortBy(_._1)))
```

**Output:** (1000000,true). One million comparisons against 2,000 lookups, with the same result.

**The manual translation is equal**

```scala
val xs = List(1, 2); def ys(a: Int) = List(a - 1, a * 10)
val sugar = for { a <- xs; b <- ys(a); if b > 0 } yield a + b
val plain = xs.flatMap(a => ys(a).withFilter(_ > 0).map(b => a + b))
println((sugar, sugar == plain))
```

**Output:** (List(11, 3, 22),true)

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

## Interview Answers in Depth

**What does a for comprehension compile to?**

**Strong answer:** flatMap for all generators but the last, map for the last, withFilter for conditions, or foreach without yield. So any type with those methods can be used.

**Follow-up: what does it do for Either?** Continues with the Right value and stops at the first Left.

**These two calls take one second each, and the for takes two. Why?**

**Strong answer:** The second Future is created inside the flatMap of the first, so it starts later. I create both before the for. If they are truly dependent, two seconds is right.

**Trap:** adding more threads.

**Can you use List and Option in one for?**

**Strong answer:** They are different contexts, so in general I convert one, such as Option to List. The result type follows the first generator.

## Links

- Option, Either and Try
- Futures and Concurrency
