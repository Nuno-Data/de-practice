//> using scala 3.3
// Collections: Avoid evaluating everything

val result = LazyList.from(1).map(_ * 2).filter(_ % 3 == 0).take(3).toList
println(result)

// Output: List(6, 12, 18)
