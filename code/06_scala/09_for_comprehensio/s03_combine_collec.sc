//> using scala 3.3
// For Comprehensions: Combine collections

val pairs = for
  city <- List("Porto", "Lisbon")
  month <- List(1, 2)
yield s"$city-$month"
println(pairs)

// Output: List(Porto-1, Porto-2, Lisbon-1, Lisbon-2)
